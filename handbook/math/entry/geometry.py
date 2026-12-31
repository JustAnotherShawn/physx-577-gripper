"""Use the printed binary32 poses and cooked vertices to bound distance or measure overlap."""
from itertools import product
from pathlib import Path
import math,struct
def floats(numbers):
    return tuple(struct.unpack('>f',bytes.fromhex(z))[0] for z in numbers)
from analyse import here,dump
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def unit(v):return tuple(x/math.hypot(*v) for x in v)
def cross(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
def axes(p):
    x,y,z,w=unit(p[3:7])
    return ((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),
            (2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),
            (2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
def points(p,vs):
    ax=list(zip(*axes(p)))
    return [tuple(a+dot(row,v) for a,row in zip(p,ax)) for v in vs]
def gap(a,b,axis):
    u=[dot(v,axis) for v in a];v=[dot(w,axis) for w in b]
    return max(min(v)-max(u),min(u)-max(v))
def spacing(p,q,vs,ws):
    a=points(p,vs);b=points(q,ws)
    ax=axes(p);bx=axes(q)
    dirs=[*ax,*bx,*[cross(x,y) for x,y in product(ax,bx)]]
    # Complete family of separating axes for two boxes.
    sat=max(gap(a,b,unit(d)) for d in dirs if math.hypot(*d)>1e-12)
    if sat<=0:return (sat*1000,sat*1000)
    # The closest vertex pair may only give an upper bound. Its support planes bound from below.
    x,y=min(product(a,b),key=lambda xy:math.dist(*xy))
    lo=max(sat,gap(a,b,unit(sub(x,y))))
    hi=math.dist(x,y)
    assert hi>=lo-1e-11
    return (1000*lo,1000*hi)
