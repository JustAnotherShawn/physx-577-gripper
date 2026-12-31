#!/usr/bin/env python3
"""
sim3d.py - small transparent 3D rigid-body time stepper for the two tip/edge cases.

No dynamics or collision engine is used; everything below is plain Python floats (IEEE double).

Model
-----
* Two convex hulls (tip, plate) given by their vertices. Face planes are rebuilt from the vertices
  (the stored planes differ by <= 2.6e-9 m, see geometry.py).
* State per body: COM position x, orientation quaternion q, linear momentum p = m v and angular
  momentum L = I_world w about the COM. Carrying L makes the gyroscopic term implicit: w is recomputed
  from L with the current orientation every step, so L is conserved exactly in torque-free flight
  (this is dL/dt = torque, i.e. I dw/dt + w x I w = torque).
* One step of size h (Moreau-Jean / Stewart-Trinkle type, first order in h):
    1. load impulse on the tip while the load is on:  p += F h,  L += M h
       (F, M constant world vectors; M is a free moment about the tip COM, it is not recomputed from a lever)
    2. angular damping: L *= exp(-c h)                (interpretation: dw/dt = -c w, an external torque -c L)
    3. contact candidates = closest-feature pairs with gap g < margin, each with its exact gap function:
         V-F: a vertex of one hull over a face of the other (projection inside the face polygon)
         E-E: an edge pair with interior closest points that are mutual support features
       a pair that reports penetration is kept only if the hulls really overlap (separating-axis check)
    4. unilateral, inelastic, Coulomb contact at velocity level for all candidates:
         normal:      0 <= lam_n  perp  (u_n + g/h) >= 0      (zero gap at the end of the step, e = 0)
         tangential:  stick (u_t = 0) if |lam_t| <= mu lam_n, else lam_t = -mu lam_n u_t/|u_t|
       solved to rounding accuracy: active-set enumeration when frictionless; contact-mode iteration with
       direct linear solves when frictional (block Gauss-Seidel as fallback).
    5. x += v h,  q <- exp(w h) q
  As h -> 0 this converges to the rigid-body measure-differential inclusion with Newton restitution e = 0
  (Moreau's sweeping process). h = 4 ms with the stored contact offsets as margin is the "discrete comparison".
* land=True: a step is stretched or shrunk (0.2..1.2 h) so that it ends at the instant a gap that carried no
  force closes; the impact is then applied at touching and the first-order error becomes smooth in h, which
  allows Richardson extrapolation.
* Bookkeeping is exact per step: every impulse changes kinetic energy by impulse . (mean of the velocity
  before and after), so load work, impact loss, friction loss, damping loss and the orientation-update
  artefact add up to the kinetic-energy change to rounding. Linear and angular momentum likewise.
"""
import json, math, sys

# ----------------------------------------------------------------------------- vectors
def dot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
def cross(a, b): return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def mul(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def neg(a): return (-a[0], -a[1], -a[2])
def norm(a): return math.sqrt(a[0]*a[0] + a[1]*a[1] + a[2]*a[2])
def unit(a):
    l = norm(a); return (a[0]/l, a[1]/l, a[2]/l)
def mv(M, v):
    return (M[0][0]*v[0] + M[0][1]*v[1] + M[0][2]*v[2],
            M[1][0]*v[0] + M[1][1]*v[1] + M[1][2]*v[2],
            M[2][0]*v[0] + M[2][1]*v[1] + M[2][2]*v[2])
def mtv(M, v):
    return (M[0][0]*v[0] + M[1][0]*v[1] + M[2][0]*v[2],
            M[0][1]*v[0] + M[1][1]*v[1] + M[2][1]*v[2],
            M[0][2]*v[0] + M[1][2]*v[1] + M[2][2]*v[2])
def matmul(A, B):
    return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def transpose(A): return tuple(tuple(A[j][i] for j in range(3)) for i in range(3))
def quat_R(q):
    x, y, z, w = q
    return ((1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)),
            (2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)),
            (2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)))
def quat_mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by,
            aw*by - ax*bz + ay*bw + az*bx,
            aw*bz + ax*by - ay*bx + az*bw,
            aw*bw - ax*bx - ay*by - az*bz)
def quat_unit(q):
    l = math.sqrt(sum(c*c for c in q)); return tuple(c/l for c in q)

N_AX = (0.8, 0.6, 0.0); T_AX = (-0.6, 0.8, 0.0); K_AX = (0.0, 0.0, 1.0)

# ----------------------------------------------------------------------------- hull
class Hull:
    """Convex hull in actor axes, vertices stored relative to the centre of mass."""
    def __init__(self, verts, faces, com):
        self.v = [sub(tuple(p), com) for p in verts]
        nv = len(self.v)
        cen = tuple(sum(p[i] for p in self.v)/nv for i in range(3))
        self.faces = []            # (normal, offset, sides[(s, off)], vertex ids)
        edge_faces = {}
        for fi, idx in enumerate(faces):
            p0, p1, p2 = self.v[idx[0]], self.v[idx[1]], self.v[idx[2]]
            n = unit(cross(sub(p1, p0), sub(p2, p0)))
            if dot(n, sub(p0, cen)) < 0: n = neg(n)
            d = max(dot(n, self.v[i]) for i in idx)
            k = len(idx)
            fc = tuple(sum(self.v[i][c] for i in idx)/k for c in range(3))
            sides = []
            for j in range(k):
                a = self.v[idx[j]]; b = self.v[idx[(j+1) % k]]
                s = unit(cross(n, sub(b, a)))
                if dot(s, sub(fc, a)) < 0: s = neg(s)
                sides.append((s, dot(s, a)))          # inside when dot(s,x) - off >= 0
                edge_faces.setdefault((min(idx[j], idx[(j+1) % k]), max(idx[j], idx[(j+1) % k])), []).append(fi)
            self.faces.append((n, d, sides, tuple(idx)))
        self.edges = []            # (i, j, far vertex ids of the two adjacent faces)
        for (i, j), fl in sorted(edge_faces.items()):
            assert len(fl) == 2, 'hull is not closed'
            far = sorted({q for f in fl for q in faces[f] if q not in (i, j)})
            self.edges.append((i, j, tuple(far), tuple(fl)))
        self.rmax = max(norm(p) for p in self.v)

