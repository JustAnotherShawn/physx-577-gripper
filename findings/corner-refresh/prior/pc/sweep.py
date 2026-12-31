"""Closed-form swept box impact and common-time pose checks using the raw BITS output."""
from geometry import axes,cross,dot,unit,points,sub,floats,spacing
from analyse import rows,here,dump

import tempfile,math,re
from pathlib import Path

def mul(x,k):return tuple(a*k for a in x)
def proj(v,ax):return tuple(dot(v,n) for n in ax)
def summ(x,y):return tuple(a+b for a,b in zip(x,y))
def collision(a,b,vs,ws):
    # Both boxes have zero initial spin, so for constant translation this is the exact sweep.
    p,q=points(a,vs),points(b,ws)
    A=axes(a);B=axes(b)
    dirs=[('plate'+s,n) for s,n in zip('XYZ',A)]+[('tip'+s,n) for s,n in zip('XYZ',B)]
    dirs+=[('edge'+s+t,cross(x,y)) for s,x in zip('XYZ',A) for t,y in zip('XYZ',B)]
    rel=sub(b[7:10],a[7:10]);times=[]
    for label,n in dirs:
        if math.hypot(*n)<1e-12:continue
        n=unit(n)
        if dot(n,rel)>0:n=mul(n,-1)
        if abs(dot(n,rel))<1e-11:continue
        gap=min(dot(x,n) for x in q)-max(dot(x,n) for x in p)
        times.append((gap/-dot(n,rel),label,n,gap))
    times.sort(reverse=True)
    dt,name,N,g=times[0]
    return dt,name,N,g,(dt-times[1][0])*1e6
def load(p):
    a={};b={};vs=[];ws=[];m={};hits={}
    for l in p.read_text().splitlines():
        d=l.split()
        if d[0]=='BITS':
            if d[3]=='vertex':(vs if d[2]=='plate' else ws).append(floats(d[6:]))
            if d[3]=='pose':(a if d[2]=='plate' else b)[int(d[1])]=floats(d[4:])
            if d[3]=='mass':m[d[2]]=floats(d[4:])
        if d[0]=='CONTACT':
            f=int(d[1].split('=')[1])
            def vec(k):return tuple(map(float,re.search(k+r'=\((.*?)\)',l)[1].split(',')))
            j=math.hypot(*vec('impulse'))
            if j>0 and (f not in hits or hits[f][0]<j):hits[f]=(j,unit(vec('normal')),float(d[4].split('=')[1]))
    assert len(vs)==len(ws)==8 and len(a)==len(b)==501 and hits,p
    return a,b,vs,ws,m,hits
def compare(v,r):
    key=r['case'];dt=float(r['us'])*1e-6
    p=here/v/'impact'/(key+'-1.log')
    a,b,vs,ws,m,hits=load(p)
    assert all(math.isfinite(s) for pos in [a,b] for xx in pos.values() for s in xx)
    assert all(x[4:]==(0.,0.,0.,0.,0.,0.,1.) for x in m.values())
    meta=[l.split() for l in p.read_text().splitlines() if l.startswith('MATERIAL ')]
    assert len(meta)==2
    for line in meta:
        m0={k:float(val) for k,val in (tok.split('=') for tok in line[2:])}
        assert m0['linear']==m0['rest']==0
        expected=0. if int(r['frictionless']) else .5
        assert m0['stat']==m0['dyn']==expected and abs(m0['angular']-expected*.1)<1e-7
    k=min(hits);j,n,sep=hits[k]
    moving=next(i for i in range(500) if math.hypot(*a[i][7:10])>1e-8)
    assert k==moving,(v,key,k,moving)
    aa,bb=a[k-1],b[k-1]
    assert max(math.hypot(*x[10:13]) for x in (aa,bb))<1e-6,(key,v)
    t0,face0,n0,g0,lead0=collision(a[-1],b[-1],vs,ws)
    t,face,N,g,lead=collision(aa,bb,vs,ws)
    V=sub(bb[7:10],aa[7:10])
    ct=sep/abs(dot(n,V))
    angle=math.degrees(math.acos(min(1.,max(-1.,abs(dot(N,n))))))
    # Match all runs over 60 ms, inclusive. Use 32 ms for direct velocity comparison.
    horizon=round(.060/dt)
    assert abs(horizon*dt-.060)<1e-7
    gaps=[spacing(a[f],b[f],vs,ws)[0] for f in range(0,horizon)]
    fx=round(.032/dt)-1
    def energy(f):
        val=0.
        for pose,bod in [(a[f],m['plate']),(b[f],m['tip'])]:
            rot=proj(pose[10:13],axes(pose))
            val+=bod[0]*dot(pose[7:10],pose[7:10])+sum(i*w*w for i,w in zip(bod[1:4],rot))
        return 5e5*val
    # Only for dry flat-face collision. Zero friction, zero restitution and a single vertex on Z.
    model=''
    if key.startswith('dryFlat'):
        assert face=='plateZ'
        vertex=min(points(bb,ws),key=lambda pt:pt[2])
        touch=summ(vertex,mul(bb[7:10],t))
        K=0.
        for pose,mass in [(aa,m['plate']),(bb,m['tip'])]:
            r_world=sub(touch,summ(pose[:3],mul(pose[7:10],t)))
            kbody=proj(cross(r_world,N),axes(pose))
            K+=1./mass[0]+sum(x*x/h for x,h in zip(kbody,mass[1:4]))
        model=1e6*abs(dot(N,V))/K
    J=mul(sub(b[k][7:10],bb[7:10]),m['tip'][0])
    real=1e6*abs(dot(J,n))
    return dict(case=key,variant=v,dt_us=r['us'],first_impulse_frame=k,initial_TOI_ms=t0*1000,
        initial_axis=face0,initial_margin_us=lead0,entry_axis_from_pre_impulse_pose=face,entry_margin_us=lead,
        response_end_ms=(k+1)*int(r['us'])/1000,
        before_response_geometric_gap_um=spacing(aa,bb,vs,ws)[0]*1000,initial_gap_lower_mm=spacing(a[-1],b[-1],vs,ws)[0],
        initial_report_mm=min(float(l.split()[4].split('=')[1])*1000 for l in p.read_text().splitlines() if l.startswith('CONTACT frame=0 ')),
        axis_error_degrees=angle,support_gap_um=1e6*g,contact_sep_um=sep*1e6,
        sweep_us=t*1e6,linear_closure_us=ct*1e6,point_delay_us=(ct-t)*1e6,
        peak_overlap_60ms_um=max(0.,-1000*min(gaps)),tip_speed_32ms=math.hypot(*b[fx][7:10])*1000,
        spin_32ms=math.hypot(*b[fx][10:13]),energy_initial_uJ=energy(-1),energy_32ms_uJ=energy(fx),
        first_normal_impulse_uNs=real,dry_flat_model_uNs=model)
