"""Validate full trajectories and recompute the paired results from observations."""
from pathlib import Path
import csv, json, math, re, hashlib, sys
from collections import Counter
here=Path(__file__).resolve().parent
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def dump(p,r):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]))
        w.writeheader()
        w.writerows(r)
def digest(lines):return hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
def read(p,case,corner=False):
    lines=p.read_text(errors='replace').splitlines()
    def get(tag):return [l for l in lines if l.startswith(tag+' ')]
    def payload(tag):return [json.loads(l[len(tag)+1:]) for l in get(tag)]
    a=payload('STATE')
    assert len(a)==500 and [x['frame'] for x in a]==list(range(500)),p
    impact=get('IMPACT')
    dt=int(impact[0].split()[1])*1e-6 if impact else .004
    dtlabel=format(dt,'.6f') if impact else '0.004'
    assert get('GPU')==['GPU enabled=1 broadphase=4 dt='+dtlabel+' solver=1'],p
    assert (corner or len(get('JOINTS'))==2) and len(get('MASS'))==1,p
    for name in (['Object','Tip'] if corner else ['Object','link7','link8']):
        assert get('SHAPES '+name)==['SHAPES '+name+' n=1'],p
        assert len(get('SHAPE '+name))==1 and get('SHAPE '+name)[0].startswith('SHAPE '+name+' idx=0 type=5 '),p
    headers=[l for l in lines if l.startswith(('GPU ','MASS ','SHAPES ','SHAPE ','JOINTS '))]
    for i,x in enumerate(a):
        assert abs(x['t']-dt*(i+1))<1e-7 and all(map(math.isfinite,[*x['position'],*x['velocity'],*x['q'],x['angularSpeed'],x['minSeparation']])),(p,i)
    c=[x for x in a if x['contacts']>0]
    assert c and len(payload('SUMMARY'))==1,p
    s=payload('SUMMARY')[0]
    fi=c[0]['frame']
    assert s['firstContactFrame']==fi and s['minSeparation']==min(x['minSeparation'] for x in c),p
    pts={}
    for line in get('CONTACT'):
        k=re.search(r'frame=(\d+) .*?sep=([-+.0-9eE]+) ',line)
        pts.setdefault(int(k[1]),[]).append(float(k[2]))
    for x in c:
        i=x['frame']
        if i<=fi+12:
            assert len(pts[i])==x['contacts'] and min(pts[i])==x['minSeparation'],(p,i)
    start=a[0]['position']
    if get('BITS -1 plate pose'):
        import struct
        start=[struct.unpack('>f',bytes.fromhex(val))[0] for val in get('BITS -1 plate pose')[0].split()[4:7]]
    drifts=[math.dist(x['position'],start)*1000 for x in a]
    speeds=[math.hypot(*x['velocity']) for x in a]
    assert abs(max(drifts)-s['maxDrift']*1000)<.0006 and abs(max(speeds)-s['maxSpeed'])<.000002,(p,max(drifts),s)
    err=abs((a[-1]['q'][0]-a[-1]['q'][1])*1000-float(case['mm']))
    def mm(v):return round(1000*v,5)
    details=dict(first_frame=fi,first_sep_mm=mm(c[0]['minSeparation']),first_points=c[0]['contacts'],
        first_below_minus5=next((x['frame'] for x in c if x['minSeparation']<-.005),''),
        min_sep_mm=mm(s['minSeparation']),peak_drift_mm=mm(s['maxDrift']),peak_speed_mps=s['maxSpeed'],
        reports=len(c),last_report=c[-1]['frame'],end_drift_mm=round(drifts[-1],6),
        final_open_mm=mm(a[-1]['q'][0]-a[-1]['q'][1]),abs_gap_error_mm=round(err,7),
        state_sha256=digest(get('STATE')),contact_sha256=digest(get('CONTACT')),setup_sha256=digest(headers))
    return details,a
