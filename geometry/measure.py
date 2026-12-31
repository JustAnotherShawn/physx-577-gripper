"""Geometry and dynamics on shared recorded intervals. Assisted by Codex"""
from proof import *
import math
from analyse import read,dump
from sweep import load,spacing,proj,axes,sub,dot,collision
def signature(p):
 x=p.read_text(encoding='utf-8-sig').splitlines()
 return [l for l in x if l.startswith(('GPU ','MASS ','SHAPE ','JOINTS ','MATERIAL ','IMPACT ','BITS -1 '))]
def seqdiff(a,b):
 assert len(a)==len(b)
 return next((j for j,(x,y)in enumerate(zip(a,b)) if x!=y),-1)
def impact(p,case,entry,ref):
 a,b,v,w,m,hits=load(p);ticks=range(500);dt=int(case['us'])
 assert len(a)==len(b)==501 and all(q[4:]==(0.,0.,0.,0.,0.,0.,1.)for q in m.values())
 assert all(math.isfinite(x) for q in [a,b]for row in q.values()for x in row)
 assert min(hits)==next(i for i in ticks if math.hypot(*a[i][7:10])>1e-8)
 for j in (-1,min(hits)-1):
    assert max(math.hypot(*z[j][10:13])for z in (a,b))<1e-6
 def energy(p,m):
    omega=proj(p[10:13],axes(p))
    return (m[0]*dot(p[7:10],p[7:10])+sum(x*x*y for x,y in zip(omega,m[1:4])))*5e5
 def E(j):return energy(a[j],m['plate'])+energy(b[j],m['tip'])
 def impulse(t,mm,j):return [1e6*mm[0]*u for u in sub(t[j][7:10],t[j-1][7:10])]
 def delta(j):return [sum(pair)for pair in zip(impulse(a,m['plate'],j),impulse(b,m['tip'],j))]
 def getgap(i):return 1000*spacing(a[i],b[i],v,w)[0]
 sat=[getgap(i)for i in ticks];start=getgap(-1);f=min(hits);n=60000//dt
 assert n<=500 and n*dt==60000
 total=[(m['plate'][0]*x+m['tip'][0]*y)*1e6 for x,y in zip(a[-1][7:10],b[-1][7:10])]
 def resid(j):return math.dist(total,[(m['plate'][0]*x+m['tip'][0]*y)*1e6 for x,y in zip(a[j][7:10],b[j][7:10])])
 entryTOI=1e6*collision(a[f-1],b[f-1],v,w)[0]
 normal=hits[f][1]
 entry.update(dt_us=dt,contact=f,arrival_us_in_step=entryTOI,first_Jn_uNs=abs(dot(normal,impulse(b,m['tip'],f))),
     peak_60_um=max(0.,-min(sat[:n])),peak_um=max(0.,-min(sat)),peak_step=sat.index(min(sat)),
     overlap_area_um_ms=sum(max(0.,-g)*dt/1000 for g in sat),end_sat_um=sat[-1],
     first_pose_diff=next((i for i in ticks if (a[i],b[i])!=(ref[0][i],ref[1][i])),-1),
     before_uJ=E(-1),at_32ms_uJ=E(32000//dt-1),end_uJ=E(499),max_delta_K_uJ=max(E(i)-E(i-1)for i in ticks),
     peak_step_residual_uNs=max(math.hypot(*delta(i)) for i in ticks),peak_residual_uNs=max(resid(i)for i in ticks),
     tip_spin_rad_s=math.hypot(*b[499][10:13]),tip_speed_mm_s=1000*math.hypot(*b[499][7:10]))
 detail=[]
 for i in ticks:
    detail.append(dict(variant=entry['variant'],case=case['case'],frame=i,ms=(i+1)*dt/1000,entry_sat_um=start if not i else sat[i-1],
       exit_sat_um=sat[i],tip_J_uNs=math.hypot(*impulse(b,m['tip'],i)),plate_J_uNs=math.hypot(*impulse(a,m['plate'],i)),
       momentum_residual_uNs=math.hypot(*delta(i)),K_uJ=E(i),delta_K_uJ=E(i)-E(i-1),different_pose=int((a[i],b[i])!=(ref[0][i],ref[1][i]))))
 return detail
def measure(suites,dest):
 out=[];details=[];grip=[]
 for g in suites:
    d=home/'streams'/g;base=home/'stock'/g
    check(g,d,base)
    if g not in ('impact','gripper'):continue
    isimp=g=='impact'
    for k in targets(g):
        case=find(base,k,'matrix.csv');p0=log(base,k)
        refsummary,refstates=read(p0,case,isimp)
        if isimp:ref=load(p0)
        for name,root in [('stock',base),('planar046',d)]:
            p=log(root,k);assert signature(p)==signature(p0)
            s,r=read(p,case,isimp)
            item=dict(variant=name,case=k,first_state_diff=seqdiff(r,refstates),
             state_equal=int(s['state_sha256']==refsummary['state_sha256']),contact_equal=int(s['contact_sha256']==refsummary['contact_sha256']),
             full_stream_equal=int(p.read_bytes()==p0.read_bytes()))
            if isimp:
                frame=impact(p,case,item,ref)
                for i,line in enumerate(frame):
                    line.update(count=r[i]['contacts'],report_um=1e6*r[i]['minSeparation'] if r[i]['contacts'] else '')
                details.extend(frame);out.append(item)
                print(k,name,item['full_stream_equal'],item['first_pose_diff'],item['contact'],*[round(item[q],6)for q in ['peak_60_um','peak_um','peak_residual_uNs','end_uJ']])
            else:
                item.update(s);grip.append(item)
                print(k,name,item['first_state_diff'],item['contact_equal'],item['full_stream_equal'],*[s[q] for q in ('first_points','first_sep_mm','min_sep_mm','peak_drift_mm','last_report','abs_gap_error_mm')])
 for filename,table in [('impacts.csv',out),('frames.csv',details),('grips.csv',grip)]:
    if table:dump(dest/filename,table)
if __name__=='__main__':
 verify_build(home/'build.json')
 measure(sorted(p.name for p in (home/'streams').iterdir()if p.is_dir()),home)
