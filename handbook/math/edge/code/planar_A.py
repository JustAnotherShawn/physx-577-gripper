#!/usr/bin/env python3
"""
planar_A.py - event-resolved reference for case A (fixed frictionless plate).

Case A is planar to rounding accuracy: the tip's principal axes are (n, t, k), its COM sits on
the plane t = 0 through the plate edge (offset 7e-9 m), force is along -n and the moment is
about t.  The motion is therefore in the (n, k) plane with pitch theta about t.

Coordinates   q = (cn, ck, th)      COM along n, COM along k, pitch about +t
              u  = R n = n cos th - k sin th      (tip front-face inward normal direction)
              Rk = R k = k cos th + n sin th
Unilateral contacts (gap >= 0, normal force lam >= 0, frictionless, e = 0):
  B : tip bottom-front edge on the plate edge line n = ne   (edge-edge, normal = n)
        gB = cn - a cos th - b sin th - ne
  T : plate vertex P0 on the tip front face                  (vertex-face, normal = u)
        gT = (cn - ne) cos th - (ck - z0) sin th - a
with a = 5 mm (COM to front face), b = 3 mm (COM to bottom face), (ne, z0) = position of P0.
Equations of motion  M qdd = f + J^T lam,  M = diag(m, m, I_t),  f = (-F, 0, +Mt) while loaded.
Free flight is integrated in closed form (constant acceleration); contact phases with RK4 and
constraint projection; events (impact, lift-off, load on/off, frame ends) are located by bisection.
Impacts: Moreau/Newton e = 0 law = kinetic-metric projection onto the admissible velocities
(LCP over all closed contacts).
"""
import math, sys, json
import sim3d
from sim3d import dot, sub, mv, N_AX, T_AX, K_AX

