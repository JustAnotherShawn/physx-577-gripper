#!/usr/bin/env python3
"""Step 1: geometry, rounding reconciliation, initial gap, first-contact kinematics.
Exact rational arithmetic (fractions.Fraction) on the binary32 inputs; no engine used.
Usage: python3 geometry.py <folder with inputs.json, A-start.txt, B-start.txt>"""
import json, struct, sys, math
from fractions import Fraction as Fr

D = sys.argv[1] if len(sys.argv) > 1 else '.'
inp = json.load(open(D + '/inputs.json'))

def f32(hexword):
    return struct.unpack('>f', bytes.fromhex(hexword))[0]

def is_f32(x):
    return struct.unpack('>f', struct.pack('>f', x))[0] == x

# ---------- 1. check JSON against the BITS records -------------------------------------
def check_bits(case):
    name = case['case']
    recs = [l.split() for l in open(f'{D}/{name}-start.txt') if l.startswith('BITS')]
    bad = 0; n = 0
    for body in ('plate', 'tip'):
        b = case[body]
        for r in recs:
            if r[2] != body: continue
            kind = r[3]
            if kind == 'pose':
                vals = [f32(w) for w in r[4:17]]
                ref = b['actor_origin_world_m'] + b['q_actor_to_world_xyzw'] + b['v_com_world_m_s'] + b['omega_world_rad_s']
            elif kind == 'mass':
                vals = [f32(w) for w in r[4:15]]
                ref = [b['mass_kg']] + b['principal_inertia_kg_m2'] + b['com_in_actor_m'] + b['q_principal_to_actor_xyzw']
            elif kind == 'vertex':
                vals = [f32(w) for w in r[6:9]]
                ref = b['vertices_actor_m'][int(r[5])]
            elif kind == 'face':
                vals = [f32(w) for w in r[6:10]]
                fi = int(r[5]); ref = b['faces_actor'][fi]['plane_nx_ny_nz_d']
                if [int(x) for x in r[10:14]] != b['faces_actor'][fi]['vertices']: bad += 1
            else:
                continue
            for a, c in zip(vals, ref):
                n += 1
                if a != c: bad += 1; print('MISMATCH', name, body, kind, a, c)
    print(f'case {name}: {n} binary32 words compared with inputs.json, mismatches = {bad}')

for c in inp['cases']:
    check_bits(c)

A = inp['cases'][0]; B = inp['cases'][1]
for body in ('plate', 'tip'):
    same = all(A[body][k] == B[body][k] for k in ('actor_origin_world_m', 'q_actor_to_world_xyzw', 'v_com_world_m_s',
               'mass_kg', 'principal_inertia_kg_m2', 'com_in_actor_m', 'q_principal_to_actor_xyzw', 'vertices_actor_m', 'faces_actor'))
    print(f'{body}: geometry, pose, mass data identical in A and B: {same}')

# ---------- 2. exact geometry ---------------------------------------------------------
def V(lst): return [Fr(x) for x in lst]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def sub(a, b): return [x - y for x, y in zip(a, b)]
def add(a, b): return [x + y for x, y in zip(a, b)]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def fl(v): return [float(x) for x in v]

tip, plate = A['tip'], A['plate']
print('\nquaternion norms (actor->world): plate %.10f tip %.10f -> normalised = identity exactly (x=y=z=0)' % (
      math.sqrt(sum(x*x for x in plate['q_actor_to_world_xyzw'])), math.sqrt(sum(x*x for x in tip['q_actor_to_world_xyzw']))))

To = V(tip['actor_origin_world_m']); Po = V(plate['actor_origin_world_m'])
Tv = [add(To, V(v)) for v in tip['vertices_actor_m']]      # world vertices (identity rotation)
Pv = [add(Po, V(v)) for v in plate['vertices_actor_m']]
Tc = add(To, V(tip['com_in_actor_m'])); Pc = add(Po, V(plate['com_in_actor_m']))
print('tip   COM world  =', fl(Tc))
print('plate COM world  =', fl(Pc))

print('\n-- face-plane vs vertex rounding (residual n.x+d at the face\'s own vertices, and |n|-1) --')
for nm, b in (('plate', plate), ('tip', tip)):
    worst = 0
    for f in b['faces_actor']:
        n = V(f['plane_nx_ny_nz_d'][:3]); d = Fr(f['plane_nx_ny_nz_d'][3])
        res = [float(dot(n, V(b['vertices_actor_m'][i])) + d) for i in f['vertices']]
        allv = max(float(dot(n, V(v)) + d) for v in b['vertices_actor_m'])
        nn = math.sqrt(float(dot(n, n))) - 1
        # exact plane through first three vertices
        p = [V(b['vertices_actor_m'][i]) for i in f['vertices']]
        ne = cross(sub(p[1], p[0]), sub(p[2], p[0])); L = math.sqrt(float(dot(ne, ne)))
        ang = math.acos(min(1.0, abs(float(dot(ne, n))) / L / (1 + nn)))
        planar = float(dot(ne, sub(p[3], p[0]))) / L
        print(f'  {nm} face {f["index"]}: residuals {min(res):+.2e}..{max(res):+.2e} m, max over all vertices {allv:+.2e}, '
              f'|n|-1 {nn:+.1e}, angle to vertex plane {ang:.1e} rad, 4th-vertex out of plane {planar:+.1e} m')
        worst = max(worst, max(abs(r) for r in res))
    print(f'  {nm}: worst plane/vertex mismatch {worst:.2e} m')

