#!/usr/bin/env python3
"""run_case.py CASE NSUB [key=value ...]  -> out/<tag>.json   (per-frame records, info, contact-set log)
options: mu=, cdamp=, shift_n=, lever=, frame_dt=, margin=, damp_mode=, coarse= (substeps outside frames 11..40), tag="""
import sys, json, time, sim3d
case = sys.argv[1]; nsub = int(sys.argv[2])
kw = {}; tag = None; coarse = None; fine_to = 40
for a in sys.argv[3:]:
    k, v = a.split('=')
    if k == 'tag': tag = v
    elif k == 'coarse': coarse = int(v)
    elif k == 'fine_to': fine_to = int(v)
    elif k == 'damp_mode': kw[k] = v
    elif k in ('land', 'gyro', 'audit'): kw[k] = bool(int(v))
    else: kw[k] = float(v)
if coarse:
    kw['nsub_fn'] = lambda f: nsub if 11 <= f <= fine_to else coarse
tag = tag or ('%s_n%d' % (case, nsub) + ''.join('_%s' % a.replace('=', '') for a in sys.argv[3:] if not a.startswith('tag=')))
log = []
t0 = time.time()
recs, info = sim3d.simulate('inputs.json', case, nsub=nsub, log=log, **kw)
info['wall_s'] = time.time() - t0; info['nsub'] = nsub; info['case'] = case; info['options'] = sys.argv[3:]
info['n_transitions'] = sum(1 for e in log if not e['follow'])
def clean(e):
    return dict(t=e['t'], t_end=e['t_end'], follow=e['follow'], h=e['h'], active=['%s%d-%d' % k for k in e['active']], lam={'%s%d-%d' % k: v for k, v in e['lam'].items()},
                g={'%s%d-%d' % k: v for k, v in e['g'].items()}, z={'%s%d-%d' % k: v for k, v in e['z'].items()},
                mode={'%s%d-%d' % k: v for k, v in e['mode'].items()},
                pitch=e['pitch'], yaw=e['yaw'], rate=e['rate'], vT=e['vT'], wT=e['wT'], vP=e['vP'], wP=e['wP'], xT=e['xT'], ke=e['ke'],
                pre=e['pre'], imp={'%s%d-%d' % k: v for k, v in e['imp'].items()}, qT=e['qT'], qP=e['qP'], xP=e['xP'], ke_pre=e['ke_pre'])
json.dump(dict(info=info, recs=recs, log=[clean(e) for e in log[:4000]]), open('out/%s.json' % tag, 'w'))
r = recs[-1]; r36 = recs[37]
print('%s nsub=%d wall=%.0fs  t=0.148: pitch=%+.6f yaw=%+.6f rate=%+.6f | t=2: pitch=%+.5f yaw=%+.5f rel=%.5f rate=%+.6f gap=%.4e ke=%.6e pen=%.2e trans=%d %s' % (
    tag, nsub, info['wall_s'], r36['pitch'], r36['yaw'], r36['rate'], r['pitch'], r['yaw'], r['rel'], r['rate'], r['gap'], r['ke'], info['peak_pen'], info['n_transitions'],
    {k: info[k] for k in ('dropped_false_pairs', 'unconverged', 'gs_calls')}))