class Model:
    def __init__(self, inputs_path, lever=None, shift_n=0.0, t_on=None, t_off=None, v_scale=1.0):
        inp, case = sim3d.load_case(inputs_path, 'A')
        T = sim3d.Body(case['tip'], False, 0.0); P = sim3d.Body(case['plate'], True, 0.0)
        self.m = T.m
        self.I = dot(T_AX, mv(T.Ib, T_AX))
        self.I_offdiag = (dot(N_AX, mv(T.Ib, T_AX)), dot(K_AX, mv(T.Ib, T_AX)), dot(N_AX, mv(T.Ib, K_AX)))
        rel = [sub(v, T.x) for v in T.wv]
        front = [r for r in rel if dot(r, N_AX) < 0]
        self.a = -sum(dot(r, N_AX) for r in front)/len(front)
        self.b = -min(dot(r, K_AX) for r in front)          # COM to bottom face
        self.btop = max(dot(r, K_AX) for r in front)
        self.ne = dot(P.wv[0], N_AX); self.z0 = dot(P.wv[0], K_AX); self.z5 = dot(P.wv[5], K_AX)
        F = tuple(case['applied_to_tip_about_com_world']['force_N']); Mo = tuple(case['applied_to_tip_about_com_world']['moment_Nm'])
        self.F = -dot(F, N_AX); self.Mt = dot(Mo, T_AX)
        if lever is not None: self.Mt = -self.F*lever
        f0, f1 = inp['load_frames_inclusive']; self.dt = inp['step_s_nominal']; self.nframes = inp['steps']
        self.t_on = f0*self.dt if t_on is None else t_on
        self.t_off = (f1+1)*self.dt if t_off is None else t_off
        v = tuple(case['tip']['v_com_world_m_s'])
        self.y0 = [dot(T.x, N_AX) + shift_n, dot(T.x, K_AX), 0.0, dot(v, N_AX)*v_scale, dot(v, K_AX), 0.0]

    # gaps, Jacobians, Jdot*v
    def gB(self, y): return y[0] - self.a*math.cos(y[2]) - self.b*math.sin(y[2]) - self.ne
    def gT(self, y): return (y[0]-self.ne)*math.cos(y[2]) - (y[1]-self.z0)*math.sin(y[2]) - self.a
    def JB(self, y): return (1.0, 0.0, self.a*math.sin(y[2]) - self.b*math.cos(y[2]))
    def JT(self, y):
        c, s = math.cos(y[2]), math.sin(y[2])
        return (c, -s, -(y[0]-self.ne)*s - (y[1]-self.z0)*c)
    def JdvB(self, y): return (self.a*math.cos(y[2]) + self.b*math.sin(y[2]))*y[5]**2
    def JdvT(self, y):
        c, s = math.cos(y[2]), math.sin(y[2]); w = y[5]
        return -2*y[3]*w*s - 2*y[4]*w*c - w*w*((y[0]-self.ne)*c - (y[1]-self.z0)*s)
    def gap(self, k, y): return self.gB(y) if k == 'B' else self.gT(y)
    def J(self, k, y): return self.JB(y) if k == 'B' else self.JT(y)
    def Jdv(self, k, y): return self.JdvB(y) if k == 'B' else self.JdvT(y)
    def zc(self, k, y):
        """height of the contact point relative to the tip COM, world k"""
        if k == 'B': return self.a*math.sin(y[2]) - self.b*math.cos(y[2])
        return self.z0 - y[1]
    def wface(self, y):
        """position of P0 on the tip face, along the body k axis (must stay within [-b, btop])"""
        return -((y[0]-self.ne)*math.sin(y[2]) + (y[1]-self.z0)*math.cos(y[2]))
    def force(self, loaded): return (-self.F, 0.0, self.Mt) if loaded else (0.0, 0.0, 0.0)
    def Minv(self): return (1/self.m, 1/self.m, 1/self.I)
    def ke(self, y): return 0.5*self.m*(y[3]**2 + y[4]**2) + 0.5*self.I*y[5]**2

    def lam_for(self, S, y, loaded):
        """multipliers of the active set S (tuple of keys) and accelerations"""
        Mi = self.Minv(); f = self.force(loaded)
        Js = [self.J(k, y) for k in S]
        n = len(S)
        A = [[sum(Js[i][c]*Mi[c]*Js[j][c] for c in range(3)) for j in range(n)] for i in range(n)]
        bb = [sum(Js[i][c]*Mi[c]*f[c] for c in range(3)) + self.Jdv(S[i], y) for i in range(n)]
        if n == 0: lam = []
        elif n == 1: lam = [-bb[0]/A[0][0]]
        else:
            det = A[0][0]*A[1][1] - A[0][1]*A[1][0]
            lam = [(-bb[0]*A[1][1] + bb[1]*A[0][1])/det, (-bb[1]*A[0][0] + bb[0]*A[1][0])/det]
        acc = [Mi[c]*(f[c] + sum(lam[i]*Js[i][c] for i in range(n))) for c in range(3)]
        return lam, acc

    def accel_lcp(self, closed, y, loaded):
        """choose the active set among closed contacts (zero gap, zero normal velocity):
        lam >= 0, gap acceleration >= 0, complementary."""
        closed = tuple(closed)
        subsets = [()]
        for k in closed: subsets += [s + (k,) for s in subsets]
        for S in sorted(subsets, key=len):
            lam, acc = self.lam_for(S, y, loaded)
            if any(l < -1e-15 for l in lam): continue
            ok = True
            for k in closed:
                if k in S: continue
                J = self.J(k, y)
                gdd = sum(J[c]*acc[c] for c in range(3)) + self.Jdv(k, y)
                if gdd < -1e-12: ok = False
            if ok: return S
        raise RuntimeError('no consistent contact set')

    def impact(self, closed, y):
        """Moreau e=0 impact over the closed contacts. Returns new y and impulses dict."""
        Mi = self.Minv(); closed = tuple(closed)
        v = y[3:6]
        Js = {k: self.J(k, y) for k in closed}
        pre = {k: sum(Js[k][c]*v[c] for c in range(3)) for k in closed}
        subsets = [()]
        for k in closed: subsets += [s + (k,) for s in subsets]
        for S in sorted(subsets, key=len):
            n = len(S)
            A = [[sum(Js[S[i]][c]*Mi[c]*Js[S[j]][c] for c in range(3)) for j in range(n)] for i in range(n)]
            rhs = [-pre[k] for k in S]
            if n == 0: P = []
            elif n == 1: P = [rhs[0]/A[0][0]]
            else:
                det = A[0][0]*A[1][1] - A[0][1]*A[1][0]
                P = [(rhs[0]*A[1][1] - rhs[1]*A[0][1])/det, (rhs[1]*A[0][0] - rhs[0]*A[1][0])/det]
            if any(p < 0 for p in P): continue
            vn = [v[c] + Mi[c]*sum(P[i]*Js[S[i]][c] for i in range(n)) for c in range(3)]
            post = {k: sum(Js[k][c]*vn[c] for c in range(3)) for k in closed}
            if all(post[k] >= -1e-15 for k in closed):
                return y[:3] + vn, dict(zip(S, P)), pre, post
        raise RuntimeError('impact LCP failed')