# nominal axes
n_ = [Fr(8, 10), Fr(6, 10), Fr(0)]; t_ = [Fr(-6, 10), Fr(8, 10), Fr(0)]; k_ = [Fr(0), Fr(0), Fr(1)]
def ntk(v): return [float(dot(v, n_)), float(dot(v, t_)), float(dot(v, k_))]
print('\n-- tip vertices relative to tip COM, in (n,t,k) [mm] --')
for i, v in enumerate(Tv):
    print('  T%d' % i, ['%+.7f' % (1e3 * x) for x in ntk(sub(v, Tc))])
print('-- plate vertices, world, in (n,t,k) [mm] --')
for i, v in enumerate(Pv):
    print('  P%d' % i, ['%+.7f' % (1e3 * x) for x in ntk(v)])

# opposing features: tip face 2 (outward normal ~ -n) vs plate edge P0-P5 (faces 1 (+x) and 2 (+y))
f2 = tip['faces_actor'][2]
print('\nopposing features: tip face 2 (vertices %s, outward normal %s) and plate edge P0-P5 (between plate faces 1 and 2)' % (
      f2['vertices'], f2['plane_nx_ny_nz_d'][:3]))
e = sub(Pv[5], Pv[0])
print('plate edge P0->P5 direction (world) =', fl(e), ' (exactly -k), length %.9f m' % float(-e[2]))
# exact tip face-2 plane from its vertices 4,3,2 (world)
p4, p3, p2, p6 = Tv[4], Tv[3], Tv[2], Tv[6]
nf = cross(sub(p3, p4), sub(p2, p4))          # check orientation outward (-n)
if dot(nf, n_) > 0: nf = [-x for x in nf]
L = math.sqrt(float(dot(nf, nf)))
nfu = [float(x) / L for x in nf]
print('tip face-2 unit normal from vertices =', nfu, ' angle to -n nominal %.2e rad' % math.acos(min(1.0, -sum(a*float(b) for a, b in zip(nfu, n_)))))
g_vert = [float(dot(nf, sub(P, p4))) / L for P in (Pv[0], Pv[5])]
print('gap, vertex-defined tip face plane to P0 and P5: %.12e  %.12e m' % tuple(g_vert))
# with the stored plane
npl = V(f2['plane_nx_ny_nz_d'][:3]); dpl = Fr(f2['plane_nx_ny_nz_d'][3])
g_pl = [float(dot(npl, sub(P, To)) + dpl) for P in (Pv[0], Pv[5])]
print('gap, stored tip face plane (n.x+d)        : %.12e  %.12e m' % tuple(g_pl))
# nominal-axis gap: min over tip vertices of n.(x) minus n.(plate edge)
gn = min(dot(n_, v) for v in Tv) - dot(n_, Pv[0])
print('gap along nominal n (tip support - edge)  : %.12e m' % float(gn))
print('   tip vertices n-coordinate world [mm]:', ['%.9f' % (1e3 * float(dot(n_, v))) for v in Tv])
print('   plate edge n-coordinate [mm]: %.9f, t-coordinate [mm]: %.9f' % (1e3 * float(dot(n_, Pv[0])), 1e3 * float(dot(t_, Pv[0]))))
print('   tip COM (n,t,k) [mm]:', ['%.9f' % (1e3 * x) for x in ntk(Tc)])
# projected overlap of the plate edge on the tip face (in face coordinates t, k relative to tip COM)
zlo_tip = float(min(v[2] for v in (p4, p3, p2, p6))); zhi_tip = float(max(v[2] for v in (p4, p3, p2, p6)))
zlo_pl, zhi_pl = float(Pv[5][2]), float(Pv[0][2])
lo, hi = max(zlo_tip, zlo_pl), min(zhi_tip, zhi_pl)
print('projected overlap along k: tip face z in [%.10e, %.10e], plate edge z in [%.10e, %.10e]' % (zlo_tip, zhi_tip, zlo_pl, zhi_pl))
print('   -> overlap segment z in [%.10e, %.10e] m (length %.10e m); relative to tip COM: [%.10e, %.10e]' % (
      lo, hi, hi - lo, lo - float(Tc[2]), hi - float(Tc[2])))
tl = [float(dot(t_, sub(v, Tc))) for v in (p4, p3, p2, p6)]
print('   along t: tip face spans [%.9e, %.9e] m about COM; plate edge at t = %.3e m about COM' % (min(tl), max(tl), float(dot(t_, sub(Pv[0], Tc)))))

# approach kinematics
v = V(tip['v_com_world_m_s']); vn = -dot(v, n_); vt = dot(v, t_)
print('\ntip approach speed along -n: %.12e m/s; along t: %.3e m/s' % (float(vn), float(vt)))
g0 = float(gn)
print('unloaded time to touch g0/v = %.9e s' % (g0 / float(vn)))
for nm, c in (('A', A), ('B', B)):
    w = c['applied_to_tip_about_com_world']
    F = V(w['force_N']); M = V(w['moment_Nm'])
    Fn = -float(dot(F, n_)); Mt = float(dot(M, t_))
    print(f'case {nm}: force along -n {Fn:.12e} N (t-comp {float(dot(F,t_)):+.2e}), moment about t {Mt:+.12e} N m (n-comp {float(dot(M,n_)):+.2e}), '
          f'equivalent height M/F = {-Mt/Fn*1e3:+.9f} mm')
