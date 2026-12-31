#!/usr/bin/env python3
"""
line_model.py - bodies on a line joined by contact rows, solved with the copied GPU TGS arithmetic.

Every contact row here is the V5 row: ONE accumulated scalar impulse, applied equal and opposite, clamped as a total
(never below zero). Two things can be switched:

  limit='increment'  the joint speed limit as V5 has it: each visit clamps the speed and forgets what it removed
  limit='total'      the same limit as a row with its own accumulated impulse: on each visit the impulse it has
                     applied so far is taken off, the speed is clamped, and the new total is stored. It can therefore
                     give back what is no longer needed
  withdraw=True      a contact whose request exceeds the cap ("deep") stops using its penetration bias at half the
                     step and takes its whole impulse back on that visit, equal and opposite; the row then goes on
                     as an ordinary velocity row. Nothing else about deep points (no budget).

Bodies: list of dict(m, x, v). Contacts: list of (i, j, L): body j sits ahead of body i, contact distance L.
Limits: dict body -> (vmax, anchor_v): |v - anchor_v| <= vmax.
"""
import math

def step(bodies, contacts, dt, limits=None, limit='increment', withdraw=False, npos=64, nvel=1, vcap=3.0, frac=0.5, order=None):
    hs = dt/npos; coeff = min(0.9, 2.0/math.sqrt(npos)); limits = limits or {}
    rows = []
    for (i, j, L) in contacts:
        sep0 = (bodies[j]['x'] - bodies[i]['x']) - L
        ri = 1.0/bodies[i]['m']; rj = 1.0/bodies[j]['m']
        bias = (-1.0/hs) if sep0 > 0.0 else (-coeff/hs)
        rows.append(dict(i=i, j=j, sep0=sep0, ri=ri, rj=rj, recip=1.0/(ri + rj), bias=bias, applied=0.0,
                         deep=(sep0 < 0.0 and bias*sep0 > vcap), released=False, d=0.0))
    mult = {b: 0.0 for b in limits}                 # accumulated impulse of each speed limit (one signed scalar)
    removed = {b: 0.0 for b in limits}              # what an increment clamp has taken, for the record
    elapsed = 0.0
    def solve_contact(R, minPen):
        bi = bodies[R['i']]; bj = bodies[R['j']]
        nv = bj['v'] - bi['v']
        if withdraw and R['deep'] and not R['released'] and elapsed >= frac*dt and minPen < 0.0:
            w = R['applied']; bj['v'] -= w*R['rj']; bi['v'] += w*R['ri']; R['applied'] = 0.0; R['released'] = True
            return
        mp = 0.0 if R['released'] else minPen
        biased = min(vcap, R['bias']*max(mp, R['sep0'] + R['d']))
        dF = max(R['recip']*biased - nv*R['recip'], -R['applied'])
        R['applied'] += dF; bj['v'] += dF*R['rj']; bi['v'] -= dF*R['ri']
    def solve_limits():
        for b, (vmax, av) in limits.items():
            B = bodies[b]; rel = B['v'] - av
            if limit == 'increment':
                new = max(-vmax, min(vmax, rel)); removed[b] += abs(new - rel)*B['m']; B['v'] = av + new
            else:
                free = rel - mult[b]/B['m']                 # the speed the body would have without the limit's impulse so far
                new = max(-vmax, min(vmax, free))
                mult[b] = (new - free)*B['m']; B['v'] = av + new
    seq = order if order is not None else list(range(len(rows)))
    for it in range(npos):
        for k in seq: solve_contact(rows[k], -1e30)
        solve_limits()
        for B in bodies: B['x'] += B['v']*hs
        for R in rows: R['d'] += (bodies[R['j']]['v'] - bodies[R['i']]['v'])*hs
        elapsed += hs
    for it in range(nvel):
        for k in seq: solve_contact(rows[k], 0.0)
        solve_limits()
    return dict(applied=[R['applied'] for R in rows], mult=mult, removed=removed)

def momentum(bodies): return sum(B['m']*B['v'] for B in bodies)
def gaps(bodies, contacts): return [((bodies[j]['x'] - bodies[i]['x']) - L)*1e6 for (i, j, L) in contacts]

def finger_plate(overlap, u=0.0):
    """body 0 = finger (0.0265 kg, speed limit 0.1 m/s relative to an anchor moving at u), body 1 = plate (0.43 kg effective)"""
    return [dict(m=0.0265, x=0.0, v=u), dict(m=0.43, x=0.1 - overlap, v=u)], [(0, 1, 0.1)], {0: (0.1, u)}
def chain(ovL, ovR, u=0.0, m=(1.0, 1.0, 1.0)):
    return [dict(m=m[0], x=0.0, v=u), dict(m=m[1], x=0.1 - ovL, v=u), dict(m=m[2], x=0.2 - ovL - ovR, v=u)], [(0, 1, 0.1), (1, 2, 0.1)]
