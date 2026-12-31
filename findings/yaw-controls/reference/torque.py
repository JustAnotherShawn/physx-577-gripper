"""Reconstruct the pre-step velocity field at each reported world point.
Normals are printed towards the jaw. Locations are rounded in the post-step actor frame.
"""
from check import *
def add(a,b):return tuple(i+j for i,j in zip(a,b))
def masscenter(p,m):return world(p,axes(p),m[4:7])
def velocity(p,arm):return add(p[7:10],cross(p[10:],arm))
def angular(p,m):return tuple(sum(m[k+1]*u[j]*dot(u,p[10:]) for k,u in enumerate(axes(p))) for j in range(3))
