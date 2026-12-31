#!/usr/bin/env python3
"""
hand_calc.py - the calculations that can be done by hand, written out step by step.
Independent of the time stepper: closed-form kinematics, 2x2 / 3x3 / 6x6 linear solves only.
(sim3d is imported only to read the inputs and build the two inertia tensors.)
Usage: python3 hand_calc.py inputs.json
"""
import sys, math
import sim3d
from sim3d import dot, cross, add, sub, mul, mv, norm, N_AX, T_AX, K_AX, solve_small

path = sys.argv[1] if len(sys.argv) > 1 else 'inputs.json'
P_ = print

def ntk(v): return (dot(v, N_AX), dot(v, T_AX), dot(v, K_AX))
def f3(v, fmt='%+.9e'): return '(' + ', '.join(fmt % x for x in v) + ')'

def section(s): P_('\n' + '='*100 + '\n' + s + '\n' + '='*100)

for name in ('A', 'B'):
    inp, case = sim3d.load_case(path, name)
    dt = inp['step_s_nominal']
    T = sim3d.Body(case['tip'], False, 0.0); Pl = sim3d.Body(case['plate'], case['plate']['fixed'], 0.0)
    mu = case['tip']['mu_dynamic']; cd = case['tip']['angular_damping_s_inv']
    m = T.m
    It = dot(T_AX, mv(T.Ib, T_AX)); In = dot(N_AX, mv(T.Ib, N_AX)); Ik = dot(K_AX, mv(T.Ib, K_AX))
    Fv = tuple(case['applied_to_tip_about_com_world']['force_N']); Mv = tuple(case['applied_to_tip_about_com_world']['moment_Nm'])
    F = -dot(Fv, N_AX); Mt = dot(Mv, T_AX)
    rel = [sub(v, T.x) for v in T.wv]
    front = [r for r in rel if dot(r, N_AX) < 0]
    a = -sum(dot(r, N_AX) for r in front)/4; b = -min(dot(r, K_AX) for r in front)
    P0 = Pl.wv[0]; ne = dot(P0, N_AX); z0 = dot(P0, K_AX)
    cn0 = dot(T.x, N_AX); ck0 = dot(T.x, K_AX)
    v0 = -dot(T.vl, N_AX)
    zT = z0 - ck0                # height of P0 relative to the tip COM
    zB = -b                      # height of the tip's bottom-front edge relative to the tip COM (pitch 0)
    section(f'CASE {name}:  constants')
    P_(f'm = {m:.12e} kg   I_n = {In:.9e}  I_t = {It:.9e}  I_k = {Ik:.9e} kg m^2  (principal axes = n, t, k)')
    P_(f'F = {F:.12e} N along -n,  M = {Mt:+.12e} N m about +t   ->  F/m = {F/m:.9f} m/s^2,  M/I_t = {Mt/It:.6f} rad/s^2')
    P_(f'equivalent load height  h = -M/F = {-Mt/F*1e3:+.9f} mm   (constant in world axes)')
    P_(f'tip: COM to front face a = {a*1e3:.9f} mm, COM to bottom face b = {b*1e3:.9f} mm')
    P_(f'plate edge P0-P5 at n = {ne:.6e} m; its top end P0 at z = {z0:.6e} m, i.e. {zT:+.6e} m relative to the tip COM')
    P_(f'possible contact segment on the tip face: from z = {zB*1e3:+.7f} mm (tip bottom edge) to z = {zT*1e3:+.7f} mm (P0), about the tip COM')
    P_(f'load height {-Mt/F*1e3:+.4f} mm lies inside the segment -> a resting line contact CAN carry it without rotation,')
    P_(f'   with end reactions R_B = F h/b = {F*(-Mt/F)/zB:.6e} N at the bottom edge and R_T = {F - F*(-Mt/F)/zB:.6e} N at P0')
    g0 = cn0 - a - ne
    P_(f'initial gap g0 = cn0 - a - ne = {cn0:.12e} - {a:.12e} - {ne:.6e} = {g0:.12e} m;  approach speed v0 = {v0:.12e} m/s')
    t_on = inp['load_frames_inclusive'][0]*dt; t_off = (inp['load_frames_inclusive'][1]+1)*dt
    g_on = g0 - v0*t_on
    P_(f'gap when the load starts (t = {t_on}) : g_on = g0 - v0 t = {g_on:.12e} m  (no-load touch time would be {g0/v0:.9f} s)')

    # ------------------------------------------------------------------ continuous first touch
    section(f'CASE {name}:  continuous reference - approach under load and first touch')
    P_('for tau = t - 0.048 before any touch (free flight, constant acceleration):')
    P_('   COM:   cn = cn_on - v0 tau - (F/2m) tau^2        pitch: th = (M/2I_t) tau^2,  rate w = (M/I_t) tau')
    P_('   bottom-front edge gap  gB = cn - a cos th - b sin th - ne ;   P0-to-face gap  gT = (cn-ne) cos th - (ck-z0) sin th - a')
    def gB(tau):
        th = 0.5*Mt/It*tau*tau
        return (cn0 - v0*t_on) - v0*tau - 0.5*F/m*tau*tau - a*math.cos(th) - b*math.sin(th) - ne
    lo, hi = 0.0, 0.004
    for _ in range(200):
        mid = 0.5*(lo+hi)
        if gB(mid) > 0: lo = mid
        else: hi = mid
    tau1 = lo
    A2 = 0.5*(F/m + b*Mt/It)
    tau_q = (-v0 + math.sqrt(v0*v0 + 4*A2*g_on))/(2*A2)
    th1 = 0.5*Mt/It*tau1**2; w1 = Mt/It*tau1; vn1 = -(v0 + F/m*tau1)
    cn1 = (cn0 - v0*t_on) - v0*tau1 - 0.5*F/m*tau1**2
    gT1 = (cn1-ne)*math.cos(th1) - (ck0-z0)*math.sin(th1) - a
    P_(f'small-angle quadratic  g_on = v0 tau + (F/2m + b M/2I_t) tau^2  ->  tau = {tau_q:.12e} s')
    P_(f'exact root of gB(tau) = 0                                      ->  tau1 = {tau1:.12e} s,  t1 = {t_on+tau1:.12f} s')
    P_(f'at first touch: pitch th1 = {th1:.9e} rad = {math.degrees(th1):.7f} deg, pitch rate w1 = {w1:.9f} rad/s, COM vn = {vn1:.9e} m/s')
    P_(f'gap still open at P0 (top of the would-be line): gT = {gT1:.6e} m  > 0')
    P_('=> the first impact is a POINT contact: tip bottom-front edge (T2-T3) crossing the plate edge (P0-P5), edge-edge,')
    P_(f'   normal = t x k = n, at height zB = a sin th - b cos th = {a*math.sin(th1)-b*math.cos(th1):+.9e} m about the tip COM. Not a line.')
    rk = a*math.sin(th1) - b*math.cos(th1); rn = -(a*math.cos(th1) + b*math.sin(th1))
    un = vn1 + rk*w1; uk = -rn*w1
    P_(f'contact-point velocity before impact (tip minus plate): normal un = vn + rk w = {un:.9e} m/s, tangential (k) uk = -rn w = {uk:+.9e} m/s')

    if name == 'A':
        section('CASE A: continuous reference - impacts by hand (frictionless, e = 0, fixed plate)')
        Wnn = 1/m + rk*rk/It
        P1 = -un/Wnn
        P_(f'impact 1 (bottom edge): effective inverse mass 1/m + rk^2/I_t = {1/m:.6f} + {rk*rk/It:.6f} = {Wnn:.6f} 1/kg  (effective mass {1/Wnn*1e3:.6f} g)')
        P_(f'   impulse P1 = -un/W = {P1:.9e} N s along +n at z = {rk:+.9e} m ; moment about t = rk P1 = {rk*P1:+.9e} N m s')
        vn2 = vn1 + P1/m; w2 = w1 + rk*P1/It
        P_(f'   after: vn = {vn2:+.9e} m/s, w = {w2:+.9f} rad/s (dw = {rk*P1/It:+.9f}); contact-point normal velocity {vn2 + rk*w2:+.2e}')
        P_(f'   energy lost: {0.5*m*(vn1**2-vn2**2) + 0.5*It*(w1**2-w2**2):.9e} J')
        P_(f'   the tip now pivots on the bottom edge and P0 closes at about gT/|vn| = {gT1/abs(vn2)*1e3:.4f} ms later')
        P_('impact 2 (P0 on the tip face, lever about the COM = %+.2e m, i.e. practically through the COM):' % zT)
        P_(f'   effective inverse mass 1/m + zT^2/I_t = {1/m + zT*zT/It:.6f} 1/kg;  P2 ~= m |vn| = {m*abs(vn2):.6e} N s (exact value from planar_A.py: 2.3738e-04, load acted in between)')
        P_('   candidate set {B, T}: with P_T alone the bottom point leaves at %+.6e m/s  -> admissible; requiring both to stay closed' % (zB*w2))
        PB_needed = It*(0 - w2)/rk
        P_(f'   would need P_B = I_t (0 - w)/zB = {PB_needed:+.6e} N s < 0 (tension) -> not admissible. Unique e = 0 solution: only P0 takes impulse,')
        P_(f'   vn -> 0, w unchanged = {w2:+.6f} rad/s : the tip keeps rotating (pitch going negative) about P0.')
        alpha = Mt/It
        P_(f'pivot on P0 (lever of the reaction ~ 0): pitch acceleration = M/I_t = {alpha:.4f} rad/s^2; excursion |w|^2/(2 alpha) = {w2*w2/2/alpha:.6e} rad = {math.degrees(w2*w2/2/alpha):.4f} deg')
        P_(f'   back at pitch 0 after 2|w|/alpha = {2*abs(w2)/alpha*1e3:.4f} ms with w = {-w2:+.6f} rad/s (energy-conserving phase)')
        w3 = -w2
        P3 = -(0 + zB*w3)/(1/m + zB*zB/It)
        w4 = w3 + zB*P3/It; vn4 = P3/m
        P_(f'impact 3 (bottom edge again, zB = {zB:+.6e}): P3 = -zB w /(1/m + zB^2/I_t) = {P3:.6e} N s; after: w = {w4:+.6f} rad/s, vn = {vn4:+.6e} m/s')
        P_(f'   ratio w_after/w_before = 1 - zB^2/I_t /(1/m + zB^2/I_t) = {(1/m)/(1/m + zB*zB/It):.6f}')
        Jp = It + m*zB*zB
        h = -Mt/F
        P_('rocking on the bottom edge: cn = a cos th + b sin th (+ne);  potential of the constant load  V(th) = F cn - M th')
        P_('   dV/dth = F(-a sin th + b cos th - h_load) ;  restoring while b cos th - a sin th > h_load')
        lo, hi = 0.0, 0.5
        for _ in range(200):
            mid = 0.5*(lo+hi)
            if b*math.cos(mid) - a*math.sin(mid) > -h: lo = mid
            else: hi = mid
        thc = lo
        Vb = F*(a*(math.cos(thc)-1) + b*math.sin(thc)) - Mt*thc
        KE4 = 0.5*Jp*w4*w4
        P_(f'   tip-over (critical) pitch: b cos th - a sin th = {-h*1e3:.4f} mm  ->  th_c = {thc:.9f} rad = {math.degrees(thc):.5f} deg')
        P_(f'   barrier V(th_c) - V(0) = {Vb:.6e} J ;  kinetic energy after impact 3 = (I_t + m zB^2) w^2/2 = {KE4:.6e} J')
        P_(f'   KE/barrier = {KE4/Vb:.4f} > 1  => the tip passes the critical pitch and tips over the bottom edge while the load is still on.')
        P_(f'   (it would need w_after-impact-3 < {math.sqrt(2*Vb/Jp):.5f} rad/s, i.e. |w| after the double impact < {math.sqrt(2*Vb/Jp)/((1/m)/(1/m + zB*zB/It)):.5f} rad/s, to stay)')
    else:
        section('CASE B: continuous reference - first impact by hand (3D, both bodies free, Coulomb mu = %.2f)' % mu)
        # state at first touch
        Tq = sim3d.Body(case['tip'], False, 0.0)
        s_ = math.sin(th1/2)
        Tq.q = sim3d.quat_unit(sim3d.quat_mul((T_AX[0]*s_, T_AX[1]*s_, T_AX[2]*s_, math.cos(th1/2)), Tq.q))
        Tq.x = add(T.x, mul(N_AX, cn1 - cn0)); Tq.refresh()
        e1 = Tq.hull.edges[5]; e2 = Pl.hull.edges[2]
        r = sim3d.ee_eval(Tq.wv[e1[0]], Tq.wv[e1[1]], [Tq.wv[q] for q in e1[2]], Pl.wv[e2[0]], Pl.wv[e2[1]], [Pl.wv[q] for q in e2[2]], 1e-3, -1e-3, 1e-7, 1e-6)
        g, nrm, p1, p2 = r
        P_(f'edge pair: tip T{e1[0]}-T{e1[1]} x plate P{e2[0]}-P{e2[1]}; residual gap {g:.2e} m; normal {f3(nrm, "%+.9f")}; point {f3(p2)}')
        rT = sub(p2, Tq.x); rP = sub(p2, Pl.x)
        P_(f'lever from tip COM   rT (n,t,k) = {f3(ntk(rT))} m')
        P_(f'lever from plate COM rP (n,t,k) = {f3(ntk(rP))} m ;  rP x n (n,t,k) = {f3(ntk(cross(rP, N_AX)))} m')
        basis = (N_AX, T_AX, K_AX)
        def Wmat(B_, rr):
            out = [[0.0]*3 for _ in range(3)]
            for i in range(3):
                for j in range(3):
                    out[i][j] = B_.invm*dot(basis[i], basis[j]) + dot(cross(rr, basis[i]), mv(B_.Iwinv, cross(rr, basis[j])))
            return out
        WT = Wmat(Tq, rT); WP = Wmat(Pl, rP)
        W = [[WT[i][j] + WP[i][j] for j in range(3)] for i in range(3)]
        P_('contact inverse-mass matrix in (n,t,k) [1/kg]:  W = W_tip + W_plate,  W_body = 1/m + (r x e_i).I^-1.(r x e_j)')
        for lab, Mx in (('W_tip', WT), ('W_plate', WP), ('W', W)):
            for i in range(3): P_('   %-8s %s' % (lab if i == 0 else '', f3(Mx[i], '%+12.6f')))
        wT = mul(T_AX, w1); vT = mul(N_AX, vn1)
        u = ntk(add(vT, cross(wT, rT)))
        P_(f'relative velocity before (n,t,k): u = {f3(u)} m/s')
        Pst = solve_small(W, [-u[0], -u[1], -u[2]])
        ratio = math.hypot(Pst[1], Pst[2])/Pst[0]
        P_(f'sticking impulse P = -W^-1 u = {f3(Pst)} N s  (n,t,k);  |P_tan|/P_n = {ratio:.6f}  vs mu = {mu}  -> {"STICK" if ratio <= mu else "SLIP"}')
        # stick ratio during a sticking phase (Routh): dPt/dPn = -Wtt^-1 Wtn
        det = W[1][1]*W[2][2] - W[1][2]*W[2][1]
        s1 = -(W[2][2]*W[1][0] - W[1][2]*W[2][0])/det; s2 = -(-W[2][1]*W[1][0] + W[1][1]*W[2][0])/det
        P_(f'incremental (Routh/Stronge) check: initial slip {math.hypot(u[1],u[2]):.4e} m/s is removed after P_n ~ {abs(u[2])/abs(W[2][0] - mu*W[2][2]):.3e} N s;')
        P_(f'   holding stick then needs |dP_tan/dP_n| = |W_tt^-1 W_tn| = {math.hypot(s1, s2):.6f} < mu  -> stick is kept to the end of compression.')
        P_('   An impact that ends in stick has a unique impulse (u_after = 0), so Newton, Poisson and Stronge e = 0 laws all give the same result here.')
        P_(f'   (it would slip for mu < {math.hypot(s1, s2):.4f})')
        Pw = add(add(mul(N_AX, Pst[0]), mul(T_AX, Pst[1])), mul(K_AX, Pst[2]))
        vT2 = add(vT, mul(Pw, 1/m)); wT2 = add(wT, mv(Tq.Iwinv, cross(rT, Pw)))
        vP2 = mul(Pw, -Pl.invm); wP2 = mv(Pl.Iwinv, cross(rP, mul(Pw, -1)))
        P_(f'after impact 1:  tip  v (n,t,k) = {f3(ntk(vT2))} m/s,  w (n,t,k) = {f3(ntk(wT2), "%+.6f")} rad/s')
        P_(f'                 plate v (n,t,k) = {f3(ntk(vP2))} m/s,  w (n,t,k) = {f3(ntk(wP2), "%+.6f")} rad/s')
        ke0 = 0.5*m*vn1**2 + 0.5*It*w1**2
        ke1 = 0.5*m*dot(vT2, vT2) + 0.5*dot(wT2, mv(Tq.Iw, wT2)) + 0.5*Pl.m*dot(vP2, vP2) + 0.5*dot(wP2, mv(Pl.Iw, wP2))
        P_(f'kinetic energy {ke0:.6e} -> {ke1:.6e} J (lost {ke0-ke1:.6e} J)')
        P_(f'the tip now pivots about the stuck corner; P0 closes ~ gT/|vn| = {gT1/abs(dot(vT2, N_AX))*1e3:.4f} ms later (second impact, see events table)')
        P_('simple rocking estimates with a stuck pivot (plate motion neglected):')
        JB = It + m*(a*a + b*b); JT_ = It + m*a*a
        P_(f'   on the bottom edge: inertia about pivot I_t + m(a^2+b^2) = {JB:.6e}; restoring torque F(b - |h|) = {F*(b - Mt/F):.6e} -> {F*(b - Mt/F)/JB:.3f} rad/s^2')
        P_(f'   on P0:              inertia about pivot I_t + m a^2 = {JT_:.6e}; closing torque M = {Mt:.6e} -> {Mt/JT_:.3f} rad/s^2')
        P_(f'   pitch-rate ratio across a stuck bottom impact (P0 pivot -> bottom pivot): (I_t + m a^2)/(I_t + m(a^2+b^2)) = {JT_/JB:.6f}; across a P0 impact: 1')

    # ------------------------------------------------------------------ 4 ms discrete frames
    section(f'CASE {name}:  4 ms discrete scheme - frames 12, 13, 14..36, 37 by hand')
    g11 = g0 - 12*dt*v0
    P_(f'frames 0..11: gap after frame i is g0 - (i+1) dt v0; the speculative limit g/dt always exceeds v0 so nothing happens. g after frame 11 = {g11:.9e} m')
    if name == 'A':
        vn = -v0 - F/m*dt; w = Mt/It*dt
        P_(f'frame 12 (first loaded step): load impulse first: vn = -v0 - (F/m)dt = {vn:.9e} m/s, w = (M/I_t)dt = {w:.9f} rad/s')
        P_(f'   two candidate points, both with gap g = {g11:.6e}: P0 at z_T = {zT:+.3e} m and bottom edge at z_B = {zB:+.9e} m (normal n)')
        P_(f'   conditions: vn + z_i w + g/dt >= 0, impulses P_i >= 0, complementary. g/dt = {g11/dt:.9e} m/s')
        # 2x2 solve
        A_ = [[1/m + zT*zT/It, 1/m + zT*zB/It], [1/m + zT*zB/It, 1/m + zB*zB/It]]
        rhs = [-(vn + zT*w + g11/dt), -(vn + zB*w + g11/dt)]
        PT, PB = solve_small(A_, rhs)
        P_(f'   both closing -> 2x2 system [[{A_[0][0]:.5f}, {A_[0][1]:.5f}], [{A_[1][0]:.5f}, {A_[1][1]:.5f}]] (P_T, P_B) = ({rhs[0]:.9e}, {rhs[1]:.9e})')
        P_(f'   P_T = {PT:.9e} N s, P_B = {PB:.9e} N s (both > 0, consistent); total {PT+PB:.9e}; reaction height = (z_T P_T + z_B P_B)/sum = {(zT*PT+zB*PB)/(PT+PB):+.9e} m')
        vn2 = vn + (PT+PB)/m; w2 = w + (zT*PT + zB*PB)/It
        P_(f'   after: vn = {vn2:.9e} m/s (= -g/dt), w = {w2:+.3e} rad/s; gap at end of frame = g + vn dt = {g11 + vn2*dt:.2e} m; KE = {0.5*m*vn2*vn2:.9e} J')
        vn = vn2 - F/m*dt; w = Mt/It*dt
        rhs = [-(vn + zT*w), -(vn + zB*w)]
        PT, PB = solve_small(A_, rhs)
        P_(f'frame 13 (first full step in contact, g = 0): vn = {vn:.9e}, w = {w:.9f} -> P_T = {PT:.9e}, P_B = {PB:.9e}, total {PT+PB:.9e} N s, height {(zT*PT+zB*PB)/(PT+PB):+.9e} m; after: vn = 0, w = 0')
        vn = -F/m*dt
        rhs = [-(vn + zT*w), -(vn + zB*w)]
        PT, PB = solve_small(A_, rhs)
        P_(f'frames 14..36 (steady, incl. the final loaded step 36): P_T = {PT:.9e}, P_B = {PB:.9e}, total {PT+PB:.9e} = F dt, height {(zT*PT+zB*PB)/(PT+PB):+.9e} m = load height')
        P_('frame 37 (first free step): no load, vn = w = 0, both gaps 0 with zero closing speed -> impulse 0, reaction height undefined, tip stays at rest on the edge.')
        P_('=> in the 4 ms scheme the load and the contact meet inside one step, the pre-touch rotation is never seen, and the tip never rotates.')
    else:
        # 6x6 sticking solve at two contact points, plate free, friction
        def frame_solve(Tb, Pb, vT, wT, vP, wP, pts, gaps, label):
            rows = []
            for p, g in zip(pts, gaps):
                rT = sub(p, Tb.x); rP = sub(p, Pb.x)
                for k, e in enumerate(basis):
                    aT = cross(rT, e); aP = cross(rP, e)
                    uf = dot(e, sub(add(vT, cross(wT, rT)), add(vP, cross(wP, rP))))
                    rows.append((e, aT, mv(Tb.Iwinv, aT), aP, mv(Pb.Iwinv, aP), uf + (g/dt if k == 0 else 0.0), rT, rP))
            n = len(rows)
            W = [[(Tb.invm+Pb.invm)*dot(rows[i][0], rows[j][0]) + dot(rows[i][1], rows[j][2]) + dot(rows[i][3], rows[j][4]) for j in range(n)] for i in range(n)]
            c = [r_[5] for r_ in rows]
            # two sticking points: remove the internal squeeze along the joining line
            d = sub(pts[1], pts[0]); d = mul(d, 1/norm(d))
            z = [dot(d, e) for e in basis] + [-dot(d, e) for e in basis]
            Aug = [W[i] + [z[i]] for i in range(n)] + [z + [0.0]]
            x = solve_small(Aug, [-ci for ci in c] + [0.0])
            lam = x[:n]
            P_(f'   {label}: velocities to be removed c (n,t,k | n,t,k) = ' + f3(c, '%+.6e'))
            P_('   Delassus matrix W (1/kg), rows/cols = P0:(n,t,k), bottom edge:(n,t,k):')
            for i in range(n): P_('      ' + f3(W[i], '%+11.5f'))
            P_(f'   stick solution (zero squeeze along the line): P0 (n,t,k) = {f3(lam[:3])} N s ; bottom (n,t,k) = {f3(lam[3:])} N s')
            for i, lab in ((0, 'P0'), (3, 'bottom')):
                P_(f'      {lab}: |P_tan|/P_n = {math.hypot(lam[i+1], lam[i+2])/lam[i]:.5f} (< mu = {mu}: sticks)' if lam[i] > 0 else f'      {lab}: P_n <= 0 !')
            Pn = lam[0] + lam[3]
            zr = (lam[0]*dot(sub(pts[0], Tb.x), K_AX) + lam[3]*dot(sub(pts[1], Tb.x), K_AX))/Pn
            P_(f'   total normal impulse {Pn:.9e} N s, normal-impulse height {zr:+.9e} m about the tip COM')
            dp = (0.0,)*3; dLT = (0.0,)*3; dLP = (0.0,)*3
            for i in range(n):
                dp = add(dp, mul(rows[i][0], lam[i])); dLT = add(dLT, mul(rows[i][1], lam[i])); dLP = add(dLP, mul(rows[i][3], lam[i]))
            zeq = dot(dLT, T_AX)/dot(dp, N_AX)
            P_(f'   contact impulse on the tip (n,t,k) = {f3(ntk(dp))} N s; its moment about the tip COM (n,t,k) = {f3(ntk(dLT))} N m s')
            P_(f'   equivalent height of the whole reaction (moment about t / normal impulse) = {zeq:+.9e} m  (friction on the face carries part of the moment)')
            return add(vT, mul(dp, Tb.invm)), add(wT, mv(Tb.Iwinv, dLT)), sub(vP, mul(dp, Pb.invm)), sub(wP, mv(Pb.Iwinv, dLP))
        Tb = sim3d.Body(case['tip'], False, 0.0)
        Tb.x = add(T.x, mul(T.vl, 12*dt)); Tb.refresh()
        vT = add(T.vl, mul(Fv, dt/m)); wT = mv(Tb.Iwinv, mul(Mv, dt))
        wT = mul(wT, math.exp(-cd*dt))
        P_(f'frame 12 (first loaded step): after load impulse and damping factor exp(-c dt) = {math.exp(-cd*dt):.9f}: vT (n,t,k) = {f3(ntk(vT))}, wT (n,t,k) = {f3(ntk(wT), "%+.6f")}')
        # contact points: P0 projected on the tip face (midpoint) and the edge crossing (midpoint)
        pT_ = add(P0, mul(N_AX, 0.5*g11))
        pB_ = (P0[0] + N_AX[0]*0.5*g11, P0[1] + N_AX[1]*0.5*g11, Tb.x[2] - b)
        vT, wT, vP, wP = frame_solve(Tb, Pl, vT, wT, (0.0,)*3, (0.0,)*3, (pT_, pB_), (g11, g11), 'both points, gap %.6e, speculative closing speed g/dt' % g11)
        P_(f'   after frame 12: tip v (n,t,k) = {f3(ntk(vT))}, w (n,t,k) = {f3(ntk(wT), "%+.3e")}; plate v = {f3(ntk(vP))}, w = {f3(ntk(wP), "%+.6f")} rad/s')
        P_('   (frame 13 onward repeats the same 6x6 solve with g = 0 on the moved bodies; values are in the frame tables from sim3d.py)')
        P_('=> as in A, the 4 ms scheme meets load and contact in one step and seats the face on the edge without rocking.')