class Body:
    def __init__(self, rec, fixed, cdamp):
        self.fixed = fixed
        self.m = rec['mass_kg']
        self.com_a = tuple(rec['com_in_actor_m'])
        Rp = quat_R(quat_unit(tuple(rec['q_principal_to_actor_xyzw'])))
        Ip = rec['principal_inertia_kg_m2']
        D = ((Ip[0], 0, 0), (0, Ip[1], 0), (0, 0, Ip[2]))
        Di = ((1/Ip[0], 0, 0), (0, 1/Ip[1], 0), (0, 0, 1/Ip[2]))
        self.Ib = matmul(matmul(Rp, D), transpose(Rp))        # inertia in actor axes
        self.Ibinv = matmul(matmul(Rp, Di), transpose(Rp))
        self.invm = 0.0 if fixed else 1.0/self.m
        self.q = quat_unit(tuple(rec['q_actor_to_world_xyzw']))
        self.R = quat_R(self.q)
        self.x = add(tuple(rec['actor_origin_world_m']), mv(self.R, self.com_a))   # world COM
        self.hull = Hull(rec['vertices_actor_m'], [f['vertices'] for f in rec['faces_actor']], self.com_a)
        self.cdamp = cdamp
        v = tuple(rec['v_com_world_m_s']); w = tuple(rec['omega_world_rad_s'])
        self.refresh()
        self.p = (0.0, 0.0, 0.0) if fixed else mul(v, self.m)
        self.L = (0.0, 0.0, 0.0) if fixed else mv(self.Iw, w)
        self.vel()
    def refresh(self):
        self.R = quat_R(self.q)
        Rt = transpose(self.R)
        if self.fixed:
            Z = ((0.0,)*3,)*3
            self.Iwinv = Z; self.Iw = Z
        else:
            self.Iwinv = matmul(matmul(self.R, self.Ibinv), Rt)
            self.Iw = matmul(matmul(self.R, self.Ib), Rt)
        R = self.R; x = self.x
        self.wv = [add(x, mv(R, p)) for p in self.hull.v]
    def vel(self):
        self.vl = mul(self.p, self.invm)
        self.w = mv(self.Iwinv, self.L)
    def ke(self):
        return 0.5*(dot(self.p, self.vl) + dot(self.L, self.w))

# ----------------------------------------------------------------------------- contact geometry
def vf_eval(v_world, owner, face, gmax, gmin, stol):
    """vertex (world) of the other body against a face of `owner`. Returns (g, n_world_out_of_owner) or None"""
    xl = mtv(owner.R, sub(v_world, owner.x))
    n, d, sides, _ = face
    g = dot(n, xl) - d
    if g > gmax or g < gmin: return None
    for s, off in sides:
        if dot(s, xl) - off < -stol: return None
    if g < -1e-12:
        # vertex is behind this face plane: it is a real contact only if the vertex is inside the
        # hull and this is the face of least penetration
        for f2 in owner.hull.faces:
            if dot(f2[0], xl) - f2[1] > g + 1e-12: return None
    return g, mv(owner.R, n)

def ee_eval(a1, b1, far1, a2, b2, far2, gmax, gmin, ptol, suptol):
    """edge a1-b1 of the tip against edge a2-b2 of the plate (world points).
    far1/far2: world vertices of the faces adjacent to each edge (support test).
    Returns (g, n plate->tip, p1 on tip edge, p2 on plate edge) or None."""
    d1 = sub(b1, a1); d2 = sub(b2, a2)
    nn = cross(d1, d2); l2 = dot(nn, nn)
    dd1 = dot(d1, d1); dd2 = dot(d2, d2)
    if l2 <= 1e-10*dd1*dd2: return None                       # parallel edges
    r = sub(a2, a1)
    s = dot(cross(r, d2), nn)/l2
    t = dot(cross(r, d1), nn)/l2
    e1 = ptol/math.sqrt(dd1); e2 = ptol/math.sqrt(dd2)
    if s < -e1 or s > 1+e1 or t < -e2 or t > 1+e2: return None
    inv = 1.0/math.sqrt(l2)
    n = (nn[0]*inv, nn[1]*inv, nn[2]*inv)
    p1 = (a1[0]+s*d1[0], a1[1]+s*d1[1], a1[2]+s*d1[2])
    p2 = (a2[0]+t*d2[0], a2[1]+t*d2[1], a2[2]+t*d2[2])
    g = dot(n, sub(p1, p2))
    if abs(g) > max(gmax, -gmin): return None
    h1 = [dot(n, sub(x, p1)) for x in far1]
    h2 = [dot(n, sub(x, p2)) for x in far2]
    if sum(h1) - sum(h2) < 0:
        n = neg(n); g = -g; h1 = [-x for x in h1]; h2 = [-x for x in h2]
    if min(h1) < -suptol or max(h2) > suptol: return None       # not mutual support features
    if g > gmax or g < gmin: return None
    return g, n, p1, p2

TOL_NEG = 1e-9
def filter_false_penetration(T, P, cons):
    """A feature pair that reports penetration (g < 0) is only a real contact if the hulls really
    overlap by that much. Certify with separating axes: first the candidates' own normals, then full SAT."""
    s_cert = -1e300
    for c in cons:
        n = c.n
        sep = min(dot(n, x) for x in T.wv) - max(dot(n, x) for x in P.wv)
        if sep > s_cert: s_cert = sep
    if s_cert < -TOL_NEG:
        s_cert = hull_distance(T, P)          # exact: -(penetration depth) when overlapping
    lim = min(0.0, s_cert) - TOL_NEG
    keep = [c for c in cons if c.g >= lim]
    return keep, len(cons) - len(keep)

class Contact:
    __slots__ = ('key', 'g', 'n', 'p', 'rT', 'rP', 'lam', 'sup')

