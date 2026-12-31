#!/usr/bin/env python3
"""sens_tables.py out_dir deliver_dir : sensitivity tables from the stepper runs (B reference, A and B at 4 ms)."""
import sys, json, os
from sim3d import dot, N_AX, T_AX, K_AX
OUT, DEL = sys.argv[1], sys.argv[2]
L = []
def P_(s=''): L.append(s)
def row(tag, lab):
    try: d = json.load(open(f'{OUT}/{tag}.json'))
    except Exception: return '  %-46s (missing)' % lab
    a = d['recs'][37]; r = d['recs'][-1]
    wT = a['wT']; wP = a['wP']
    return '  %-46s %+10.5f %+9.5f %+10.6f | (%+.4f,%+.4f,%+.4f) (%+.4f,%+.4f,%+.4f) | %+10.4f %+10.4f %9.4f %+10.6f %10.3e | %3d' % (
        lab, a['pitch'], a['yaw'], a['rate'], dot(wT, N_AX), dot(wT, T_AX), dot(wT, K_AX), dot(wP, N_AX), dot(wP, T_AX), dot(wP, K_AX),
        r['pitch'], r['yaw'], r['rel'], r['rate'], r['gap'], d['info']['n_transitions'])
HDR = '  %-46s %10s %9s %10s | %-26s %-26s | %10s %10s %9s %10s %10s | %3s' % ('variant', 'pitch.148', 'yaw.148', 'rate.148', 'w_tip(n,t,k) at 0.148', 'w_plate(n,t,k) at 0.148', 'pitch(2s)', 'yaw(2s)', 'rel(2s)', 'rate(2s)', 'gap(2s)', 'chg')
P_('SENSITIVITY - stepper runs.  Angles in degrees, rates in rad/s, gap in m; "chg" = number of contact-set changes.')
P_('Reference-type runs use landing, h = 0.98 us in frames 11-55 (values differ from the extrapolated reference by the')
P_('h = 0.98 us discretisation error, about +0.0004 rad/s and +0.04 deg at 2 s; differences between rows are what matters).')
P_()
P_('B, continuous-type (fine step)')
P_(HDR)
for tag, lab in (('sB_base', 'base (mu 0.5, c 0.05, h_load -1.5 mm)'),
                 ('sB_mu0.00', 'mu = 0'), ('sB_mu0.20', 'mu = 0.20'), ('sB_mu0.30', 'mu = 0.30'), ('sB_mu0.35', 'mu = 0.35'), ('sB_mu0.40', 'mu = 0.40'),
                 ('sB_mu0.45', 'mu = 0.45'), ('sB_mu0.49', 'mu = 0.49'), ('sB_mu0.51', 'mu = 0.51'), ('sB_mu0.55', 'mu = 0.55'), ('sB_mu0.60', 'mu = 0.60'),
                 ('sB_mu0.80', 'mu = 0.80'), ('sB_mu1.00', 'mu = 1.00'),
                 ('sB_cdamp0', 'angular damping off'), ('sB_damplin', 'damping factor (1 - c h) instead of exp(-c h)'), ('sB_nogyro', 'gyroscopic term dropped'),
                 ('sB_dt32', 'frame length = binary32 value of 0.004'),
                 ('sB_shift-31um', 'tip 31.0 um closer (touch before load starts)'), ('sB_shift-29.9um', 'tip 29.9 um closer (touch 4 us after load)'),
                 ('sB_shift-20um', 'tip 20 um closer'), ('sB_shift-10um', 'tip 10 um closer'), ('sB_shift-1um', 'tip 1 um closer'),
                 ('sB_shift+1um', 'tip 1 um farther'), ('sB_shift+10um', 'tip 10 um farther'), ('sB_shift+40um', 'tip 40 um farther'),
                 ('sB_lever0.0', 'load height 0'), ('sB_lever-1.0', 'load height -1.0 mm'), ('sB_lever-1.4', 'load height -1.4 mm'),
                 ('sB_lever-1.5', 'load height -1.5 mm exactly'), ('sB_lever-1.6', 'load height -1.6 mm'), ('sB_lever-2.0', 'load height -2.0 mm'),
                 ('sB_lever-2.75', 'load height -2.75 mm (as in A)')):
    P_(row(tag, lab))
P_()
P_('B, 4 ms discrete scheme')
P_(HDR)
for tag, lab in (('Bdisc', 'base'), ('dB_dt32', 'frame length = binary32 value'), ('dB_damplin', 'damping factor (1 - c dt)'), ('dB_nogyro', 'gyroscopic term dropped'),
                 ('dB_mu0.40', 'mu = 0.40'), ('dB_mu0.60', 'mu = 0.60'), ('dB_margin0.5mm', 'detection margin 0.5 mm'), ('dB_margin2mm', 'detection margin 2 mm'),
                 ('dB_shift-31um', 'tip 31 um closer'), ('dB_shift+10um', 'tip 10 um farther'), ('dB_shift+60um', 'tip 60 um farther')):
    P_(row(tag, lab))
P_()
P_('A, 4 ms discrete scheme')
P_(HDR)
for tag, lab in (('Adisc', 'base'), ('dA_dt32', 'frame length = binary32 value'), ('dA_margin0.5mm', 'detection margin 0.5 mm'), ('dA_margin2mm', 'detection margin 2 mm'),
                 ('dA_shift-31um', 'tip 31 um closer'), ('dA_shift+10um', 'tip 10 um farther'), ('dA_shift+60um', 'tip 60 um farther'),
                 ('dA_lever-3.1', 'load height -3.1 mm (below the contact segment)'), ('dA_lever-3.5', 'load height -3.5 mm (below the contact segment)')):
    P_(row(tag, lab))
P_()
for t, lab in (('audit_B_n256', 'B, landing, h = 15.6 us'), ('audit_B_disc', 'B, 4 ms')):
    try:
        i = json.load(open(f'{OUT}/{t}.json'))['info']
        P_('Coulomb uniqueness audit (%s): %d contact solves re-solved over all open/stick/slide combinations and 8 slip directions; %d had a second self-consistent solution' % (lab, i['audit_steps'], i['audit_multi_count']))
    except Exception: pass
open(f'{DEL}/sensitivity_steppers.txt', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
