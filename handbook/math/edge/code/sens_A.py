#!/usr/bin/env python3
"""sens_A.py - sensitivity of case A (event-resolved planar model): gap at load start, load height,
load timing rounding, and the sequential-versus-simultaneous impact family."""
import math, sys, json
import planar_A
path = sys.argv[1] if len(sys.argv) > 1 else 'inputs.json'

def summary(M, **kw):
    frames, events = planar_A.run(M, **kw)
    f36 = [f for f in frames if f['frame'] == 36][0]; fend = frames[-1]
    nimp = sum(1 for e in events if e['type'] == 'impact')
    y = f36['y']; ye = fend['y']
    wrapped = math.degrees(math.atan2(math.sin(ye[2]), math.cos(ye[2])))
    return dict(pitch148=math.degrees(y[2]), rate148=y[5], vn148=y[3], S148=f36['S'], pitch2=math.degrees(ye[2]), pitch2_signed=wrapped,
                rate2=ye[5], nimp=nimp, ke2=fend['ke'], events=events, frames=frames)

def cls(r):
    if abs(r['rate2']) < 1e-6 and abs(r['pitch2']) < 1e-3: return 'seated, no rotation'
    if r['pitch148'] > 2.9: return 'tips over bottom edge'
    return 'rocking when released'

out = {}
M0 = planar_A.Model(path)
base = summary(M0)
print('BASE: pitch(0.148)=%.6f deg rate(0.148)=%.6f rad/s pitch(2 s)=%.4f deg (signed %.4f) impacts=%d' % (base['pitch148'], base['rate148'], base['pitch2'], base['pitch2_signed'], base['nimp']))

print('\n1. gap at load start (shift of the tip along n; nominal g_on = 2.99879e-05 m, touch at 0.049343 s)')
print('   shift_um  g_on_um   first_touch_s  pitch_at_touch_rad  impacts  pitch148_deg  rate148_rad_s  pitch2s_deg(unwrapped)  class')
rows = []
for sh in (-40e-6, -31e-6, -30e-6, -29.98e-6, -29.9e-6, -29e-6, -25e-6, -20e-6, -10e-6, -1e-6, 0.0, 1e-6, 10e-6, 20e-6, 40e-6, 60e-6, 100e-6):
    M = planar_A.Model(path, shift_n=sh)
    r = summary(M)
    imp = [e for e in r['events'] if e['type'] == 'impact']
    t1 = imp[0]['t'] if imp else float('nan'); th1 = imp[0]['ypre'][2] if imp else float('nan')
    g_on = M.gB(M.y0) + M.y0[3]*M.t_on
    rows.append((sh*1e6, g_on*1e6, t1, th1, r['nimp'], r['pitch148'], r['rate148'], r['pitch2'], cls(r)))
    print('   %+8.2f  %+8.3f  %.9f  %.6e  %5d  %+12.6f  %+12.6f  %+14.4f  %s' % rows[-1])
out['gap'] = rows

print('\n2. load height (moment = -F z t), other inputs nominal')
print('   z_mm   impacts  pitch148_deg  rate148_rad_s  pitch2s_deg(unwrapped)  class')
rows = []
for z in (0.0, -0.5e-3, -1.0e-3, -1.5e-3, -2.0e-3, -2.25e-3, -2.5e-3, -2.6e-3, -2.7e-3, -2.75e-3, -2.8e-3, -2.9e-3, -3.0e-3, -3.25e-3):
    M = planar_A.Model(path, lever=z)
    try:
        r = summary(M)
        rows.append((z*1e3, r['nimp'], r['pitch148'], r['rate148'], r['pitch2'], cls(r)))
        print('   %+6.3f  %5d  %+12.6f  %+12.6f  %+14.4f  %s' % rows[-1])
    except Exception as ex:
        print('   %+6.3f  failed: %s' % (z*1e3, ex))
out['lever'] = rows

print('\n3. frame length: nominal 0.004 s vs binary32 0.004000000189989805 s (load from 12 dt to 37 dt)')
dt32 = 0.004000000189989805
M = planar_A.Model(path, t_on=12*dt32, t_off=37*dt32)
r = summary(M)
print('   nominal : pitch148=%.9f rate148=%.9f pitch2=%.6f' % (base['pitch148'], base['rate148'], base['pitch2']))
print('   binary32: pitch(at 0.148)=%.9f rate=%.9f pitch2=%.6f   (differences %.2e deg, %.2e rad/s, %.2e deg)' % (
    r['pitch148'], r['rate148'], r['pitch2'], r['pitch148']-base['pitch148'], r['rate148']-base['rate148'], r['pitch2']-base['pitch2']))
out['dt32'] = (r['pitch148'], r['rate148'], r['pitch2'])

print('\n4. impact family: pitch rate left after the first double impact = lambda * (sequential rigid value)')
print('   lambda = 1: rigid bodies, impacts 0.147 ms apart (the reference); lambda = 0: both ends treated as one simultaneous line impact')
ev = [e for e in base['events'] if e['type'] == 'impact']
e2 = ev[1]
print('   state after impact 2 (t=%.9f): w = %.9f rad/s' % (e2['t'], e2['ypost'][5]))
print('   lambda   w_after   impacts  pitch148_deg  rate148_rad_s  pitch2s_deg(unwrapped)  class')
rows = []
for lam in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.65, 0.66, 0.67, 0.68, 0.7, 0.8, 0.9, 1.0):
    y = list(e2['ypost']); y[5] *= lam; y[3] = 0.0 if lam == 0 else y[3]
    S = ('T',) if lam > 0 else ('B', 'T')
    try:
        frames, events = planar_A.run(M0, start=(e2['t'], y, S))
        f36 = [f for f in frames if f['frame'] == 36][0]; fe = frames[-1]
        nimp = sum(1 for e in events if e['type'] == 'impact')
        r = dict(pitch148=math.degrees(f36['y'][2]), rate148=f36['y'][5], pitch2=math.degrees(fe['y'][2]), rate2=fe['y'][5])
        rows.append((lam, y[5], nimp, r['pitch148'], r['rate148'], r['pitch2'], cls(r)))
        print('   %5.2f  %+9.5f  %5d  %+12.6f  %+12.6f  %+14.4f  %s' % rows[-1])
    except Exception as ex:
        print('   %5.2f  failed: %s' % (lam, ex))
out['family'] = rows
json.dump(out, open('out/sens_A.json', 'w'))
