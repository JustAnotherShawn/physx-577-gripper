"""Box paths at the plate's first right-jaw crossing. SI inputs, tables in mm and ms."""
from pathlib import Path
from collections import defaultdict
from geometry import points,floats,sub,axes,unit,cross,spacing,dot
from analyse import rows,dump
from itertools import product
from functools import lru_cache
import math,hashlib,json,sys,csv,re
here=Path(__file__).resolve().parent
def mul(v,s):return tuple(x*s for x in v)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def load_shapes(f):
    poses={};vs=defaultdict(list)
    for l in f.read_text().splitlines():
        if not l.startswith('BITS '):continue
        _,i,k,t,*args=l.split()
        if t=='pose':poses[k,int(i)]=floats(args)
        if t=='vertex':vs[k].append(floats(args[2:]))
        if t=='mass' and k=='plate':mass=floats(args)
        if t=='shape':
            assert args[:2]==['0','5'] and floats(args[4:18])==(0.,0.,0.,0.,0.,0.,1.,1.,1.,1.,0.,0.,0.,1.)
    assert len(vs)==3 and all(len(set(v))==8 and all(len(set(col))==2 for col in zip(*v)) for v in vs.values())
    for k in list(vs):
        if k=='plate':continue
        name='left' if poses[k,-1][0]<0 else 'right'
        if k!=name:
            vs[name]=vs.pop(k)
            for label,i in list(poses):
                if label==k:poses[name,i]=poses.pop((k,i))
    return poses,vs,mass
s,vs,m=load_shapes(here/'logs/original_10-1.log')
def adv(a,offset,dt):
    w=a[10:13];r=math.hypot(*w);x,y,z,t=a[3:7]
    if r==0:return add(a[:3],mul(a[7:10],dt))+a[3:7]
    u=mul(w,math.sin(r*dt*.5)/r);b=math.cos(r*dt*.5)
    vec=add(add(mul((x,y,z),b),mul(u,t)),cross(u,(x,y,z)))
    rot=vec+(b*t-dot(u,(x,y,z)),)
    return sub(add(points(a,[offset])[0],mul(a[7:10],dt)),points((0,0,0)+rot,[offset])[0])+rot
def pair(frame,dt,k='right'):
    return adv(s['plate',frame-1],m[4:7],dt*.001),adv(s[k,frame-1],(0,0,0),dt*.001)
def byside(p,q,k='right'):
    A=points(p,vs['plate']);B=points(q,vs[k])
    candidates=[*axes(p),*axes(q),*[cross(a,b) for a,b in product(axes(p),axes(q))]]
    ds=[]
    for j,c in enumerate(candidates):
        if math.hypot(*c)<1e-9:continue
        for sign in [-1,1]:
            u=mul(unit(c),sign)
            d=(min(dot(x,u) for x in A)-max(dot(x,u) for x in B))*1000
            ds.append((d,j,u))
    return [max(ds),*[max(row for row in ds if side*row[2][0]>0.) for side in (-1,1)]]
def interp(a,b,t,c):
    # Spherical interpolation about the COM at constant rotation rate.
    u=unit(a[3:7]);v=unit(b[3:7])
    if dot(u,v)<0:v=mul(v,-1.)
    theta=math.acos(min(1,dot(u,v)))
    combine=lambda x,y,f:add(mul(x,1-f),mul(y,f))
    q=unit(combine(u,v,t)) if theta<1e-7 else unit(add(mul(u,math.sin((1-t)*theta)),mul(v,math.sin(t*theta))))
    com=combine(points(a,[c])[0],points(b,[c])[0],t)
    return sub(com,points((0.,0.,0.)+q,[c])[0])+q
def mix(t):
    i=136 if t<=4 else 137
    f=(t-(i-136)*4.)/4.
    return tuple(interp(s[k,i],s[k,i+1],f,m[4:7] if k=='plate' else (0.,0.,0.)) for k in ('plate','right'))
def root(fn,a,b):
    lo=fn(a)
    assert lo*fn(b)<0
    for _ in range(41):
        t=(a+b)/2
        if fn(t)*lo>0:a=t
        else:b=t
    return (a+b)/2
def evaluate():
    paths=dict(poses=mix,forward137=lambda t:pair(137,t),back138=lambda t:pair(138,t-4),back139=lambda t:pair(139,t-8))
    events=[];snap=[];curve=[]
    for name,fn in paths.items():
        def evaluate_at(t):
            a,b,c=byside(*fn(t))
            return a[0],b[0],c[0]
        entry=root(lambda t:evaluate_at(t)[0],0.,3.)
        switch=root(lambda t:evaluate_at(t)[1]-evaluate_at(t)[2],4.,9.)
        events.append(dict(method=name,first_touch_ms=entry,switch_ms=switch,depth_at_switch_mm=-evaluate_at(switch)[0],slope_at_entry_m_s=(evaluate_at(entry+.0001)[0]-evaluate_at(entry-.0001)[0])/.0002,depth_4ms=-evaluate_at(4.)[0],depth_8ms=-evaluate_at(8.)[0]))
        for it in range(161):
            t=it/20
            g,nx,px=evaluate_at(t)
            assert abs(g-max(nx,px))<1e-7
            curve.append(dict(method=name,t_ms=t,shortest_signed_mm=g,negative_x_axis_mm=nx,positive_x_axis_mm=px))
    for i in [137,138,139]:
        a=byside(*pair(i,0.));b=byside(*pair(i,.0001));c=byside(*pair(i,-.0001))
        rate=[(u[0]-v[0])/.0002 for u,v in zip(b,c)]
        prev=(i-137)*4
        snap.append(dict(frame=i,t_ms=prev,original_gap_mm=a[0][0],entry_side_mm=a[1][0],through_side_mm=a[2][0],entry_side_rate_m_s=rate[1],through_side_rate_m_s=rate[2],linear_touch_ms=prev-a[1][0]/rate[1],nx=a[0][2][0],ny=a[0][2][1],nz=a[0][2][2]))
    assert snap[0]['original_gap_mm']>0 and snap[1]['nx']<0 and snap[2]['nx']>0
    assert .95<events[0]['first_touch_ms']<1. and 7.5<events[0]['switch_ms']<7.6
    # Independent derivative by transporting current measured angular and linear velocities.
    for j,r in enumerate(snap):
        p,q=pair(r['frame'],0.)
        assert abs(spacing(p,q,vs['plate'],vs['right'])[0]-r['original_gap_mm'])<1e-6
    return dict(paths=curve,estimates=events,snapshots=snap)
if __name__=='__main__':
    (here/'data').mkdir(exist_ok=True)
    for k,x in evaluate().items():dump(here/'data'/(k+'.csv'),x)
