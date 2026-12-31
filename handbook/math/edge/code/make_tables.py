#!/usr/bin/env python3
"""make_tables.py - turn the run outputs (out/*.json, planar_A) into the delivered tables.
Usage: python3 make_tables.py inputs.json out_dir deliver_dir"""
import sys, json, math, csv, os
import sim3d, planar_A
from sim3d import dot, cross, add, sub, mul, mv, norm, N_AX, T_AX, K_AX

inputs, OUT, DEL = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(DEL, exist_ok=True)
CHECK = [-1, 0, 11, 12, 13, 14, 35, 36, 37, 39, 49, 74, 124, 249, 374, 499]
def load(tag): return json.load(open(f'{OUT}/{tag}.json'))
def ntk(v): return (dot(v, N_AX), dot(v, T_AX), dot(v, K_AX))
def g(x, fmt='%.9e'): return 'undefined' if x is None else (fmt % x)

# ------------------------------------------------------------------------------- A reference (event resolved)
inp, caseA = sim3d.load_case(inputs, 'A')
MA = planar_A.Model(inputs)
framesA, eventsA = planar_A.run(MA, hmax=1e-6)
framesA2, eventsA2 = planar_A.run(MA, hmax=4e-6)
framesA3, eventsA3 = planar_A.run(MA, hmax=1e-6, tol=1e-12)
TA = sim3d.Body(caseA['tip'], False, 0.0); PA = sim3d.Body(caseA['plate'], True, 0.0)
ct0 = dot(TA.x, T_AX)

def planar_rec(fr):
    y = fr['y']
    TA.x = add(add(mul(N_AX, y[0]), mul(T_AX, ct0)), mul(K_AX, y[1]))
    s = math.sin(y[2]/2)
    TA.q = (T_AX[0]*s, T_AX[1]*s, T_AX[2]*s, math.cos(y[2]/2))
    TA.refresh()
    TA.p = mul(add(mul(N_AX, y[3]), mul(K_AX, y[4])), TA.m); TA.L = mv(TA.Iw, mul(T_AX, y[5])); TA.vel()
    pitch, yaw, rate, rel = sim3d.angles(TA, PA)
    gap = sim3d.hull_distance(TA, PA)
    impn = fr.get('impB', 0.0) + fr.get('impT', 0.0)
    gen = fr.get('gen', [0.0, 0.0, 0.0])
    return dict(frame=fr['frame'], t=fr['t'], pitch=pitch, yaw=yaw, rate=rate, rel=rel, imp_n=impn, z=fr['z'],
                imp_vec=add(mul(N_AX, gen[0]), mul(K_AX, gen[1])), ang_imp=mul(T_AX, gen[2]), gap=gap, ke=fr['ke'],
                xT=TA.x, qT=TA.q, vT=TA.vl, wT=TA.w, xP=PA.x, qP=PA.q, vP=(0.0,)*3, wP=(0.0,)*3,
                pitch_unwrapped=math.degrees(y[2]), min_g=0.0, imp_t=0.0)
recsA = [planar_rec(fr) for fr in framesA]
recsA_b = [planar_rec(fr) for fr in framesA2]
recsA_c = [planar_rec(fr) for fr in framesA3]

def frame_events_A(i):
    t0, t1 = i*MA.dt, (i+1)*MA.dt
    out = []
    for e in eventsA:
        if t0 - 1e-12 <= e['t'] < t1 - 1e-12 or (i == 36 and abs(e['t'] - t1) < 1e-12):
            if e['type'] == 'impact':
                out.append('impact %s t=%.9f s P=%s N s' % ('+'.join(e['new']), e['t'], '/'.join('%.6e' % v for v in e['P'].values())))
            elif e['type'] in ('load_on', 'load_off'):
                if abs(e['t'] - t0) < 1e-12 and e['type'] == 'load_on': out.append('load on t=%.3f' % e['t'])
                if abs(e['t'] - t1) < 1e-12 and e['type'] == 'load_off': out.append('load off and separation t=%.3f' % e['t'])
            elif e['type'] == 'release': out.append('contact %s released t=%.9f' % ('+'.join(e['rel']), e['t']))
    return '; '.join(out)

