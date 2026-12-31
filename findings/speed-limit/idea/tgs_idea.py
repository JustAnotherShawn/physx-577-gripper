#!/usr/bin/env python3
"""
tgs_model.py - reduced numerical replica of the PhysX GPU TGS contact loop for the #577 gripper.

Purpose: test the candidate bias schedule on the same arithmetic the engine uses for one free plate
between two linked prismatic jaws, without CUDA. It is NOT the engine: contact generation is replaced by
the four corners of the pad/plate overlap, the articulation by two 26.5 g sliders with a hard mimic and a
per-iteration joint-speed clamp, and friction by two anchors per patch.

What is copied from V5 (file, function):
  * normal row            solveExtContactBlockTGS, gpusolver/src/CUDA/solver.cuh
        sep     = max(minPen, separation + relative normal motion so far)
        biased  = min(-maxPenBias, biasCoefficient * sep)
        dF      = recip*biased - normalVel*velMultiplier, clamped to [-applied, maxImpulse - applied]
  * prep                  setupFinalizeExtSolverConstraintsBlockTGS, artiConstraintPrep2.cu
        biasCoefficient = separated ? -1/stepDt : -coeff/stepDt, coeff = min(0.9, 2/sqrt(nPos))
        minNormalForce  = 0.25 * mean over points of max((-pen/dt - vrel) * velMultiplier, 0)
  * friction rows         same functions: position error * (1/stepDt), velMultiplier = coeff/resp, Coulomb disk
        on the accumulated normal impulse, static = dynamic = mu * 0.5 for two anchors
  * iteration order       PxgTGSCudaSolverCore::solve: contacts, then joint rows (drive, speed clamp, mimic),
        then integrate by stepDt; after nPos iterations nVel iterations with minPen = 0 and no integration.

Candidate (switch `candidate=True`): a contact point whose depth exceeds what the depenetration cap can
remove in FRAC of the step is marked at prep; its penetration bias is used only while elapsedTime < FRAC*dt,
Candidate (switch `candidate=True`), three rules for a contact point whose requested bias exceeds the cap at prep:
  1. push window: until elapsedTime >= FRAC*dt the row is solved as in V5, but its accumulated impulse may not exceed
     BUDGET * recipResponse * cap (what separates the pair at the cap speed if both bodies were free);
  2. give-back: at the first visit after the window, each body gets back at most the impulse that stops its own
     normal motion in the push direction, never more than the row applied;
  3. from then on the row has no penetration bias for the rest of the step (as in the velocity iterations).
  Also at prep: the friction preload estimate of a marked point drops the overlap term (-pen/dt) and keeps the approach.
Rows that are not marked are untouched, so a step without a marked row is arithmetically identical to V5.

Candidate 3 (switch `candidate=3`) is candidate 2 with the per-body return made independent of the frame:
  * a rigid body (the plate) may give back what the row has given it, impulse * response, less the part of the
    impulse that answered a real approach;
  * an articulation link (the jaw) may give back what it has gained in the push direction since the start of the step
    (its velocity before any row of its patch has acted), where a push that answers a real approach moves that
    reference along.
Candidate 2 measured both in absolute velocity, which takes momentum from a pair that is moving together.

Candidate 2 (switch `candidate=2`; `candidate=True` or 1 is candidate 1, unchanged):
  * every point that starts the step overlapped is marked (requested bias above `mark_speed`, default 0), not only
    those whose request exceeds the cap;
  * per-body return: whenever a marked row would reduce its impulse, each body gives back in proportion to its own
    motion in the push direction, at most that motion and at most what the row applied (V5 splits the reduction by
    free response, which the joint speed clamp then cancels on the finger);
  * a deep point (request above the cap) also keeps candidate 1's push window and budget; when the window ends its
    penetration bias is off for the rest of the step. The one-off give-back of candidate 1 is covered by the
    per-body return;
  * the friction preload estimate of every marked point counts approach only.
The right pad's points are listed in mirrored order (mirror=True); with identical order the model stays symmetric and
does not show the twist that V5 shows on the device when both sides are embedded.
"""
import math, sys

def dot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def mul(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def norm(a): return math.sqrt(dot(a, a))
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz)
def qrot(q, v):
    x, y, z, w = q
    R = ((1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)), (2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)), (2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)))
    return (dot(R[0], v), dot(R[1], v), dot(R[2], v))
def qinvrot(q, v): return qrot((-q[0], -q[1], -q[2], q[3]), v)
def qnorm(q):
    l = math.sqrt(sum(c*c for c in q)); return tuple(c/l for c in q)

