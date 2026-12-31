from decode import *
from collections import defaultdict
from math import fsum,hypot,sqrt
Z=(0.,0.,0.)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,c):return tuple(c*x for x in a)
def dot(a,b):return fsum(x*y for x,y in zip(a,b))
def cross(a,b):return tuple(a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3]for i in range(3))
def mag(v):return hypot(*v)
def unit(v):return mul(v,1/mag(v))
def vec(row,name):return tuple(row[name+'.'+c]for c in 'xyz')
def col(row,name):return tuple(row[name+'.'+c]for c in 'xyz')
def axes(pose):
    x,y,z,w=unit(pose[3:7])
    return ((1-2*y*y-2*z*z,2*(x*y+w*z),2*(x*z-w*y)),(2*(x*y-z*w),1-2*x*x-2*z*z,2*(y*z+w*x)),(2*(x*z+y*w),2*(y*z-w*x),1-2*x*x-2*y*y))
def rot(E,x):return tuple(dot(row,x) for row in zip(*E))
def T(E,I,v,power):return rot(E,[q**power*dot(axis,v)for axis,q in zip(E,I)])
def body_inputs(trace):
    bodies={};masses={}
    for l in hrows(trace['host'],'BITS'):
        _,n,body,attr,*raw=l.split()
        if attr=='pose':bodies[body,int(n)]=decode(raw)
        if attr=='mass':masses[body]=decode(raw)
    return bodies,masses
def patches(trace,frame):
    g=trace['groups'][frame]
    rows=trace['rows']
    M=trace['markers']
    start=g['firstOrdinal']-1
    unit=g['unit']
    prep={(v['normal.x'],v['j']):v for v in [rows[j] for j in range(start,start+4)]}
    for k in range(65):
        st=start+4+k*len(unit)
        for offset,c in enumerate(unit):
            if c!='A':continue
            begin=st+offset;end=st+unit.index('V',offset)
            patch=defaultdict(list)
            for i in range(begin,end+1):patch[M[i]].append(rows[i])
            A=patch['A'][0];V=patch['V'][0];ns=patch['N'];rs=patch['R'];fs=patch['F']
            assert [f['i']for f in fs]==[0.,2.] and A['totalFrictionConstr']==4 and A['ref1']==1
            assert len(ns)==len(rs)==A['numNormalConstr']
            assert all(x['normal.x']==A['normal.x'] for group in patch.values() for x in group)
            assert all(r['i']==n['i'] for r,n in zip(rs,ns))
            yield k+1,'left' if A['normal.x']<0 else 'right',A,V,ns,rs,fs,[prep[n['normal.x'],n['i']]for n in ns],begin+1,end+1
def tangent(n,v):
    t0=sub(v,mul(n,dot(n,v)))
    if dot(t0,t0)<=.0001:t0=(0.,-n[2],n[1]) if abs(n[0])<.70710678 else (-n[1],n[0],0.)
    t0=unit(t0)
    return t0,cross(n,t0)
def energy(v,u,m):return .5*m*dot(v,v)+.5*dot(u,u)