# ------------------------------------------------------------------------------- B reference (stepper, landing, extrapolated)
Bf = load('Bref_65536'); Bm = load('Bref_16384'); Bc = load('Bref_4096')
Af = load('Aref3d_65536'); Am = load('Aref3d_16384')
Ad = load('Adisc'); Bd = load('Bdisc')

def unwrap_diff(a, b):
    d = a - b
    while d > 180: d -= 360
    while d < -180: d += 360
    return d

def extrap(rf, rm, key):
    """Richardson for a first-order method with step ratio 4: X = Xf + (Xf - Xm)/3 ; error estimate |Xf - Xm|/3"""
    if key in ('pitch', 'yaw'):
        d = unwrap_diff(rf[key], rm[key]); return rf[key] + d/3, abs(d)/3
    return rf[key] + (rf[key] - rm[key])/3, abs(rf[key] - rm[key])/3

def events_from_log(run):
    """impact / release list from the contact-set changes of a landing run. A change and the (up to two)
    steps logged after it are merged: impulses summed, state before the first and after the last step."""
    names = {'EE5-2': 'tip bottom-front edge T2-T3 x plate edge P0-P5', 'VP0-2': 'plate vertex P0 on tip front face'}
    groups = []
    for e in run['log']:
        if not e['follow'] or not groups: groups.append([e])
        else: groups[-1].append(e)
    out = []
    for grp in groups:
        e0 = grp[0]
        if not e0['active']: grp = grp[:1]           # separation: nothing to merge
        else:
            # keep the steps that carry the impact: stop when the impulse has dropped to the level of the smooth force
            pk = max((max((norm(tuple(v[0])) for v in e['imp'].values()), default=0.0) for e in grp), default=0.0)
            keep = []
            for e in grp:
                mag = max((norm(tuple(v[0])) for v in e['imp'].values()), default=0.0)
                keep.append(e)
                if mag >= 0.5*pk and len(keep) >= 1 and e is not grp[0]: break
                if mag >= 0.5*pk and e is grp[0] and pk > 0: break
            grp = keep
        el = grp[-1]
        R_P = sim3d.quat_R(tuple(e0['qP'])); b = mv(R_P, T_AX)
        pre = e0['pre']
        big = max(grp, key=lambda e: max((norm(tuple(v[0])) for v in e['imp'].values()), default=0.0))
        d = dict(t_start=big['t'], h=big['h'], active=el['active'], rate_pre=dot(sub(tuple(pre[1]), tuple(pre[3])), b), rate_post=el['rate'],
                 pitch=el['pitch'], yaw=el['yaw'], ke_pre=e0['ke_pre'], ke_post=el['ke'], contacts=[], nsteps=len(grp))
        tot = {}
        for e in grp:
            for k, (fv, p, n) in e['imp'].items():
                t_ = tot.setdefault(k, dict(fv=(0.0,)*3, p=tuple(p), n=tuple(n), xT=tuple(e['xT']), mode=e['mode'].get(k), big=0.0))
                t_['fv'] = add(t_['fv'], tuple(fv))
                if norm(tuple(fv)) > t_['big']:
                    t_.update(p=tuple(p), n=tuple(n), xT=tuple(e['xT']), mode=e['mode'].get(k), big=norm(tuple(fv)))
        for k, t_ in tot.items():
            rT = sub(t_['p'], t_['xT'])
            d['contacts'].append(dict(key=k, name=names.get(k, k), imp=ntk(t_['fv']), z=dot(rT, K_AX), rT=ntk(rT), n=ntk(t_['n']),
                                      mode={0: 'open', 1: 'stick', 2: 'slide'}.get(t_['mode'], ''), mom=ntk(cross(rT, t_['fv']))))
        d['wT_pre'] = ntk(tuple(pre[1])); d['wT_post'] = ntk(tuple(el['wT'])); d['wP_pre'] = ntk(tuple(pre[3])); d['wP_post'] = ntk(tuple(el['wP']))
        d['vT_pre'] = ntk(tuple(pre[0])); d['vT_post'] = ntk(tuple(el['vT'])); d['vP_pre'] = ntk(tuple(pre[2])); d['vP_post'] = ntk(tuple(el['vP']))
        out.append(d)
    return out
