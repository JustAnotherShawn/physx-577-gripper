"""Decode the original body bits independently of the contact report. No SDK required."""
from pathlib import Path
import hashlib,struct,json,itertools,math,re,csv,sys
from collections import defaultdict
here=Path(__file__).resolve().parent
bodies=('plate','link7','link8')
names=['Rest L','Rest R','Short → long','Long → short','Rest LR','299 µm','301 µm','Slide','COM out, edge in','COM in, edge out','Strike L','Strike R','Leave L, hit R','Clear, still','Yaw +1°','Yaw −1°','2 µm in','2 µm clear','Oblique','Spin into contact']
clear={10,11,12,13,17,18,19}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(f,data):
    with f.open('w',newline='') as a:
        w=csv.DictWriter(a,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
def unpack(words):return struct.unpack('>'+str(len(words))+'f',bytes.fromhex(''.join(words)))
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def sub(a,b):return a[0]-b[0],a[1]-b[1],a[2]-b[2]
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def axes(p):
    n=math.hypot(*p[3:7]);assert abs(n-1)<.001
    x,y,z,w=[v/n for v in p[3:7]]
    return ((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),(2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),(2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
def shape(v):
    levels=[sorted(set(axis)) for axis in zip(*v)]
    assert set(v)==set(itertools.product(*levels)) and all(len(a)==2 for a in levels)
    return tuple((a+b)/2 for a,b in levels),tuple((b-a)/2 for a,b in levels)
def world(p,ax,r):return tuple(x+dot(col,r) for x,col in zip(p,zip(*ax)))
def gap(A,B):
    # OBB support-radius formulation, complete 15-axis family.
    a,p,h=A;b,q,k=B
    delta=sub(p,q);best=-1
    for axis in (*a,*b,*(cross(x,y) for x in a for y in b)):
        length=math.hypot(*axis)
        if length<1e-12:continue
        d=abs(dot(delta,axis))-sum(r*abs(dot(u,axis)) for r,u in zip(h,a))-sum(r*abs(dot(u,axis)) for r,u in zip(k,b))
        best=max(best,d/length)
    return 1000*best
def state(st,shapes,m):
    boxes=[];kinetic=[];centres=[]
    for name in bodies:
        p=st[name];mass=m[name];u=axes(p)
        assert mass[7:]==(0.,0.,0.,1.)
        center=world(p,u,mass[4:7]);centres.append(center)
        boxes.append((u,world(p,u,shapes[name][0]),shapes[name][1]))
        kinetic.append(.5*(mass[0]*dot(p[7:10],p[7:10])+sum(i*dot(ax,p[10:])**2 for i,ax in zip(mass[1:4],u))))
    return kinetic,centres,[gap(boxes[0],x) for x in boxes[1:]]
