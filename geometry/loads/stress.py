"""Independent checks for the 61 load / release trials, plus all per-case measurements."""
from pathlib import Path
import math,csv,hashlib,tempfile
from analyse import here,read,rows,dump
def drift(a,b):return math.dist(a['position'],b['position'])*1000
def gap(x):return 1000*(x['q'][0]-x['q'][1])
def speed(x):return math.hypot(*x['velocity'])
def angle(a,b):
    cos=abs(sum(u*v for u,v in zip(a,b)))/(math.hypot(*a)*math.hypot(*b))
    return math.degrees(2*math.acos(min(1.,cos)))
def stats(path,row):
    name=row['case']
    s,a=read(path,row)
    lines=path.read_text().splitlines()
    r=[[float(z) for z in l.split()[1:]] for l in lines if l.startswith('LOAD ')]
    assert len(r)==500 and all(len(x)==9 and x[0]==i and all(map(math.isfinite,x)) for i,x in enumerate(r))
    assert all(x[1]+1e-7>=x[2]>=0 and x[3]+x[4]<=a[i]['contacts'] and abs(math.hypot(*x[5:])-1)<1e-5 for i,x in enumerate(r))
    c=math.sqrt(.5)
    t=angle(r[0][5:],[0,-c,0,c])
    assert abs(t-abs(float(row['world_y_degrees'])+float(row['world_z_degrees'])))<.0001,(name,t)
    assert all(math.isfinite(x) for x in (s['peak_drift_mm'],s['peak_speed_mps']))
    q,z=a[249],a[439]
    y,u=a[299],a[489]
    def motion(x,x0):return 1000*(x['position'][2]-x0['position'][2])
    def mag(x):return math.hypot(*x['velocity'])
    def speedz(x,x0):return 1000*(x['velocity'][2]-x0['velocity'][2])
    dv=[math.dist(a[i]['velocity'],a[i-1]['velocity']) if i else 0 for i in range(500)]
    dvx=[abs(a[i]['velocity'][0]-a[i-1]['velocity'][0]) if i else 0 for i in range(500)]
    xyz=next(l for l in lines if l.startswith('BITS -1 plate shape '))
    assert ('gpu=1' in xyz) or ('gpu=0' in xyz)
    stat=dict(plate_gpu=int('gpu=1' in xyz),
        onset_sep_mm=round(a[250]['minSeparation']*1000,6) if a[250]['contacts'] else '',
        onset_impulse_sum=r[250][1],onset_dvx=dvx[250],onset_dv=dv[250],
        max_step_mps=max(dv[:310]),max_step_frame=dv.index(max(dv[:310])),
        load_dvx=max(dvx[250:300]),peak_release_dvx=max(dvx[310:440]),
        peak_release_dv=max(dv[310:440]),release_kick_frame=max(range(310,440),key=dv.__getitem__),
        first_points=s['first_points'],first_sep_mm=s['first_sep_mm'],min_sep_mm=s['min_sep_mm'],
        hold_peak_speed=max(map(speed,a[:310])),seat_peak_mm=max(drift(x,a[0]) for x in a[:250]),
        peak_impulse=max(x[1] for x in r[:310]),peak_point_impulse=max(x[2] for x in r[:310]),
        load_sum_impulse=sum(x[1] for x in r[250:300]),load_peak_impulse=max(x[1] for x in r[250:300]),
        load_two_sided=sum(x[3]>0 and x[4]>0 for x in r[250:300]),
        load_frames=sum(x['contacts']>0 for x in a[250:300]),load_dz_mm=motion(y,q),
        load_peak_mm=max(drift(x,q) for x in a[250:300]),load_dvz_mm_s=speedz(y,q),
        load_dangle_deg=angle(r[249][5:],r[299][5:]),load_open_mm=gap(y),
        before_load_deg=angle(r[249][5:],[0,-c,0,c]),loaded_deg=angle(r[299][5:],[0,-c,0,c]),
        release_peak_mps=max(map(speed,a[310:440])),release_impulse=max(x[1] for x in r[310:440]),
        release_mm=max(drift(x,a[309]) for x in a[310:440]),last_report=s['last_report'],open_mm=gap(z),
        free_frames=sum(x['contacts']>0 for x in a[440:]),free_dz_mm=motion(u,z),
        free_dvz_mm_s=speedz(u,z),end_open_mm=gap(a[499]))
    return {k:round(v,9) if isinstance(v,float) else v for k,v in stat.items()}