evB = events_from_log(Bf); evBm = events_from_log(Bm)

def frame_events_B(i, evs, fdt=0.004):
    t0, t1 = i*fdt, (i+1)*fdt
    out = []
    if i == 12: out.append('load on t=0.048')
    for e in evs:
        if t0 - 1e-12 <= e['t_start'] < t1 - 1e-12:
            if e['contacts']:
                out.append('contact change t=%.7f s -> %s' % (e['t_start'], '+'.join('%s P_n=%.4e (%s)' % (c['key'], c['imp'][0], c['mode']) for c in e['contacts'])))
            else: out.append('all contacts open from t=%.7f s' % e['t_start'])
    if i == 36: out.append('load off t=0.148')
    return '; '.join(out)

# ------------------------------------------------------------------------------- checkpoint files
HEAD = ['case', 'frame', 'end_s', 'event', 'pitch_deg', 'relative_angle_3d_deg', 'yaw_deg', 'pitch_rate_rad_s', 'normal_impulse_Ns',
        'reaction_z_m', 'gap_m', 'energy_J', 'notes']
EXTRA = ['pitch_numerical_error_deg', 'yaw_numerical_error_deg', 'pitch_rate_numerical_error_rad_s', 'relative_angle_numerical_error_deg',
         'equivalent_reaction_height_m', 'pitch_unwrapped_deg', 'lateral_tilt_asin_u_dot_b_deg']

def lateral(r):
    u = mv(sim3d.quat_R(tuple(r['qT'])), N_AX); b = mv(sim3d.quat_R(tuple(r['qP'])), T_AX)
    return math.degrees(math.asin(max(-1.0, min(1.0, dot(u, b)))))

def zeq(r):
    pn = dot(tuple(r['imp_vec']), N_AX)
    return dot(tuple(r['ang_imp']), T_AX)/pn if r['imp_n'] > 0 and abs(pn) > 0 else None

def unwrap_series(recs, key='pitch'):
    out = []; prev = None; acc = 0.0
    for r in recs:
        v = r[key]
        if prev is not None:
            d = v - prev
            if d > 180: acc -= 360
            elif d < -180: acc += 360
        out.append(v + acc); prev = v
    return out

rows_ref = []; rows_dis = []
upA = [r['pitch_unwrapped'] for r in recsA]
for idx, r in enumerate(recsA):
    if r['frame'] not in CHECK: continue
    rb = recsA_b[idx]; rc = recsA_c[idx]
    perr = max(abs(r['pitch_unwrapped'] - rb['pitch_unwrapped']), abs(r['pitch_unwrapped'] - rc['pitch_unwrapped']))
    rerr = max(abs(r['rate'] - rb['rate']), abs(r['rate'] - rc['rate']))
    f3 = Af['recs'][idx]
    note = 'event-resolved planar solution; lateral tilt asin(u.b) from the 3D run is %+.5f deg (input rounding only)' % lateral(f3)
    if abs(r['pitch']) > 90: note += '; |pitch| > 90 deg so the yaw formula atan2(u.b, u.a) returns +-180 deg although the lateral tilt is zero'
    if abs(r['pitch_unwrapped'] - r['pitch']) > 1: note += '; pitch has wrapped, unwrapped %.4f deg' % r['pitch_unwrapped']
    if r['imp_n'] == 0: note += '; no impulse in this frame, reaction height undefined'
    rows_ref.append(['A', r['frame'], '%.3f' % r['t'], frame_events_A(r['frame']), '%.6f' % r['pitch'], '%.6f' % r['rel'], '%.6f' % r['yaw'],
                     '%.9f' % r['rate'], '%.9e' % r['imp_n'], g(r['z']), '%.6e' % r['gap'], '%.9e' % r['ke'], note,
                     '%.1e' % perr, '%.1e' % abs(lateral(f3)), '%.1e' % rerr, '%.1e' % perr, g(zeq(r)), '%.6f' % r['pitch_unwrapped'], '%.6f' % lateral(r)])