def run(model, hmax=2e-6, hfree=1e-4, tol=1e-13, t_end=None, verbose=False, max_events=10000, start=None, settle_w=2e-3):
    """Returns (frames, events). frames: per-frame records at t=(i+1)*dt; events: list of dicts."""
    M = model
    y = list(M.y0); t = 0.0
    S = ()                                   # active contact set
    if start is not None:
        t, y, S = start[0], list(start[1]), tuple(start[2])
    t_end = M.nframes*M.dt if t_end is None else t_end
    events = []; frames = []
    imp = {'B': 0.0, 'T': 0.0}; zimp = 0.0     # per-frame impulse accumulators
    gen = [0.0, 0.0, 0.0]                      # per-frame generalised contact impulse (n, k, moment about t)
    cum = [0.0, 0.0, 0.0]                      # cumulative
    work_contact_loss = 0.0
    def loaded_at(tt): return M.t_on <= tt < M.t_off
    def deriv(yy, loaded, S):
        lam, acc = M.lam_for(S, yy, loaded)
        return [yy[3], yy[4], yy[5]] + acc, lam
    def rk4(yy, h, loaded, S):
        k1, l1 = deriv(yy, loaded, S)
        k2, l2 = deriv([yy[i] + 0.5*h*k1[i] for i in range(6)], loaded, S)
        k3, l3 = deriv([yy[i] + 0.5*h*k2[i] for i in range(6)], loaded, S)
        k4, l4 = deriv([yy[i] + h*k3[i] for i in range(6)], loaded, S)
        yn = [yy[i] + h/6*(k1[i] + 2*k2[i] + 2*k3[i] + k4[i]) for i in range(6)]
        lint = [h/6*(l1[i] + 2*l2[i] + 2*l3[i] + l4[i]) for i in range(len(S))]
        return yn, lint
    def project(yy, S):
        # restore g = 0 and gdot = 0 for the active contacts by correcting cn (and vn)
        for k in S:
            J = M.J(k, yy)
            yy[0] -= M.gap(k, yy)/J[0]
            J = M.J(k, yy)
            yy[3] -= (J[0]*yy[3] + J[1]*yy[4] + J[2]*yy[5])/J[0]
        return yy
    def step(yy, h, loaded, S):
        if not S:   # closed form
            f = M.force(loaded); Mi = M.Minv()
            a = [Mi[c]*f[c] for c in range(3)]
            return [yy[i] + yy[3+i]*h + 0.5*a[i]*h*h for i in range(3)] + [yy[3+i] + a[i]*h for i in range(3)], []
        yn, lint = rk4(yy, h, loaded, S)
        if len(S) == 1: yn = project(yn, S)
        return yn, lint
    def check(yy, S, loaded, ystart):
        """returns list of triggered events for state yy (ystart = state at the start of the step:
        a gap only 'closes' if it was open there, which excludes the meaningless negative values the
        two gap functions take when the tip is far away or turned round)"""
        out = []
        for k in ('B', 'T'):
            if k not in S and M.gap(k, yy) < -tol and valid(k, yy) and M.gap(k, ystart) >= -tol: out.append(('close', k))
        if S:
            lam, _ = M.lam_for(S, yy, loaded)
            for k, l in zip(S, lam):
                if l < 0: out.append(('release', k))
        return out
    def valid(k, yy):
        if k == 'B':
            z = yy[1] + M.zc('B', yy)
            return M.z5 <= z <= M.z0 + 1e-9
        w = M.wface(yy)
        return -M.b - 1e-9 <= w <= M.btop + 1e-9
    frame = int(math.floor(t/M.dt + 1e-9))
    frames.append(dict(frame=frame-1, t=t, y=list(y), impB=0.0, impT=0.0, z=None, S=S, ke=M.ke(y)))
    def resting(yy):
        out = []
        for k in ('B', 'T'):
            J = M.J(k, yy)
            if abs(M.gap(k, yy)) < 1e-10 and abs(J[0]*yy[3] + J[1]*yy[4] + J[2]*yy[5]) < 1e-8 and valid(k, yy): out.append(k)
        return tuple(out)
    nev = 0
    while t < t_end - 1e-15:
        loaded = loaded_at(t + 1e-12)
        # next scheduled stop
        stops = [(frame+1)*M.dt]
        for ts in (M.t_on, M.t_off):
            if ts > t + 1e-15: stops.append(ts)
        tstop = min(stops)
        h = min(hmax if S else hfree, tstop - t)
        yn, lint = step(y, h, loaded, S)
        ev = check(yn, S, loaded, y)
        if ev:
            lo, hi = 0.0, h
            for _ in range(200):
                mid = 0.5*(lo+hi)
                ym, _ = step(y, mid, loaded, S)
                if check(ym, S, loaded, y): hi = mid
                else: lo = mid
                if hi - lo < 1e-16: break
            yn, lint = step(y, lo, loaded, S)
            h = lo
            # which event fires just after lo
            yh, _ = step(y, hi, loaded, S)
            ev = check(yh, S, loaded, y)
        for k, li in zip(S, lint):
            imp[k] += li; zimp += li*0.5*(M.zc(k, y) + M.zc(k, yn))
            J0 = M.J(k, y); J1 = M.J(k, yn)
            for c in range(3):
                gen[c] += li*0.5*(J0[c] + J1[c]); cum[c] += li*0.5*(J0[c] + J1[c])
        y = yn; t += h
        if ev:
            nev += 1
            if nev > max_events: raise RuntimeError('too many events (Zeno?) at t=%g' % t)
            kinds = [e[0] for e in ev]
            if 'close' in kinds:
                newk = [e[1] for e in ev if e[0] == 'close']
                closed = tuple(sorted(set(S) | set(newk)))
                ke0 = M.ke(y)
                ypre = list(y)
                y, P, pre, post = M.impact(closed, y)
                for k, p in P.items():
                    imp[k] += p; zimp += p*M.zc(k, y)
                    J0 = M.J(k, y)
                    for c in range(3):
                        gen[c] += p*J0[c]; cum[c] += p*J0[c]
                # contacts that remain closed after the impact
                still = [k for k in closed if abs(post[k]) < 1e-13]
                settled = False
                if len(closed) == 2 and abs(y[5]) < settle_w and abs(y[3]) < settle_w*M.b:
                    # rocking has died out (Zeno limit): seat the face on the line
                    y[3] = 0.0; y[5] = 0.0; still = list(closed); settled = True
                S = M.accel_lcp(still, y, loaded)
                events.append(dict(t=t, type='impact', new=newk, closed=closed, P=P, pre=pre, post=post,
                                   ypre=ypre, ypost=list(y), dKE=M.ke(y)-ke0, S=S, settled=settled,
                                   z={k: M.zc(k, y) for k in closed}, gaps={k: M.gap(k, y) for k in ('B', 'T')}))
                work_contact_loss += M.ke(y) - ke0
            else:
                rel = [e[1] for e in ev]
                closed = tuple(sorted(set(S) | set(resting(y))))
                Sn = M.accel_lcp(closed, y, loaded)
                events.append(dict(t=t, type='release', rel=rel, y=list(y), S=Sn, gaps={k: M.gap(k, y) for k in ('B', 'T')}))
                S = Sn
            continue
        if abs(t - M.t_on) < 1e-15 or abs(t - M.t_off) < 1e-15:
            t = M.t_on if abs(t - M.t_on) < 1e-15 else M.t_off
            closed = tuple(sorted(set(S) | set(resting(y))))
            lam_before = M.lam_for(S, y, loaded)[0] if S else []
            Sn = M.accel_lcp(closed, y, loaded_at(t + 1e-12))
            events.append(dict(t=t, type='load_on' if abs(t - M.t_on) < 1e-15 else 'load_off', y=list(y), S=Sn,
                               lam_before=dict(zip(S, lam_before)), gaps={k: M.gap(k, y) for k in ('B', 'T')}))
            S = Sn
        if abs(t - (frame+1)*M.dt) < 1e-13:
            t = (frame+1)*M.dt
            tot = imp['B'] + imp['T']
            lam_now = dict(zip(S, M.lam_for(S, y, loaded_at(t - 1e-12))[0])) if S else {}
            frames.append(dict(frame=frame, t=t, y=list(y), impB=imp['B'], impT=imp['T'], z=(zimp/tot if tot > 0 else None),
                               S=S, ke=M.ke(y), gB=M.gB(y), gT=M.gT(y), lam=lam_now, gen=list(gen), cum=list(cum)))
            imp = {'B': 0.0, 'T': 0.0}; zimp = 0.0; gen = [0.0, 0.0, 0.0]
            frame += 1
    return frames, events