def find_contacts(T, P, pairs, gmax, gmin, stol, suptol):
    """Evaluate candidate feature pairs exactly. pairs=None means all pairs."""
    out = []
    hT, hP = T.hull, P.hull
    if pairs is None:
        pairs = [('VT', i, j) for i in range(len(hT.v)) for j in range(len(hP.faces))] + \
                [('VP', i, j) for i in range(len(hP.v)) for j in range(len(hT.faces))] + \
                [('EE', i, j) for i in range(len(hT.edges)) for j in range(len(hP.edges))]
    for key in pairs:
        kind, i, j = key
        if kind == 'VT':            # tip vertex on plate face
            v = T.wv[i]
            r = vf_eval(v, P, hP.faces[j], gmax, gmin, stol)
            if r is None: continue
            g, n = r
            p = sub(v, mul(n, 0.5*g))
        elif kind == 'VP':          # plate vertex on tip face
            v = P.wv[i]
            r = vf_eval(v, T, hT.faces[j], gmax, gmin, stol)
            if r is None: continue
            g, nt = r
            p = sub(v, mul(nt, 0.5*g)); n = neg(nt)
        else:
            e1 = hT.edges[i]; e2 = hP.edges[j]
            r = ee_eval(T.wv[e1[0]], T.wv[e1[1]], [T.wv[q] for q in e1[2]],
                        P.wv[e2[0]], P.wv[e2[1]], [P.wv[q] for q in e2[2]], gmax, gmin, stol, suptol)
            if r is None: continue
            g, n, p1, p2 = r
            p = mul(add(p1, p2), 0.5)
        c = Contact(); c.key = key; c.g = g; c.n = n; c.p = p
        c.rT = sub(p, T.x); c.rP = sub(p, P.x); c.lam = None
        out.append(c)
    return out

# ----------------------------------------------------------------------------- exact distance / SAT (reporting only)
def seg_seg_dist(p1, q1, p2, q2):
    d1 = sub(q1, p1); d2 = sub(q2, p2); r = sub(p1, p2)
    a = dot(d1, d1); e = dot(d2, d2); f = dot(d2, r)
    c = dot(d1, r); b = dot(d1, d2); den = a*e - b*b
    s = min(1.0, max(0.0, (b*f - c*e)/den)) if den > 1e-300 else 0.0
    t = (b*s + f)/e
    if t < 0: t = 0.0; s = min(1.0, max(0.0, -c/a))
    elif t > 1: t = 1.0; s = min(1.0, max(0.0, (b - c)/a))
    return norm(sub(add(p1, mul(d1, s)), add(p2, mul(d2, t))))

def point_face_dist(v_world, owner, face):
    xl = mtv(owner.R, sub(v_world, owner.x))
    n, d, sides, idx = face
    g = dot(n, xl) - d
    if all(dot(s, xl) - off >= 0 for s, off in sides): return abs(g)
    return 1e300          # outside the polygon: an edge or vertex feature is closer (covered by seg_seg)

def hull_distance(T, P):
    """Signed gap between the hulls: exact distance if separated, -(penetration depth) if overlapping."""
    hT, hP = T.hull, P.hull
    axes = [mv(T.R, f[0]) for f in hT.faces] + [mv(P.R, f[0]) for f in hP.faces]
    for e1 in hT.edges:
        d1 = sub(T.wv[e1[1]], T.wv[e1[0]])
        for e2 in hP.edges:
            c = cross(d1, sub(P.wv[e2[1]], P.wv[e2[0]]))
            l = norm(c)
            if l > 1e-9*norm(d1): axes.append(mul(c, 1/l))
    best = -1e300
    for a in axes:
        tT = [dot(a, x) for x in T.wv]; tP = [dot(a, x) for x in P.wv]
        sep = max(min(tT) - max(tP), min(tP) - max(tT))
        if sep > best: best = sep
    if best <= 0: return best
    dmin = 1e300
    for v in T.wv:
        for f in hP.faces: dmin = min(dmin, point_face_dist(v, P, f))
    for v in P.wv:
        for f in hT.faces: dmin = min(dmin, point_face_dist(v, T, f))
    for e1 in hT.edges:
        for e2 in hP.edges:
            dmin = min(dmin, seg_seg_dist(T.wv[e1[0]], T.wv[e1[1]], P.wv[e2[0]], P.wv[e2[1]]))
    return dmin

# ----------------------------------------------------------------------------- contact solve
def tangents(n):
    a = cross(K_AX, n)
    if dot(a, a) < 1e-6: a = cross((1.0, 0.0, 0.0), n)
    t1 = unit(a)
    return t1, cross(n, t1)