upBf = unwrap_series(Bf['recs'])
for idx, r in enumerate(Bf['recs']):
    if r['frame'] not in CHECK: continue
    rm = Bm['recs'][idx]
    vals = {k: extrap(r, rm, k) for k in ('pitch', 'yaw', 'rate', 'rel', 'ke', 'gap', 'imp_n')}
    note = 'Richardson-extrapolated from h = 61 ns and 244 ns (first order); numerical error columns are |difference|/3'
    if r['imp_n'] == 0: note += '; no impulse in this frame, reaction height undefined'
    rows_ref.append(['B', r['frame'], '%.3f' % r['t'], frame_events_B(r['frame'], evB), '%.6f' % vals['pitch'][0], '%.6f' % vals['rel'][0], '%.6f' % vals['yaw'][0],
                     '%.9f' % vals['rate'][0], '%.9e' % vals['imp_n'][0], g(r['z']), '%.6e' % max(vals['gap'][0], 0.0) if r['frame'] >= 0 else '%.6e' % r['gap'], '%.9e' % vals['ke'][0], note,
                     '%.1e' % vals['pitch'][1], '%.1e' % vals['yaw'][1], '%.1e' % vals['rate'][1], '%.1e' % vals['rel'][1], g(zeq(r)), '%.6f' % upBf[idx], '%.6f' % lateral(r)])
for name, run in (('A', Ad), ('B', Bd)):
    up = unwrap_series(run['recs'])
    for idx, r in enumerate(run['recs']):
        if r['frame'] not in CHECK: continue
        ev = []
        if r['frame'] == 12: ev.append('load on at start of frame; both contact points become active (speculative)')
        if r['frame'] == 36: ev.append('last loaded frame')
        if r['frame'] == 37: ev.append('first free frame: no impulse')
        note = '4 ms semi-implicit step, converged contact solve, margin = contact offsets'
        if r['imp_n'] == 0: note += '; no impulse in this frame, reaction height undefined'
        rows_dis.append([name, r['frame'], '%.3f' % r['t'], '; '.join(ev), '%.6f' % r['pitch'], '%.6f' % r['rel'], '%.6f' % r['yaw'],
                         '%.9f' % r['rate'], '%.9e' % r['imp_n'], g(r['z']), '%.6e' % r['gap'], '%.9e' % r['ke'], note,
                         '', '', '', '', g(zeq(r)), '%.6f' % up[idx], '%.6f' % lateral(r)])