# ---- fixture constants (fixtures/original_10.usda and the BITS -1 records) ----------------------------
M_PLATE = 1.24
I_LOCAL = (0.00469846, 0.00943474, 0.0141125)       # principal inertia, plate local x,y,z
COM_LOCAL = (0.0, 0.0, 0.007)
PLATE_HALF = (0.151, 0.1065)                         # local x, y half sizes; local z from 0.002 to 0.012
Z_FACE_LEFT, Z_FACE_RIGHT = 0.012, 0.002            # plate local z of the faces seen by link7 / link8
M_JAW = 0.0265
JAW_VMAX = 0.1
JAW_Z = (0.13503 - 0.0715, 0.13503 + 0.005)         # world z extent of the pads
PAD_Y = 0.028
CONTACT_OFFSET = 2 * 0.00055556
MU = 0.5

class State:
    def __init__(self, p=(0.0055, 0.0, 0.25), q=(0.0, -0.70710678, 0.0, 0.70710678), v=(0.0,)*3, w=(0.0,)*3, q7=0.006, q8=None, qd7=0.0):
        self.q = qnorm(q)
        self.xc = add(p, qrot(self.q, COM_LOCAL))    # plate COM, world
        self.v = v; self.w = w
        self.q7 = q7; self.q8 = -q7 if q8 is None else q8
        self.qd7 = qd7; self.qd8 = -qd7
    def actor_p(self): return sub(self.xc, qrot(self.q, COM_LOCAL))
    def iinv(self, a):
        l = qinvrot(self.q, a)
        return qrot(self.q, (l[0]/I_LOCAL[0], l[1]/I_LOCAL[1], l[2]/I_LOCAL[2]))
    def energy(self):
        l = qinvrot(self.q, self.w)
        return 0.5*M_PLATE*dot(self.v, self.v) + 0.5*sum(I_LOCAL[i]*l[i]*l[i] for i in range(3))
    def jaw_energy(self): return 0.5*M_JAW*(self.qd7**2 + self.qd8**2)
    def face_x(self, side, y, z):
        """world x of the plate face (side 0 = left/link7, 1 = right/link8) at world (y, z)"""
        zl = Z_FACE_LEFT if side == 0 else Z_FACE_RIGHT
        p0 = add(self.actor_p(), qrot(self.q, (0.0, 0.0, zl)))
        n = qrot(self.q, (0.0, 0.0, 1.0))
        return p0[0] - (n[1]*(y - p0[1]) + n[2]*(z - p0[2]))/n[0]
    def gaps(self):
        """signed gaps (m): min over the four pad/plate overlap corners per side; negative = embedded"""
        out = []
        for side in (0, 1):
            g = 1e9
            for y, z in self.corners():
                xf = self.face_x(side, y, z)
                g = min(g, (xf - (-self.q7)) if side == 0 else ((-self.q8) - xf))
            out.append(g)
        return out
    def corners(self):
        bottom = min(add(self.actor_p(), qrot(self.q, (sx*PLATE_HALF[0], 0.0, 0.007)))[2] for sx in (-1, 1))
        zlo = max(bottom, JAW_Z[0]); zhi = JAW_Z[1]
        return [(PAD_Y, zhi), (-PAD_Y, zhi), (-PAD_Y, zlo), (PAD_Y, zlo)]

class Row: pass