def fmt_events(M, events):
    out = []
    for e in events:
        if e['type'] == 'impact':
            yp, yq = e['ypre'], e['ypost']
            out.append('t=%.12f IMPACT closing %s (closed set %s): P=%s N s; z=%s m; pre (vn,vk,w)=(%.9e,%.3e,%.9f) post (%.9e,%.3e,%.9f); pitch=%.9e rad; dKE=%.6e J; active after: %s' % (
                e['t'], e['new'], e['closed'], {k: '%.9e' % v for k, v in e['P'].items()}, {k: '%.9e' % v for k, v in e['z'].items()},
                yp[3], yp[4], yp[5], yq[3], yq[4], yq[5], yp[2], e['dKE'], e['S']))
        else:
            y = e['y']
            out.append('t=%.12f %s: pitch=%.9e rad (%.6f deg) (vn,vk,w)=(%.9e,%.3e,%.9f) cn=%.9e ck=%.3e gaps B=%.3e T=%.3e; active after: %s%s' % (
                e['t'], e['type'].upper(), y[2], math.degrees(y[2]), y[3], y[4], y[5], y[0], y[1], e['gaps']['B'], e['gaps']['T'], e['S'],
                ('; lam before=%s' % {k: '%.6e' % v for k, v in e['lam_before'].items()}) if e.get('lam_before') else ''))
    return out

if __name__ == '__main__':
    path = sys.argv[1]
    M = Model(path)
    print('m=%.12e I_t=%.12e offdiag=%s a=%.12e b=%.12e btop=%.12e ne=%.6e z0=%.6e F=%.12e Mt=%.12e' % (
        M.m, M.I, M.I_offdiag, M.a, M.b, M.btop, M.ne, M.z0, M.F, M.Mt))
    print('y0', M.y0, 'gap0', M.gB(M.y0), M.gT(M.y0))
    for hmax in (8e-6, 2e-6, 5e-7):
        frames, events = run(M, hmax=hmax)
        print('--- hmax', hmax)
        for l in fmt_events(M, events): print(l)
        for fr in frames:
            if fr['frame'] in (11, 12, 13, 14, 35, 36, 37, 49, 499):
                y = fr['y']
                print('  frame %3d t=%.3f pitch=%.9f deg rate=%.9f imp=%.6e z=%s ke=%.9e' % (fr['frame'], fr['t'], math.degrees(y[2]), y[5],
                      fr['impB']+fr['impT'], fr['z'], fr['ke']))
