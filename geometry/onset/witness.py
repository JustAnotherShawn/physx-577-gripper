"""PLANAR046 original_10 loaded wake. Offline geometry only. Assisted by Codex"""
from pathlib import Path
import csv, hashlib, json, math, sys
home=Path(__file__).resolve().parent
suite=home.parent
sys.path.insert(0,str(suite/'loads'))
assert __debug__ and sys.dont_write_bytecode
from geometry import axes,dot,floats,points,spacing,sub
name='original_10-1.log'
v5=(suite/'loads/fixtures/v5'/name).read_bytes()
logs={}
for arm,raw,h in [
    ('stock',(suite/'stock'/'regression'/name).read_bytes(),'b618aa8fcccf5a054b3f9532043ca8f98fdba01d61c8e3641be34fe5f117ad41'),
    ('candidate',(suite/'streams'/'regression'/name).read_bytes(),'43f392a6ce73feb18d218a2e1feef7c7bc8e77d10148233aacc9c7083847a231'),
    ('v5',v5,'aea317d799e17c788e55aaafeaff98b4e1934ed248431e7ec1e475f603d14ca0')]:
    assert hashlib.sha256(raw).hexdigest()==h
    l=raw.decode().splitlines()
    logs[arm]={tag:[s for s in l if s.startswith(tag+' ')]for tag in ('STATE','LOAD','CONTACT','BITS')}
    assert len(logs[arm]['STATE'])==len(logs[arm]['LOAD'])==500

def compare(arm,tag):
    a=logs['candidate'][tag]
    b=logs[arm][tag]
    return next((i for i,(x,y) in enumerate(zip(a,b))if x!=y),None if len(a)==len(b) else min(len(a),len(b)))
assert [compare('stock',t) for t in logs['stock']]==[135,135,0,196]
assert [compare('v5',t) for t in logs['v5']]==[250,250,None,None]
assert logs['candidate']['BITS'][196].startswith('BITS 135 ')
assert logs['stock']['CONTACT'][0].startswith('CONTACT frame=135 ')
assert len(logs['v5']['CONTACT'])==104 and len(logs['v5']['BITS'])==224
bits=[l.split() for l in logs['candidate']['BITS']]
bodies=('plate','left','right')
vs={n:[floats(b[6:])for b in bits if b[2:4]==[n,'vertex']]for n in bodies}
assert all(len(v)==8 for v in vs.values())
poses={(b[2],int(b[1])):floats(b[4:]) for b in bits if b[3]=='pose'}

def get(arm,i):
    s=json.loads(logs[arm]['STATE'][i][6:])
    l=tuple(map(float,logs[arm]['LOAD'][i].split()[1:]))
    assert i==s['frame']==l[0]
    p=tuple(s['position'])+l[5:]
    jaws=[(-s['q'][k],)+poses[n,-1][1:7] for k,n in enumerate(bodies[1:])]
    if i in range(99,142):
        actual=[floats(t.split()[4:])[:7] for n in bodies for t in logs[arm]['BITS'] if t.startswith(f'BITS {i} {n} pose ')]
        assert len(actual)==3 and max(math.dist(q,r)for q,r in zip([p]+jaws,actual))<2.e-8
        p,*jaws=actual
    return s,l,p,jaws

def clipped(face):
    # Project an inner jaw rectangle into plate XY and clip to the actual finite plate.
    x,y=[sum(v[k] for v in face)/4 for k in range(2)]
    poly=sorted(face,key=lambda v:math.atan2(v[1]-y,v[0]-x))
    for k in (0,1):
        for sign in (1,-1):
            bound=max(sign*v[k] for v in vs['plate'])
            prev=poly
            poly=[]
            for a,b in zip(prev,prev[1:]+prev[:1]):
                da,db=[bound-sign*v[k] for v in (a,b)]
                if da>=0:poly.append(a)
                if (da>=0)!=(db>=0):
                    poly.append(tuple(u+da/(da-db)*(v-u) for u,v in zip(a,b)))
    return poly

def measure(arm,j):
    s,l,p,jaws=get(arm,j-1)
    out,load,after,opened=get(arm,j)
    r=dict(arm=arm,frame=j,reported_um=out['minSeparation']*1e6,count_posX=int(load[3]),count_negX=int(load[4]),
           sum_Ns=load[1],in_vx=s['velocity'][0],out_vx=out['velocity'][0],in_spin=s['angularSpeed'],out_spin=out['angularSpeed'])
    for phase,plate,fingers in [('in',p,jaws),('out',after,opened)]:
        for n,q,sign in zip(bodies[1:],fingers,(1,-1)):
            # Plate local Z is its thickness axis. Its two supporting planes
            # face the left (+Z local) and right (-Z local) jaws respectively.
            key=phase+'_'+n
            sat=spacing(plate,q,vs['plate'],vs[n])[0]*1000
            ax=axes(plate)
            local=[tuple(dot(sub(v,plate),u) for u in ax) for v in points(q,vs[n])]
            zlo,zhi=sorted(set(v[2]for v in vs['plate']))
            near,far=(zhi,zlo)if sign==1 else (zlo,zhi)
            z=min(local,key=lambda v:sign*v[2])[2]
            d=sign*(z-near)*1e6
            face=clipped([v for v,av in zip(local,vs[n]) if av[0]==0])
            exact=bool(face) and abs(min(sign*(v[2]-near)*1e6 for v in face)-d)<1e-6
            r[key+'_gap_um']=sat
            r[key+'_plate_axis_um']=d
            r[key+'_on_face']=int(exact)
            if sat>0:
                assert exact and abs(sat-d)<1.e-6,(arm,j,key,sat,d,exact)
            if phase=='in':
                depths=[sign*(far-v[2])*1e6 for v in face]
                r[n+'_other_min_um']=min(depths)
                r[n+'_other_max_um']=max(depths)
    if j==135:
        # CONTACT local coordinates use the post-call transform.
        # Convert back to world to locate each point against the incoming plate.
        xs=[]
        for line in logs[arm]['CONTACT']:
            if line.startswith('CONTACT frame=135 '):
                local=tuple(map(float,line.split('local=(')[1].split(')')[0].split(',')))
                xs.append(points(after,[local])[0][0]*1e6)
        assert len(xs)==out['contacts']
        assert all(abs(abs(x)-5000)<.03 for x in xs)
    else:xs=[]
    r['negative_x_points']=sum(x<0 for x in xs) if xs else ''
    r['positive_x_points']=sum(x>0 for x in xs) if xs else ''
    return r

for i in range(99,142):
    for arm in logs:get(arm,i)
rows=[measure(a,j)for j in (135,250)for a in logs if j!=250 or a!='stock']
assert rows[0]['positive_x_points']==5 and rows[1]['positive_x_points']==rows[1]['negative_x_points']==4
assert rows[3]['left_other_min_um'] < rows[3]['reported_um'] < rows[3]['left_other_max_um']
assert rows[3]['reported_um'] < rows[3]['right_other_min_um']
assert all(l['in_vx']==l['in_spin']==0 for l in rows)
with (home/'witness.csv').open('w',newline='')as f:
    w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for r in rows:print(r)