def step(S, dt, npos=64, nvel=1, vcap=3.0, drive=None, candidate=False, frac=0.5, budget=2.0, mirror=True, restitution=0.0, trace=None, mu=MU,
         jaw_vmax=JAW_VMAX, max_impulse=1e30, mark_speed=0.0, limit_total=False, withdraw=False):
    """One PxScene step of length dt. Returns dict with per-side normal impulse sums."""
    hs = dt/npos
    coeff = min(0.9, 2.0/math.sqrt(npos))
    # ---------------- prep
    patches = []
    for side in (0, 1):
        nrm = (1.0, 0.0, 0.0) if side == 0 else (-1.0, 0.0, 0.0)        # direction that pushes the plate away from this jaw
        jaw_x = -S.q7 if side == 0 else -S.q8
        jaw_v = -S.qd7 if side == 0 else -S.qd8
        rows = []; prepF = 0.0
        cs = S.corners()
        if side == 1 and mirror: cs = [cs[1], cs[0], cs[3], cs[2]]
        for y, z in cs:
            xf = S.face_x(side, y, z)
            sep = (xf - jaw_x) if side == 0 else (jaw_x - xf)
            if sep > CONTACT_OFFSET: continue
            r = sub((xf, y, z), S.xc)
            R = Row(); R.r = r; R.raXn = cross(r, nrm); R.sep0 = sep; R.applied = 0.0
            R.resp_p = 1.0/M_PLATE + dot(R.raXn, S.iinv(R.raXn)); R.resp_j = 1.0/M_JAW
            R.recip = 1.0/(R.resp_p + R.resp_j)
            R.bias = (-1.0/hs) if sep > 0.0 else (-coeff/hs)
            vrel = dot(nrm, add(S.v, cross(S.w, r))) - nrm[0]*jaw_v
            R.target = (-vrel*restitution) if (restitution > 0 and vrel < -0.2 and -vrel > sep/dt) else 0.0   # bounce threshold as an assumption
            # candidate marker (stored by prep in the unused compliant-contact slot of a rigid contact point):
            #   state > 0 : time at which the row re-checks itself; set when the requested bias exceeds the cap
            #   state = 0 : ordinary row;   state < 0 : released, no penetration bias for the rest of the step
            R.state = 0.0
            deep = sep < 0.0 and R.bias*sep > vcap                     # the requested bias exceeds the cap
            R.wd = bool(withdraw and deep); R.wrel = False   # a deep point withdraws its whole impulse at half the step
            R.ref1 = nrm[0]*jaw_v      # candidate 3: the jaw's normal velocity before any row of this patch has acted in this step
            R.legit = 0.0              # candidate 3: impulse the row has applied in answer to a real approach
            if candidate in (2, 3):
                # candidates 2 and 3: every point that starts the step overlapped is marked. state -2 = shallow (bias as in V5),
                # state > 0 = deep (push window, value = its end), state -1 = deep and released (no penetration bias)
                if sep < 0.0 and R.bias*sep > mark_speed:
                    R.state = frac*dt if deep else -2.0
            elif candidate and deep:
                R.state = frac*dt
            prepF += max((R.target + ((0.0 if R.state != 0.0 else -sep/dt) - vrel))*R.recip, 0.0)   # candidate: a marked point counts its approach only
            rows.append(R)
        if not rows: continue
        P = Row(); P.side = side; P.n = nrm; P.rows = rows; P.minN = 0.25*prepF/len(rows)
        P.t = ((0.0, nrm[0], 0.0), (0.0, 0.0, 1.0))
        P.fr = []
        for a in ([0, 2] if len(rows) >= 3 else list(range(min(2, len(rows))))):
            for t in P.t:
                F = Row(); F.r = rows[a].r; F.t = t; F.raXt = cross(F.r, t); F.applied = 0.0
                F.resp = 1.0/M_PLATE + dot(F.raXt, S.iinv(F.raXt)); F.vm = coeff/F.resp
                P.fr.append(F)
        P.mus = mu*(0.5 if len(P.fr) == 4 else 1.0)
        patches.append(P)
    dP = (0.0, 0.0, 0.0); dTh = (0.0, 0.0, 0.0); dJ = [0.0, 0.0]         # accumulated motion this step (plate lin, ang, jaw x)
    released = [0]

    def solve(minPen, elapsed):
        nonlocal S
        for P in patches:
            n = P.n; side = P.side
            acc = 0.0
            for R in P.rows:
                jaw_v = -S.qd7 if side == 0 else -S.qd8
                nv = dot(n, S.v) + dot(S.w, R.raXn) - n[0]*jaw_v
                sep = R.sep0 + dot(n, dP) + dot(dTh, R.raXn) - n[0]*dJ[side] - R.target*elapsed
                if candidate in (2, 3):
                    if R.state > 0.0 and elapsed >= R.state and minPen < 0.0:
                        R.state = -1.0; released[0] += 1                      # end of the push window of a deep point
                elif R.state > 0.0 and elapsed >= R.state:
                    if minPen < 0.0:
                        # End of the push window. Give back the part of this row's impulse that is still moving
                        # the two bodies apart: per body at most what stops its own motion in the push direction,
                        # never more than the row applied, and only while the pair separates faster than its target.
                        v0n = dot(n, S.v) + dot(S.w, R.raXn)                 # plate, along the push direction
                        v1n = n[0]*jaw_v                                      # jaw, same axis (it is pushed along -n)
                        e = (v0n - v1n) - R.target
                        j0 = j1 = 0.0
                        if e > 0.0 and R.applied > 0.0:
                            j0 = min(R.applied, min(e, max(0.0, v0n))/R.resp_p)
                            e -= j0*R.resp_p
                            j1 = min(R.applied, min(e, max(0.0, -v1n))/R.resp_j)
                        S.v = add(S.v, mul(n, -j0/M_PLATE)); S.w = add(S.w, mul(S.iinv(R.raXn), -j0))
                        if side == 0: S.qd7 += -n[0]*j1/M_JAW
                        else: S.qd8 += -n[0]*j1/M_JAW
                        R.applied -= max(j0, j1); R.state = -1.0; released[0] += 1
                        if trace is not None: trace.append((elapsed, side, id(R), sep, 0.0, nv, -j0, R.applied))
                        acc += R.applied
                        continue                                              # the row is solved again on its next visit
                    R.state = 0.0
                if R.wd and not R.wrel and elapsed >= frac*dt and minPen < 0.0:
                    w = R.applied                                             # equal and opposite: the row takes back everything
                    S.v = add(S.v, mul(n, -w/M_PLATE)); S.w = add(S.w, mul(S.iinv(R.raXn), -w))
                    if side == 0: S.qd7 += -n[0]*w/M_JAW
                    else: S.qd8 += -n[0]*w/M_JAW
                    R.applied = 0.0; R.wrel = True; released[0] += 1
                    continue
                mp = 0.0 if (R.state == -1.0 or R.wrel) else minPen
                sep = max(mp, sep)
                biased = min(vcap, R.bias*sep)
                dF = R.recip*biased - (nv - R.target)*R.recip
                dF = max(dF, -R.applied)
                if candidate in (2, 3) and R.state != 0.0 and dF < 0.0:
                    # Candidate 2, per-body return. The row wants to reduce its impulse because the pair separates faster
                    # than it asks for. V5 would split the reduction by free response; here each body gives back in
                    # proportion to its own motion in the push direction, at most that motion, at most what the row applied.
                    lim = R.applied
                    v0n = dot(n, S.v) + dot(S.w, R.raXn)                     # plate, along the push direction
                    v1n = n[0]*jaw_v                                          # jaw, same axis (it is pushed along -n)
                    e = (v0n - v1n) - R.target - biased                       # separating speed above the request
                    if candidate == 3:
                        # Candidate 3: nothing here depends on the frame. The plate is a rigid body, so what the row has given
                        # it is exactly impulse * response; only the part that did not answer a real approach is on offer.
                        # The jaw is an articulation link whose joint limit may have cancelled its share, so count what it
                        # has actually gained in the push direction since the start of the step.
                        own0 = max(0.0, R.applied - R.legit)*R.resp_p; own1 = max(0.0, R.ref1 - v1n)
                    else:
                        own0 = max(0.0, v0n); own1 = max(0.0, -v1n)             # candidate 2: absolute velocities (the two-sphere defect)
                    own = own0 + own1
                    j0 = j1 = 0.0
                    if e > 0.0 and own > 0.0:
                        take = min(e, own)/own
                        j0 = min(lim, take*own0/R.resp_p); j1 = min(lim, take*own1/R.resp_j)
                    S.v = add(S.v, mul(n, -j0/M_PLATE)); S.w = add(S.w, mul(S.iinv(R.raXn), -j0))
                    if side == 0: S.qd7 += -n[0]*j1/M_JAW
                    else: S.qd8 += -n[0]*j1/M_JAW
                    R.applied -= max(j0, j1); acc += R.applied
                    if trace is not None: trace.append((elapsed, side, id(R), sep, biased, nv, -j0, R.applied))
                    continue
                cap_f = max_impulse
                if R.state > 0.0:
                    # candidate: while a marked row pushes, its accumulated impulse may not exceed what would
                    # separate the two bodies at the cap speed if both were free (times BUDGET). Anything beyond
                    # that is being absorbed by a joint limit or by another contact.
                    cap_f = min(cap_f, budget*R.recip*vcap)
                newF = min(R.applied + dF, cap_f); dF = newF - R.applied
                if candidate == 3 and R.state != 0.0 and dF > 0.0:
                    # the part of this push that answers a real approach (not the penetration bias) slows the jaw for good:
                    # its reference moves with it, so a later return cannot give that speed back
                    part = min(dF, max(0.0, -(nv - R.target)*R.recip))
                    R.legit += part; R.ref1 -= part*R.resp_j
                R.applied = newF; acc += newF
                S.v = add(S.v, mul(n, dF/M_PLATE)); S.w = add(S.w, mul(S.iinv(R.raXn), dF))
                if side == 0: S.qd7 += n[0]*dF/M_JAW          # jaw gets -dF*n in world x; qd = -vx
                else: S.qd8 += n[0]*dF/M_JAW
                if trace is not None: trace.append((elapsed, side, id(R), sep, biased, nv, dF, newF))
            acc = max(acc, P.minN)
            lim = P.mus*acc
            for k in range(0, len(P.fr), 2):
                f0, f1 = P.fr[k], P.fr[k+1]
                tot = []
                for F in (f0, f1):
                    nv = dot(F.t, S.v) + dot(S.w, F.raXt)
                    err = dot(F.t, dP) + dot(dTh, F.raXt)
                    tot.append(F.applied - (err/hs)*F.vm - nv*F.vm)
                mag = math.hypot(tot[0], tot[1])
                ratio = (min(lim, mag)/mag) if mag > lim else 1.0
                for F, tt in ((f0, tot[0]), (f1, tot[1])):
                    newF = tt*ratio; dF = newF - F.applied; F.applied = newF
                    S.v = add(S.v, mul(F.t, dF/M_PLATE)); S.w = add(S.w, mul(S.iinv(F.raXt), dF))

    lim = [0.0, 0.0]
    def joints(dt_force):
        nonlocal S
        if drive is not None and dt_force > 0.0:
            k, d, fmax = drive
            f = max(-fmax, min(fmax, -k*S.q7 - d*S.qd7))
            S.qd7 += f*dt_force/M_JAW
        if limit_total:
            # the speed limit as a row with its own accumulated impulse (one signed scalar per jaw, in velocity units)
            f7 = S.qd7 - lim[0]; n7 = max(-jaw_vmax, min(jaw_vmax, f7)); lim[0] = n7 - f7; S.qd7 = n7
            f8 = S.qd8 - lim[1]; n8 = max(-jaw_vmax, min(jaw_vmax, f8)); lim[1] = n8 - f8; S.qd8 = n8
        else:
            S.qd7 = max(-jaw_vmax, min(jaw_vmax, S.qd7)); S.qd8 = max(-jaw_vmax, min(jaw_vmax, S.qd8))
        a = 0.5*(S.qd7 - S.qd8); S.qd7 = a; S.qd8 = -a                    # hard mimic q8 = -q7

    elapsed = 0.0
    for it in range(npos):
        solve(-1e30, elapsed)
        joints(hs)
        S.xc = add(S.xc, mul(S.v, hs)); dP = add(dP, mul(S.v, hs)); dTh = add(dTh, mul(S.w, hs))
        wn = norm(S.w)
        if wn > 0.0:
            h = 0.5*wn*hs; s = math.sin(h)/wn
            S.q = qnorm(qmul((S.w[0]*s, S.w[1]*s, S.w[2]*s, math.cos(h)), S.q))
        S.q7 += S.qd7*hs; S.q8 += S.qd8*hs
        dJ[0] += -S.qd7*hs; dJ[1] += -S.qd8*hs
        elapsed += hs
    for it in range(nvel):
        solve(0.0, elapsed)
        joints(0.0)
    out = {'L': 0.0, 'R': 0.0, 'Lpts': [], 'Rpts': [], 'fric': 0.0, 'released': released[0]}
    for P in patches:
        key = 'L' if P.side == 0 else 'R'
        out[key] = sum(R.applied for R in P.rows); out[key+'pts'] = [R.applied for R in P.rows]
        out['fric'] += sum(abs(F.applied) for F in P.fr)
    return out