for fn, rows in (('checkpoints_reference.csv', rows_ref), ('checkpoints_discrete_4ms.csv', rows_dis)):
    with open(f'{DEL}/{fn}', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(HEAD + EXTRA); w.writerows(rows)

# ------------------------------------------------------------------------------- full frame tables
FH = ['frame', 'end_s', 'pitch_deg', 'yaw_deg', 'relative_angle_3d_deg', 'pitch_rate_rad_s', 'normal_impulse_Ns', 'reaction_z_m',
      'equivalent_reaction_height_m', 'contact_impulse_on_tip_n_Ns', 'contact_impulse_on_tip_t_Ns', 'contact_impulse_on_tip_k_Ns',
      'contact_moment_impulse_about_tipCOM_n_Nms', 'contact_moment_impulse_about_tipCOM_t_Nms', 'contact_moment_impulse_about_tipCOM_k_Nms',
      'mean_normal_force_N', 'gap_m', 'kinetic_energy_J',
      'tip_x', 'tip_y', 'tip_z', 'tip_qx', 'tip_qy', 'tip_qz', 'tip_qw', 'tip_vx', 'tip_vy', 'tip_vz', 'tip_wx', 'tip_wy', 'tip_wz',
      'plate_x', 'plate_y', 'plate_z', 'plate_qx', 'plate_qy', 'plate_qz', 'plate_qw', 'plate_vx', 'plate_vy', 'plate_vz', 'plate_wx', 'plate_wy', 'plate_wz']
def frame_row(r, fdt=0.004):
    iv = ntk(tuple(r['imp_vec'])); am = ntk(tuple(r['ang_imp']))
    row = [r['frame'], '%.3f' % r['t'], '%.9f' % r['pitch'], '%.9f' % r['yaw'], '%.9f' % r['rel'], '%.9f' % r['rate'], '%.9e' % r['imp_n'], g(r['z']), g(zeq(r))]
    row += ['%.9e' % x for x in iv] + ['%.9e' % x for x in am] + ['%.9e' % (r['imp_n']/fdt), '%.9e' % r['gap'], '%.12e' % r['ke']]
    for key in ('xT', 'qT', 'vT', 'wT', 'xP', 'qP', 'vP', 'wP'):
        row += ['%.12e' % x for x in r[key]]
    return row
for fn, recs in (('frames_A_reference.csv', recsA), ('frames_A_discrete_4ms.csv', Ad['recs']), ('frames_B_reference_h61ns.csv', Bf['recs']),
                 ('frames_B_discrete_4ms.csv', Bd['recs'])):
    with open(f'{DEL}/{fn}', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(FH)
        for r in recs: w.writerow(frame_row(r))
# extrapolated B scalars for every frame
with open(f'{DEL}/frames_B_reference_extrapolated.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['frame', 'end_s', 'pitch_deg', 'pitch_err_deg', 'yaw_deg', 'yaw_err_deg', 'relative_angle_3d_deg', 'rel_err_deg', 'pitch_rate_rad_s', 'rate_err_rad_s',
                'gap_m', 'kinetic_energy_J', 'pitch_h61ns', 'pitch_h244ns', 'pitch_h977ns'])
    for idx, r in enumerate(Bf['recs']):
        rm = Bm['recs'][idx]; rc = Bc['recs'][idx]
        v = {k: extrap(r, rm, k) for k in ('pitch', 'yaw', 'rate', 'rel', 'ke', 'gap')}
        w.writerow([r['frame'], '%.3f' % r['t'], '%.6f' % v['pitch'][0], '%.1e' % v['pitch'][1], '%.6f' % v['yaw'][0], '%.1e' % v['yaw'][1], '%.6f' % v['rel'][0], '%.1e' % v['rel'][1],
                    '%.9f' % v['rate'][0], '%.1e' % v['rate'][1], '%.6e' % max(v['gap'][0], 0.0), '%.9e' % v['ke'][0], '%.6f' % r['pitch'], '%.6f' % rm['pitch'], '%.6f' % rc['pitch']])

# ------------------------------------------------------------------------------- text report pieces
L = []
def P_(s=''): L.append(s)

P_('EVENTS - CASE A, event-resolved reference (planar_A.py, step 1e-6 s in contact, gap tolerance 1e-13 m)')
for l in planar_A.fmt_events(MA, eventsA): P_('  ' + l)
P_('  event-time sensitivity to the solver settings (step 4e-6 instead of 1e-6; gap tolerance 1e-12 instead of 1e-13):')
for e1, e2, e3 in zip(eventsA, eventsA2, eventsA3):
    P_('    %-9s t=%.12f   dt(step)=%+.1e s   dt(tol)=%+.1e s' % (e1['type'], e1['t'], e2['t']-e1['t'], e3['t']-e1['t']))
P_()
P_('EVENTS - CASE B, reference (sim3d.py with landing, h = 61 ns in frames 11-55; time = start of the step that carries the impulse; impulses summed over the landing and impact steps)')
for e, em in zip(evB, evBm):
    P_('  t = %.9f s (h=244 ns run: %.9f)  relative pitch %+.6f deg, yaw %+.6f deg; relative pitch rate %+.6f -> %+.6f rad/s; KE %.6e -> %.6e J' % (
        e['t_start'], em['t_start'], e['pitch'], e['yaw'], e['rate_pre'], e['rate_post'], e['ke_pre'], e['ke_post']))
    if not e['contacts']: P_('      all contacts open (reaction has vanished)')
    for c in e['contacts']:
        P_('      %s [%s]: impulse on tip (n,t,k) = (%+.6e, %+.6e, %+.6e) N s, |tangential|/normal = %.4f, at (n,t,k) = (%+.6e, %+.6e, %+.6e) m from tip COM (height z = %+.6e m)' % (
            c['name'], c['mode'], c['imp'][0], c['imp'][1], c['imp'][2], math.hypot(c['imp'][1], c['imp'][2])/c['imp'][0] if c['imp'][0] > 0 else float('nan'),
            c['rT'][0], c['rT'][1], c['rT'][2], c['z']))
        P_('          moment of this impulse about the tip COM (n,t,k) = (%+.6e, %+.6e, %+.6e) N m s' % c['mom'])
    P_('      tip   w (n,t,k): (%+.6f, %+.6f, %+.6f) -> (%+.6f, %+.6f, %+.6f) rad/s ;  v: (%+.6e, %+.6e, %+.6e) -> (%+.6e, %+.6e, %+.6e) m/s' % (e['wT_pre'] + e['wT_post'] + e['vT_pre'] + e['vT_post']))
    P_('      plate w (n,t,k): (%+.6f, %+.6f, %+.6f) -> (%+.6f, %+.6f, %+.6f) rad/s ;  v: (%+.6e, %+.6e, %+.6e) -> (%+.6e, %+.6e, %+.6e) m/s' % (e['wP_pre'] + e['wP_post'] + e['vP_pre'] + e['vP_post']))
P_('  (each impulse includes the smooth contact force of the one or two steps it spans, at most F h = %.1e N s per step)' % (0.053*0.004/65536))
open(f'{DEL}/events_reference.txt', 'w').write('\n'.join(L) + '\n')

# ------------------------------------------------------------------------------- convergence
L = []
P_('CONVERGENCE WITH TIME STEP  (h = 4 ms / nsub; values at t = 0.148 s (end of frame 36) and t = 2 s)')
P_()
P_('Case A.  Event-resolved value: pitch(0.148) = %.6f deg, rate = %.9f rad/s, pitch(2 s) = %.4f deg (unwrapped %.4f)' % (
    recsA[37]['pitch'], recsA[37]['rate'], recsA[-1]['pitch'], recsA[-1]['pitch_unwrapped']))
def line(tag, lab):
    try: d = load(tag)
    except Exception: return None
    r36 = d['recs'][37]; r = d['recs'][-1]
    return '  %-34s %10.3e  %+12.6f %+12.6f %+12.6f | %+11.5f %+11.5f %10.5f %+11.6f %11.4e | %9.2e' % (
        lab, 0.004/d['info']['nsub'], r36['pitch'], r36['yaw'], r36['rate'], r['pitch'], r['yaw'], r['rel'], r['rate'], r['gap'], d['info']['peak_pen'])
hdr = '  %-34s %10s  %12s %12s %12s | %11s %11s %10s %11s %11s | %9s' % ('run', 'h_fine [s]', 'pitch(.148)', 'yaw(.148)', 'rate(.148)', 'pitch(2)', 'yaw(2)', 'rel(2)', 'rate(2)', 'gap(2) [m]', 'peak pen')
for case in ('A', 'B'):
    if case == 'B':
        P_()
        P_('Case B.')
    P_(' a) plain fixed step (impact spread over the step in which the gap closes; nsub = 1 is the 4 ms discrete comparison)')
    P_(hdr)
    for n in (1, 2, 4, 8, 16, 32, 64, 128, 256, 1024):
        l = line(f'{case}disc' if n == 1 else f'd{case}_n{n}', f'{case} nsub={n}')
        if l: P_(l)
    P_(' b) with landing (step ends exactly at first touch); fine step in frames 11..40/55, 1024 substeps elsewhere for the last three')
    P_(hdr)
    for tag, lab in ((f'l{case}_n64', 'nsub=64'), (f'l{case}_n256', 'nsub=256'), (f'l{case}_n1024', 'nsub=1024'),
                     ((f'{case}ref_4096' if case == 'B' else 'Aref3d_4096'), 'nsub=4096'), ((f'{case}ref_16384' if case == 'B' else 'Aref3d_16384'), 'nsub=16384'),
                     ((f'{case}ref_65536' if case == 'B' else 'Aref3d_65536'), 'nsub=65536')):
        l = line(tag, f'{case} {lab} landing')
        if l: P_(l)
    f_, m_ = (Af, Am) if case == 'A' else (Bf, Bm)
    r36 = {k: extrap(f_['recs'][37], m_['recs'][37], k) for k in ('pitch', 'yaw', 'rate')}
    re = {k: extrap(f_['recs'][-1], m_['recs'][-1], k) for k in ('pitch', 'yaw', 'rel', 'rate', 'gap')}
    P_('  %-34s %10s  %+12.6f %+12.6f %+12.6f | %+11.5f %+11.5f %10.5f %+11.6f %11.4e |' % (
        'Richardson (16384, 65536)', '-> 0', r36['pitch'][0], r36['yaw'][0], r36['rate'][0], re['pitch'][0], re['yaw'][0], re['rel'][0], re['rate'][0], re['gap'][0]))
    P_('  %-34s %10s  %12.1e %12.1e %12.1e | %11.1e %11.1e %10.1e %11.1e %11.1e |' % (
        '  error estimate |f-m|/3', '', r36['pitch'][1], r36['yaw'][1], r36['rate'][1], re['pitch'][1], re['yaw'][1], re['rel'][1], re['rate'][1], re['gap'][1]))
    if case == 'A':
        P_('  %-34s %10s  %+12.6f %+12.6f %+12.6f | %+11.5f %+11.5f %10.5f %+11.6f %11.4e |' % (
            'event-resolved planar (exact)', '', recsA[37]['pitch'], 0.0, recsA[37]['rate'], recsA[-1]['pitch'], 0.0, recsA[-1]['rel'], recsA[-1]['rate'], recsA[-1]['gap']))
        P_('  -> the 3D stepper extrapolates to the independent event-resolved solution: rate differs by %.1e rad/s, pitch(2 s) by %.1e deg' % (
            abs(r36['rate'][0] - recsA[37]['rate']), abs(unwrap_diff(re['pitch'][0], recsA[-1]['pitch']))))
open(f'{DEL}/convergence.txt', 'w').write('\n'.join(L) + '\n')

# ------------------------------------------------------------------------------- conservation
L = []
P_('MOMENTUM AND ENERGY CHECKS (end of run, t = 2 s)')
def cons(run, lab, fixed):
    r0 = run['recs'][0]; r = run['recs'][-1]
    P_(f'\n{lab}')
    p0 = add(tuple(r0['pT']), tuple(r0['pP'])); p1 = add(tuple(r['pT']), tuple(r['pP']))
    ext = tuple(r['P_load']) if not fixed else add(tuple(r['P_load']), tuple(r['P_contact']))
    P_('  linear momentum: initial (n,t,k) = (%+.9e, %+.3e, %+.3e) N s' % ntk(p0))
    P_('     load impulse       (n,t,k) = (%+.9e, %+.3e, %+.3e) N s' % ntk(tuple(r['P_load'])))
    if fixed: P_('     support reaction on tip (n,t,k) = (%+.9e, %+.3e, %+.3e) N s  (the fixed plate absorbs the opposite)' % ntk(tuple(r['P_contact'])))
    else: P_('     impulse passed tip -> plate (n,t,k) = (%+.9e, %+.3e, %+.3e) N s (internal)' % ntk(mul(tuple(r['P_contact']), -1)))
    P_('     final              (n,t,k) = (%+.9e, %+.3e, %+.3e) N s ; residual = %.2e N s' % (ntk(p1) + (norm(sub(sub(p1, p0), ext)),)))
    def H(rr):
        return add(add(cross(tuple(rr['xT']), tuple(rr['pT'])), tuple(rr['LT'])), add(cross(tuple(rr['xP']), tuple(rr['pP'])), tuple(rr['LP'])))
    h0 = H(r0); h1 = H(r)
    P_('  angular momentum about the world origin: initial (n,t,k) = (%+.6e, %+.6e, %+.6e) N m s' % ntk(h0))
    P_('     external angular impulse (load force and moment%s%s) (n,t,k) = (%+.6e, %+.6e, %+.6e)' % (((', support reaction' if fixed else ''), (', damping torques' if run['info']['cdamp'] else '')) + ntk(tuple(r['H_ext']))))
    P_('     final (n,t,k) = (%+.6e, %+.6e, %+.6e) ; residual = %.2e N m s' % (ntk(h1) + (norm(sub(sub(h1, h0), tuple(r['H_ext']))),)))
    P_('  energy: KE initial %.9e J, final %.9e J' % (r0['ke'], r['ke']))
    P_('     work of the load          %+.9e J   (per-step value; at 4 ms each load impulse is first added and then removed by the contact, which inflates both this and the contact loss by the same amount)' % r['W_load'])
    P_('     contact, normal impulses  %+.9e J' % r['W_cn'])
    P_('     contact, tangential       %+.9e J   (in a sticking impact this part alone can be positive; the contact total is what is dissipated)' % r['W_ct'])
    P_('     contact total             %+.9e J' % (r['W_cn'] + r['W_ct']))
    P_('     angular damping           %+.9e J' % (-r['D_damp']))
    P_('     orientation-update error  %+.3e J  (integrator artefact, -> 0 with h)' % r['E_int'])
    P_('     balance residual          %+.2e J' % (r['ke'] - r0['ke'] - r['W_load'] - r['W_cn'] - r['W_ct'] + r['D_damp'] - r['E_int']))
cons(Ad, 'Case A, 4 ms discrete scheme', True)
cons(Af, 'Case A, 3D stepper with landing, h = 61 ns (cross-check of the event-resolved solution)', True)
# planar A
fr = framesA[-1]; y = fr['y']
yon = [e for e in eventsA if e['type'] == 'load_on'][0]['y']; yoff = [e for e in eventsA if e['type'] == 'load_off'][0]['y']
W = -MA.F*(yoff[0]-yon[0]) + MA.Mt*(yoff[2]-yon[2]); D = sum(e['dKE'] for e in eventsA if e['type'] == 'impact')
P_('\nCase A, event-resolved planar reference')
P_('  linear momentum along n: m(vn_end - vn_0) = %+.12e ; load -F*0.1 = %+.12e ; support reaction = %+.12e ; residual %.1e N s' % (
    MA.m*(y[3]-MA.y0[3]), -MA.F*0.1, fr['cum'][0], MA.m*(y[3]-MA.y0[3]) + MA.F*0.1 - fr['cum'][0]))
P_('  linear momentum along k: m vk_end = %+.9e ; support reaction (k) = %+.9e ; residual %.1e N s' % (MA.m*y[4], fr['cum'][1], MA.m*y[4]-fr['cum'][1]))
P_('  angular momentum about the tip COM (t): I w_end = %+.12e ; load M*0.1 = %+.12e ; support reaction moment = %+.12e ; residual %.1e N m s' % (
    MA.I*y[5], MA.Mt*0.1, fr['cum'][2], MA.I*y[5] - MA.Mt*0.1 - fr['cum'][2]))
P_('  energy: KE0 = %.9e J ; load work = %+.9e J ; lost in the three impacts = %+.9e J (%s) ; KE_end = %.9e J ; residual %.1e J' % (
    MA.ke(MA.y0), W, D, ', '.join('%.6e' % e['dKE'] for e in eventsA if e['type'] == 'impact'), fr['ke'], fr['ke'] - MA.ke(MA.y0) - W - D))
cons(Bd, 'Case B, 4 ms discrete scheme', False)
cons(Bf, 'Case B, reference stepper with landing, h = 61 ns', False)
open(f'{DEL}/conservation.txt', 'w').write('\n'.join(L) + '\n')

# ------------------------------------------------------------------------------- peak penetration / solver health
L = []
P_('PEAK PENETRATION AND SOLVER HEALTH')
for tag, lab in (('Adisc', 'A 4 ms discrete'), ('Bdisc', 'B 4 ms discrete'), ('Aref3d_65536', 'A 3D stepper h=61 ns'), ('Bref_65536', 'B reference h=61 ns')):
    d = load(tag); i = d['info']
    gmin = min((r['gap'] for r in d['recs']), default=0)
    P_('  %-24s peak penetration of an active contact %.2e m; most negative hull gap at a frame end %.2e m; steps %d (landings %d); friction solves direct %d / fallback %d / unconverged %d; false pairs dropped %d' % (
        lab, i['peak_pen'], min(gmin, 0.0), i['nsteps'], i.get('nland', 0), i.get('direct', 0), i.get('gs_calls', 0), i['unconverged'], i['dropped_false_pairs']))
P_('  A event-resolved reference: penetration is zero by construction (events located to a gap of 1e-13 m)')
open(f'{DEL}/penetration.txt', 'w').write('\n'.join(L) + '\n')
print('tables written to', DEL)