def solve_small(Aij, b):
    """Gaussian elimination with partial pivoting; returns None if singular."""
    n = len(b)
    M = [list(Aij[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-14*max(1e-300, max(abs(M[i][i]) for i in range(n))): return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(c+1, n):
            f = M[r][c]/M[c][c]
            for k in range(c, n+1): M[r][k] -= f*M[c][k]
    x = [0.0]*n
    for r in range(n-1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k]*x[k] for k in range(r+1, n)))/M[r][r]
    return x

def lcp_enum(W, c):
    """Frictionless LCP  w = W lam + c >= 0, lam >= 0, lam.w = 0  by active-set enumeration (exact)."""
    m = len(c)
    if all(ci >= 0 for ci in c): return [0.0]*m
    scale = max(abs(ci) for ci in c)
    best = None
    for mask in range(1, 1 << m):
        act = [i for i in range(m) if mask >> i & 1]
        sol = solve_small([[W[i][j] for j in act] for i in act], [-c[i] for i in act])
        if sol is None: continue
        if min(sol) < 0: continue
        lam = [0.0]*m
        for i, s in zip(act, sol): lam[i] = s
        w = [sum(W[i][j]*lam[j] for j in range(m)) + c[i] for i in range(m)]
        if min(w) >= -1e-12*scale:
            return lam
    raise RuntimeError('LCP enumeration found no solution')

def coulomb_block(Wb, b, mu):
    """Exact single-contact solve. Wb 3x3 (n,t1,t2), b = velocity with this contact's impulse removed.
    Returns (lam_n, lam_t1, lam_t2, mode) with mode 0 open, 1 stick, 2 slide."""
    if b[0] >= 0: return 0.0, 0.0, 0.0, 0
    sol = solve_small(Wb, [-b[0], -b[1], -b[2]])
    if sol is not None and sol[0] >= 0 and sol[1]*sol[1] + sol[2]*sol[2] <= mu*mu*sol[0]*sol[0]*(1+1e-14):
        return sol[0], sol[1], sol[2], 1
    # sliding: lam_t = -mu lam_n d, u_t = s d (s>0), u_n = 0
    Wnn = Wb[0][0]; Wn1 = Wb[0][1]; Wn2 = Wb[0][2]
    def state(dx, dy):
        den = Wnn - mu*(Wn1*dx + Wn2*dy)
        if den <= 0: return None
        ln = -b[0]/den
        u1 = b[1] + ln*(Wb[1][0] - mu*(Wb[1][1]*dx + Wb[1][2]*dy))
        u2 = b[2] + ln*(Wb[2][0] - mu*(Wb[2][1]*dx + Wb[2][2]*dy))
        return ln, u1, u2
    # start from the direction of the frictionless tangential velocity
    ln0 = -b[0]/Wnn
    u1 = b[1] + ln0*Wb[1][0]; u2 = b[2] + ln0*Wb[2][0]
    l = math.hypot(u1, u2)
    dx, dy = (u1/l, u2/l) if l > 0 else (1.0, 0.0)
    ok = False
    for _ in range(200):
        st = state(dx, dy)
        if st is None: break
        ln, u1, u2 = st
        l = math.hypot(u1, u2)
        if l == 0: ok = True; break
        nx, ny = u1/l, u2/l
        if abs(nx-dx) + abs(ny-dy) < 1e-15: dx, dy = nx, ny; ok = True; break
        dx, dy = nx, ny
    if not ok:
        # bracket roots of F(phi) = d x u_t on a grid, keep the one with u_t.d > 0
        best = None; N = 720; prev = None
        for i in range(N+1):
            ph = 2*math.pi*i/N; cx, cy = math.cos(ph), math.sin(ph)
            st = state(cx, cy)
            Fv = None if st is None else cx*st[2] - cy*st[1]
            if prev is not None and Fv is not None and prev[1] is not None and prev[1]*Fv <= 0:
                lo, hi, Flo = prev[0], ph, prev[1]
                for _ in range(60):
                    mid = 0.5*(lo+hi); st2 = state(math.cos(mid), math.sin(mid))
                    Fm = math.cos(mid)*st2[2] - math.sin(mid)*st2[1]
                    if Flo*Fm <= 0: hi = mid
                    else: lo, Flo = mid, Fm
                st2 = state(math.cos(lo), math.sin(lo))
                if st2[1]*math.cos(lo) + st2[2]*math.sin(lo) > 0:
                    best = (math.cos(lo), math.sin(lo)); break
            prev = (ph, Fv)
        if best is None: raise RuntimeError('Coulomb slide solve failed')
        dx, dy = best
    ln = state(dx, dy)[0]
    return ln, -mu*ln*dx, -mu*ln*dy, 2

class Solver:
    """Builds the Delassus matrix for the candidate contacts and solves the inelastic Coulomb problem."""
    def __init__(self):
        self.warm = {}
        self.max_sweeps = 0
        self.unconverged = 0
        self.modes = {}; self.modes_new = {}; self.direct = 0; self.gs_calls = 0
        self.audit = False; self.audit_steps = 0; self.audit_multi = []; self.t_now = 0.0
    # ------------------------------------------------------------------ Coulomb, several contacts
    def friction_solve(self, W, cvec, cons, rows, m, mu, h):
        """Exact solve by contact modes (0 open, 1 stick, 2 slide in direction d):
             open : lam = 0,                 needs u_n + g/h >= 0
             stick: u = 0 (3 equations),     needs lam_n >= 0, |lam_t| <= mu lam_n
             slide: u_n + g/h = 0, lam_t = -mu lam_n d, needs lam_n >= 0, u_t = |u_t| d
           Modes are guessed (previous step), the linear system is solved directly and the modes are
           corrected until all conditions hold.  Block Gauss-Seidel is the fallback."""
        nr = 3*m
        modes = []; dirs = []
        for i, c in enumerate(cons):
            g = self.modes.get(c.key)
            if g is None: modes.append(1 if cvec[3*i] < 0 else 0); dirs.append((1.0, 0.0))
            else: modes.append(g[0]); dirs.append(g[1])
        tol_v = 1e-12*(max(abs(x) for x in cvec) + 1e-30)
        lam = None
        for it in range(60):
            lam = self.mode_solve(W, cvec, cons, m, mu, modes, dirs)
            if lam is None: break
            u = [cvec[i] + sum(W[i][j]*lam[j] for j in range(nr)) for i in range(nr)]
            changed = False
            for i in range(m):
                o = 3*i; md = modes[i]
                if md == 0:
                    if u[o] < -tol_v: modes[i] = 1; changed = True
                elif md == 1:
                    if lam[o] < 0: modes[i] = 0; changed = True
                    elif lam[o+1]**2 + lam[o+2]**2 > (mu*lam[o])**2*(1+1e-12):
                        l = math.hypot(lam[o+1], lam[o+2])
                        modes[i] = 2; dirs[i] = (-lam[o+1]/l, -lam[o+2]/l); changed = True
                else:
                    if lam[o] < 0: modes[i] = 0; changed = True
                    else:
                        l = math.hypot(u[o+1], u[o+2])
                        if l <= tol_v: continue
                        dx, dy = u[o+1]/l, u[o+2]/l
                        if dx*dirs[i][0] + dy*dirs[i][1] < -0.5: modes[i] = 1; changed = True     # slip reversed: try stick
                        elif abs(dx-dirs[i][0]) + abs(dy-dirs[i][1]) > 1e-13: dirs[i] = (dx, dy); changed = True
            if not changed:
                self.direct += 1
                if self.audit and m <= 2: self.audit_modes(W, cvec, cons, m, mu, lam)
                for i, c in enumerate(cons): self.modes_new[c.key] = (modes[i], dirs[i])
                return lam
        # fallback: block Gauss-Seidel on the Delassus matrix
        self.gs_calls += 1
        lam = [0.0]*nr
        for i, c in enumerate(cons):
            ws = self.warm.get(c.key)
            if ws is not None:
                for k in range(3): lam[3*i+k] = dot(ws, rows[3*i+k][0])*h
                if lam[3*i] < 0: lam[3*i] = 0.0
        it = 0; md_ = [0]*m
        while True:
            it += 1
            dmax = 0.0; lmax = 0.0
            for i in range(m):
                o = 3*i
                b = [cvec[o+k] + sum(W[o+k][j]*lam[j] for j in range(nr) if not o <= j < o+3) for k in range(3)]
                Wb = [W[o+k][o:o+3] for k in range(3)]
                ln, l1, l2, mode = coulomb_block(Wb, b, mu)
                dmax = max(dmax, abs(ln-lam[o]), abs(l1-lam[o+1]), abs(l2-lam[o+2]))
                lam[o], lam[o+1], lam[o+2] = ln, l1, l2
                lmax = max(lmax, ln); md_[i] = mode
            if dmax <= 1e-13*lmax + 1e-300: break
            if it >= 5000:
                self.unconverged += 1; break
        self.max_sweeps = max(self.max_sweeps, it)
        for i, c in enumerate(cons):
            o = 3*i
            if md_[i] == 2:
                l = math.hypot(lam[o+1], lam[o+2])
                self.modes_new[c.key] = (2, (-lam[o+1]/l, -lam[o+2]/l)) if l > 0 else (1, (1.0, 0.0))
            else: self.modes_new[c.key] = (md_[i], (1.0, 0.0))
        return lam

    def audit_modes(self, W, cvec, cons, m, mu, lam_ref):
        """Uniqueness audit: try every contact-mode combination (open/stick/slide, several slip directions)
        and collect all self-consistent solutions; solutions are compared by their post-velocities."""
        import itertools
        nr = 3*m
        tol_v = 1e-9*(max(abs(x) for x in cvec) + 1e-30)
        uref = [cvec[i] + sum(W[i][j]*lam_ref[j] for j in range(nr)) for i in range(nr)]
        sols = [uref]
        seeds = [(1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0), (0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071), (-0.7071, -0.7071)]
        for modes in itertools.product((0, 1, 2), repeat=m):
            nsl = sum(1 for x in modes if x == 2)
            for seed in itertools.product(seeds, repeat=nsl) if nsl else [()]:
                dirs = []; k = 0
                for x in modes:
                    if x == 2: dirs.append(seed[k]); k += 1
                    else: dirs.append((1.0, 0.0))
                ok = False
                for it in range(100):
                    lam = self.mode_solve(W, cvec, cons, m, mu, list(modes), dirs)
                    if lam is None: break
                    u = [cvec[i] + sum(W[i][j]*lam[j] for j in range(nr)) for i in range(nr)]
                    good = True; moved = False
                    for i in range(m):
                        o = 3*i
                        if modes[i] == 0:
                            if u[o] < -tol_v: good = False
                        elif modes[i] == 1:
                            if lam[o] < 0 or lam[o+1]**2 + lam[o+2]**2 > (mu*lam[o])**2*(1+1e-9): good = False
                        else:
                            if lam[o] <= 0: good = False; continue
                            l = math.hypot(u[o+1], u[o+2])
                            if l <= tol_v: good = False; continue      # that is a stick state, covered by mode 1
                            dx, dy = u[o+1]/l, u[o+2]/l
                            if abs(dx-dirs[i][0]) + abs(dy-dirs[i][1]) > 1e-10: dirs[i] = (dx, dy); moved = True
                    if not good: break
                    if not moved: ok = True; break
                if ok:
                    scale = max(abs(x) for x in cvec) + 1e-30
                    if all(max(abs(a-b) for a, b in zip(u, s_)) > 1e-6*scale for s_ in sols): sols.append(u)
        self.audit_steps += 1
        if len(sols) > 1: self.audit_multi.append((self.t_now, len(sols), [c.key for c in cons]))

    def mode_solve(self, W, cvec, cons, m, mu, modes, dirs):
        nr = 3*m
        cols = []            # each unknown: list of (row index, coefficient) describing lam = sum x_k * col_k
        eqs = []             # row indices of W that must vanish
        for i in range(m):
            o = 3*i
            if modes[i] == 1:
                cols += [[(o, 1.0)], [(o+1, 1.0)], [(o+2, 1.0)]]; eqs += [o, o+1, o+2]
            elif modes[i] == 2:
                cols.append([(o, 1.0), (o+1, -mu*dirs[i][0]), (o+2, -mu*dirs[i][1])]); eqs.append(o)
        n = len(cols)
        if n == 0: return [0.0]*nr
        A = [[sum(W[r][j]*cf for j, cf in col) for col in cols] for r in eqs]
        b = [-cvec[r] for r in eqs]
        sticks = [i for i in range(m) if modes[i] == 1]
        z = None
        if len(sticks) == 2:
            # two sticking points: equal and opposite impulses along the line joining them do nothing
            # (rigid-body indeterminacy).  Fix that component to zero, then move it only if needed
            # to keep both impulses inside their friction cones.
            i1, i2 = sticks
            d = sub(cons[i2].p, cons[i1].p); l = norm(d)
            if l > 1e-12:
                d = mul(d, 1/l)
                z = [0.0]*n; k = 0
                zfull = [0.0]*nr
                for i in range(m):
                    if modes[i] == 1:
                        sgn = 1.0 if i == i1 else -1.0
                        t1, t2 = tangents(cons[i].n)
                        comp = (dot(d, cons[i].n)*sgn, dot(d, t1)*sgn, dot(d, t2)*sgn)
                        z[k], z[k+1], z[k+2] = comp
                        zfull[3*i], zfull[3*i+1], zfull[3*i+2] = comp
                        k += 3
                    elif modes[i] == 2: k += 1
                A = [row + [z[r]] for r, row in enumerate(A)] + [z + [0.0]]
                b = b + [0.0]
        x = solve_small(A, b)
        if x is None: return None
        lam = [0.0]*nr
        for k, col in enumerate(cols):
            for j, cf in col: lam[j] += x[k]*cf
        if z is not None:
            # choose the internal component nu (lam += nu*zfull) closest to zero that satisfies both cones
            lo, hi = -1e300, 1e300
            for i in sticks:
                o = 3*i
                ln, l1, l2 = lam[o], lam[o+1], lam[o+2]; zn, z1, z2 = zfull[o], zfull[o+1], zfull[o+2]
                # (l1+nu z1)^2 + (l2+nu z2)^2 <= mu^2 (ln + nu zn)^2  and ln + nu zn >= 0
                qa = z1*z1 + z2*z2 - mu*mu*zn*zn; qb = 2*(l1*z1 + l2*z2 - mu*mu*ln*zn); qc = l1*l1 + l2*l2 - mu*mu*ln*ln
                if qa > 1e-300:
                    disc = qb*qb - 4*qa*qc
                    if disc < 0: lo, hi = 1.0, -1.0; break
                    sq = math.sqrt(disc); lo = max(lo, (-qb - sq)/(2*qa)); hi = min(hi, (-qb + sq)/(2*qa))
                elif qc > 0: lo, hi = 1.0, -1.0; break
                if zn > 1e-300: lo = max(lo, -ln/zn)
                elif zn < -1e-300: hi = min(hi, -ln/zn)
            if lo <= hi:
                nu = 0.0 if lo <= 0.0 <= hi else (lo if lo > 0 else hi)
                nu *= (1 - 1e-13)
                if nu != 0.0:
                    for j in range(nr): lam[j] += nu*zfull[j]
        return lam

    def solve(self, T, P, cons, h, mu):
        m = len(cons)
        self.modes_new = {}
        if m == 0:
            self.modes = {}; return
        vT, wT, vP, wP = T.vl, T.w, P.vl, P.w
        im = T.invm + P.invm
        rows = []                # (e, aT, bT, aP, bP, ufree, bias)
        for c in cons:
            n = c.n
            urel = sub(add(vT, cross(wT, c.rT)), add(vP, cross(wP, c.rP)))
            dirs = (n,) + (tangents(n) if mu > 0 else ())
            for k, e in enumerate(dirs):
                aT = cross(c.rT, e); aP = cross(c.rP, e)
                rows.append((e, aT, mv(T.Iwinv, aT), aP, mv(P.Iwinv, aP), dot(e, urel), c.g/h if k == 0 else 0.0))
        nr = len(rows)
        cvec = [r[5] + r[6] for r in rows]
        nd = 3 if mu > 0 else 1
        # quick exit: nothing closing
        if all(cvec[i*nd] >= 0 for i in range(m)):
            for c in cons: c.lam = (0.0, 0.0, 0.0)
            self.modes = {}
            return
        W = [[0.0]*nr for _ in range(nr)]
        for i in range(nr):
            ei, aTi, _, aPi, _, _, _ = rows[i]
            for j in range(i, nr):
                ej, _, bTj, _, bPj, _, _ = rows[j]
                W[i][j] = W[j][i] = im*dot(ei, ej) + dot(aTi, bTj) + dot(aPi, bPj)
        if mu == 0:
            lam = lcp_enum(W, cvec)
        else:
            lam = self.friction_solve(W, cvec, cons, rows, m, mu, h)
        # apply
        dp = [0.0, 0.0, 0.0]; dLT = [0.0, 0.0, 0.0]; dLP = [0.0, 0.0, 0.0]
        self.work_n = 0.0; self.work_t = 0.0
        upost = [cvec[i] - rows[i][6] + sum(W[i][j]*lam[j] for j in range(nr)) for i in range(nr)]
        for i in range(nr):
            e, aT, _, aP, _, uf, _ = rows[i]; l = lam[i]
            if l != 0.0:
                for k in range(3):
                    dp[k] += l*e[k]; dLT[k] += l*aT[k]; dLP[k] += l*aP[k]
                wk = l*0.5*(uf + upost[i])
                if i % nd == 0: self.work_n += wk
                else: self.work_t += wk
        if not T.fixed:
            T.p = add(T.p, dp); T.L = add(T.L, dLT); T.vel()
        if not P.fixed:
            P.p = sub(P.p, dp); P.L = sub(P.L, dLP); P.vel()
        self.warm = {}
        for i, c in enumerate(cons):
            o = i*nd
            if mu > 0:
                c.lam = (lam[o], lam[o+1], lam[o+2])
                if lam[o] > 0:
                    fv = add(add(mul(rows[o][0], lam[o]), mul(rows[o+1][0], lam[o+1])), mul(rows[o+2][0], lam[o+2]))
                    self.warm[c.key] = mul(fv, 1.0/h)
            else:
                c.lam = (lam[o], 0.0, 0.0)
        self.dp = tuple(dp)
        self.modes = self.modes_new
        self.cmode = {c.key: self.modes_new.get(c.key, (0,))[0] for c in cons}

# ----------------------------------------------------------------------------- simulation

def landing_step(T, P, F, M, loaded, pairs, prev_active, hwin, mg):
    """Event location for impacts: time (<= hwin) at which a contact that carried no force in the previous
    step closes, or None. Linear-in-time closing speed (load included), reaction changes of the contacts
    already active are neglected (they are O(h) smaller); the remainder is left to the speculative constraint."""
    if not pairs: return None
    cons = find_contacts(T, P, pairs, mg + 1e-6, -1e-3, 1e-7, max(mg, 1e-7))
    best = None
    for c in cons:
        if c.key in prev_active or c.g <= 1e-12: continue
        un0 = dot(c.n, sub(add(T.vl, cross(T.w, c.rT)), add(P.vl, cross(P.w, c.rP))))
        acc = 0.0
        if loaded:
            acc = dot(c.n, add(mul(F, T.invm), cross(mv(T.Iwinv, M), c.rT)))
        un1 = un0 + acc*hwin
        if c.g + 0.5*(un0 + un1)*hwin >= 0 and c.g + un1*hwin >= 0: continue
        # g + un0 tau + (acc/2) tau^2 = 0, smallest positive root
        if abs(acc) > 1e-30:
            disc = un0*un0 - 2*acc*c.g
            if disc < 0: continue
            sq = math.sqrt(disc)
            roots = [r for r in ((-un0 - sq)/acc, (-un0 + sq)/acc) if r > 0]
            if not roots: continue
            tau = min(roots)
        elif un0 < 0: tau = c.g/(-un0)
        else: continue
        if tau <= hwin and (best is None or tau < best): best = tau
    return best

def load_case(inputs_path, name):
    inp = json.load(open(inputs_path))
    case = [c for c in inp['cases'] if c['case'] == name][0]
    return inp, case

def angles(T, P):
    u = mv(T.R, N_AX); a = mv(P.R, N_AX); b = mv(P.R, T_AX); c = mv(P.R, K_AX)
    pitch = math.degrees(math.atan2(-dot(u, c), dot(u, a)))
    yaw = math.degrees(math.atan2(dot(u, b), dot(u, a)))
    rate = dot(sub(T.w, P.w), b)
    qd = abs(sum(x*y for x, y in zip(T.q, P.q)))
    rel = math.degrees(2*math.acos(min(1.0, qd)))
    return pitch, yaw, rate, rel

def simulate(inputs_path, name, nsub=1, margin=None, frame_dt=None, mu=None, cdamp=None, nsub_fn=None,
             shift_n=0.0, load_scale=1.0, lever=None, frames=None, log=None, damp_mode='exp',
             gap_every_frame=True, on_frame=None, detail=None, land=False, gyro=True, audit=False):
    """Run one case.  nsub = substeps per 4 ms frame (1 = the discrete comparison).
    nsub_fn(frame) may override nsub per frame.  margin = detection margin (m); default: sum of the
    two contact offsets when nsub == 1, else 0.2 m/s * h.  Returns list of per-frame records."""
    inp, case = load_case(inputs_path, name)
    fdt = inp['step_s_nominal'] if frame_dt is None else frame_dt
    nframes = inp['steps'] if frames is None else frames
    f0, f1 = inp['load_frames_inclusive']
    cd = case['tip']['angular_damping_s_inv'] if cdamp is None else cdamp
    T = Body(case['tip'], False, cd)
    P = Body(case['plate'], case['plate']['fixed'], case['plate']['angular_damping_s_inv'] if cdamp is None else cdamp)
    if shift_n: T.x = add(T.x, mul(N_AX, shift_n)); T.refresh()
    mu_ = math.sqrt(case['tip']['mu_dynamic']*case['plate']['mu_dynamic']) if mu is None else mu
    # (both bodies carry the same coefficient and static = dynamic, so the combine rule is immaterial)
    F = mul(tuple(case['applied_to_tip_about_com_world']['force_N']), load_scale)
    M = mul(tuple(case['applied_to_tip_about_com_world']['moment_Nm']), load_scale)
    if lever is not None:                       # sensitivity: moment = -|F| z t
        M = mul(T_AX, -norm(F)*lever)
    offs = case['tip']['contact_offset_m'] + case['plate']['contact_offset_m']
    solver = Solver(); solver.audit = audit
    acc = dict(W_load=0.0, D_damp=0.0, W_cn=0.0, W_ct=0.0, E_int=0.0, P_load=(0.0,)*3, P_contact=(0.0,)*3,
               H_ext=(0.0,)*3)
    recs = []
    t = 0.0
    skin = 2e-4; pairs = None; moved = 1e300
    peak_pen = 0.0; dropped = 0; nsteps = 0; nland = 0; follow_left = 0
    prev_active = frozenset()

    def record(frame, imp_n, imp_vec, zsum, imp_t, ncon, minsub_g, ang_imp=(0.0,)*3):
        pitch, yaw, rate, rel = angles(T, P)
        gap = hull_distance(T, P) if gap_every_frame else float('nan')
        recs.append(dict(frame=frame, t=(frame+1)*fdt, pitch=pitch, yaw=yaw, rate=rate, rel=rel,
                         imp_n=imp_n, imp_vec=imp_vec, z=(zsum/imp_n if imp_n > 0 else None), imp_t=imp_t, ang_imp=ang_imp,
                         gap=gap, ke=T.ke()+P.ke(), keT=T.ke(), keP=P.ke(),
                         xT=T.x, qT=T.q, vT=T.vl, wT=T.w, xP=P.x, qP=P.q, vP=P.vl, wP=P.w,
                         pT=T.p, LT=T.L, pP=P.p, LP=P.L, ncon=ncon, min_g=minsub_g, **{k: acc[k] for k in acc}))
        if on_frame: on_frame(recs[-1])

    record(-1, 0.0, (0.0,)*3, 0.0, 0.0, 0, float('nan'))
    for frame in range(nframes):
        ns = nsub_fn(frame) if nsub_fn else nsub
        h = fdt/ns
        mg = margin if margin is not None else (offs if ns == 1 else max(1e-9, 0.2*h))
        loaded = f0 <= frame <= f1
        imp_n = 0.0; imp_vec = (0.0,)*3; zsum = 0.0; imp_t = 0.0; ncon = 0; min_g = 1e300; ang_imp = (0.0,)*3
        rem = fdt; hn = fdt/ns
        while rem > 0.0:
            # nominal step hn; the last step of a frame takes what is left (between 0.2 and 1.2 hn).
            # With land=True a step is stretched or shrunk (0.2 hn .. 1.2 hn) to end exactly when a
            # gap that carried no force closes, so the impact is applied at the instant of touching.
            h = rem if rem < 1.2*hn else hn
            if land:
                tau = landing_step(T, P, F, M, loaded, pairs, prev_active, min(1.2*hn, rem), mg)
                if tau is not None and tau >= 0.2*hn and (rem - tau >= 0.2*hn or rem - tau <= 1e-9*hn):
                    h = min(tau, rem); nland += 1
            rem = rem - h if rem - h > 1e-9*hn else 0.0
            nsteps += 1
            # 1. load
            if loaded:
                v0, w0 = T.vl, T.w
                T.p = add(T.p, mul(F, h)); T.L = add(T.L, mul(M, h)); T.vel()
                acc['W_load'] += h*(dot(F, mul(add(v0, T.vl), 0.5)) + dot(M, mul(add(w0, T.w), 0.5)))
                acc['P_load'] = add(acc['P_load'], mul(F, h))
                acc['H_ext'] = add(acc['H_ext'], add(mul(cross(T.x, F), h), mul(M, h)))
            # 2. angular damping
            for B in (T, P):
                if B.cdamp and not B.fixed:
                    k0 = B.ke()
                    fac = math.exp(-B.cdamp*h) if damp_mode == 'exp' else (1.0 - B.cdamp*h)
                    dL = mul(B.L, fac - 1.0)
                    B.L = mul(B.L, fac); B.vel()
                    acc['D_damp'] += k0 - B.ke()
                    acc['H_ext'] = add(acc['H_ext'], dL)
            # 3. contact candidates
            step_move = h*(norm(sub(T.vl, P.vl)) + norm(T.w)*T.hull.rmax + norm(P.w)*P.hull.rmax) * 2.0 + 0.0
            moved += step_move
            if moved > 0.5*skin or pairs is None:
                wide = find_contacts(T, P, None, mg + skin + step_move, -1e-3 - skin, 1e-7 + skin, max(mg, 1e-7) + skin)
                pairs = [c.key for c in wide]
                moved = 0.0
            cons = find_contacts(T, P, pairs, mg, -1e-3, 1e-7, max(mg, 1e-7)) if pairs else []
            if cons and min(c.g for c in cons) < -TOL_NEG:
                cons, nd_ = filter_false_penetration(T, P, cons)
                dropped += nd_
            # 4. solve
            if cons:
                k0 = T.ke() + P.ke()
                pre_vel = (T.vl, T.w, P.vl, P.w)
                for c in cons: min_g = min(min_g, c.g)
                solver.work_n = solver.work_t = 0.0; solver.dp = (0.0,)*3; solver.t_now = t
                solver.solve(T, P, cons, h, mu_)
                acc['W_cn'] += solver.work_n; acc['W_ct'] += solver.work_t
                acc['P_contact'] = add(acc['P_contact'], solver.dp)
                if P.fixed:   # angular impulse of the support reaction about the world origin (acts on the tip)
                    for c in cons:
                        if c.lam[0] > 0:
                            t1, t2 = tangents(c.n) if mu_ > 0 else ((0.0,)*3, (0.0,)*3)
                            fv = add(add(mul(c.n, c.lam[0]), mul(t1, c.lam[1])), mul(t2, c.lam[2]))
                            acc['H_ext'] = add(acc['H_ext'], cross(c.p, fv))
                active = []; imp_world = {}
                for c in cons:
                    ln = c.lam[0]
                    if ln > 0:
                        imp_n += ln; zsum += ln*dot(sub(c.p, T.x), K_AX)
                        imp_t += math.hypot(c.lam[1], c.lam[2]); active.append(c.key)
                        if c.g < -peak_pen: peak_pen = -c.g
                        fv = mul(c.n, ln)
                        if mu_ > 0:
                            t1, t2 = tangents(c.n)
                            fv = add(fv, add(mul(t1, c.lam[1]), mul(t2, c.lam[2])))
                        ang_imp = add(ang_imp, cross(c.rT, fv))
                        imp_world[c.key] = (fv, c.p, c.n)
                imp_vec = add(imp_vec, solver.dp)
                ncon = max(ncon, len(active))
                active = frozenset(active)
            else:
                active = frozenset(); imp_world = {}; pre_vel = (T.vl, T.w, P.vl, P.w)
            if log is not None:
                changed = active != prev_active
                if changed or follow_left > 0 or (detail and detail[0] <= t < detail[1]):
                    # a contact-set change is logged together with the two steps that follow it, so that an
                    # impact (landing step + impact step) is captured completely
                    pitch, yaw, rate, rel = angles(T, P)
                    log.append(dict(t=t, t_end=t+h, h=h, active=sorted(active), follow=(not changed),
                                    lam={c.key: c.lam for c in cons if c.lam and c.lam[0] > 0},
                                    g={c.key: c.g for c in cons}, pitch=pitch, yaw=yaw, rate=rate,
                                    vT=T.vl, wT=T.w, vP=P.vl, wP=P.w, xT=T.x, ke=T.ke()+P.ke(), pre=pre_vel, imp=imp_world,
                                    qT=T.q, qP=P.q, xP=P.x, ke_pre=(k0 if cons else T.ke()+P.ke()),
                                    z={c.key: dot(sub(c.p, T.x), K_AX) for c in cons},
                                    mode=dict(getattr(solver, 'cmode', {})) if cons and mu_ > 0 else {}))
                    follow_left = 2 if changed else follow_left - 1
            prev_active = active
            # 5. positions
            k0 = T.ke() + P.ke()
            for B in (T, P):
                if B.fixed: continue
                B.x = add(B.x, mul(B.vl, h))
                w = B.w; wn = norm(w)
                if wn > 0:
                    ha = 0.5*wn*h; s = math.sin(ha)/wn
                    B.q = quat_unit(quat_mul((w[0]*s, w[1]*s, w[2]*s, math.cos(ha)), B.q))
                B.refresh()
                if not gyro: B.L = mv(B.Iw, w)      # sensitivity only: drop w x (I w)
                B.vel()
            acc['E_int'] += T.ke() + P.ke() - k0
            t += h
        record(frame, imp_n, imp_vec, zsum, imp_t, ncon, (min_g if min_g < 1e299 else float('nan')), ang_imp)
    info = dict(peak_pen=peak_pen, nsteps=nsteps, nland=nland, audit_steps=solver.audit_steps, audit_multi=solver.audit_multi[:50], audit_multi_count=len(solver.audit_multi), dropped_false_pairs=dropped, max_sweeps=solver.max_sweeps, unconverged=solver.unconverged, direct=solver.direct, gs_calls=solver.gs_calls, mu=mu_, cdamp=cd,
                F=F, M=M, margin_last=mg)
    return recs, info

if __name__ == '__main__':
    path = sys.argv[1]; name = sys.argv[2]; nsub = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    import time
    t0 = time.time()
    log = []
    recs, info = simulate(path, name, nsub=nsub, log=log)
    print('wall %.1fs' % (time.time()-t0), info)
    for r in recs:
        if r['frame'] in (-1, 0, 11, 12, 13, 14, 35, 36, 37, 39, 49, 74, 124, 249, 374, 499):
            print('%4d t=%.3f pitch=%+.6f yaw=%+.6f rel=%.6f rate=%+.6f Pn=%.6e z=%s gap=%+.3e KE=%.6e' % (
                r['frame'], r['t'], r['pitch'], r['yaw'], r['rel'], r['rate'], r['imp_n'],
                ('%+.6e' % r['z']) if r['z'] is not None else 'undef', r['gap'], r['ke']))
    print('events:', len(log))
    for e in log[:60]:
        print('  t=%.7f active=%s lam=%s pitch=%+.5f rate=%+.5f' % (e['t'], e['active'], {k: '%.4e' % v[0] for k, v in e['lam'].items()}, e['pitch'], e['rate']))