def run(S, dts, label='', every=1, **kw):
    t = 0.0; rows = []
    g = S.gaps()
    rows.append((-1, 0.0, 0.0, 0.0, g[0]*1e3, g[1]*1e3, S.energy(), S.v[0], norm(S.w), S.jaw_energy()))
    for i, dt in enumerate(dts):
        o = step(S, dt, **kw); t += dt
        g = S.gaps()
        rows.append((i, t*1e6, o['L'], o['R'], g[0]*1e3, g[1]*1e3, S.energy(), S.v[0], norm(S.w), S.jaw_energy()))
    return rows

def show(rows, idx=None, label=''):
    for r in rows:
        if idx is None or r[0] in idx:
            print('%-16s n=%3d t=%7.0f L=%8.5f R=%8.5f gL=%8.4f gR=%8.4f E=%9.6f vx=%8.5f spin=%7.3f jawJ=%.5f' % ((label,) + r))

if __name__ == '__main__':
    # reproduce slow.cpp mode 2 (left -0.5 mm, right +2.5 mm, at rest, no drive), 100 us calls
    for cand in (False, True):
        S = State(p=(0.0055, 0.0, 0.25), q7=0.006)
        rows = run(S, [1e-4]*30, candidate=cand)
        show(rows, [-1, 0, 1, 2, 3, 4, 6, 10, 20, 29], 'mode2 cand=%d' % cand)
