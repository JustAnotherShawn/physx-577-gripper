"""Audit the plus-X corner trajectories. Assisted by Codex."""
import csv, json, math, re, sys
from collections import defaultdict
from itertools import product, groupby
from stage import base, verify, key, tags
if not __debug__: raise RuntimeError('Run without -O to enable verification')
sys.dont_write_bytecode = True
hashes=verify()
sys.path.insert(0,str(base/'inputs/pc'))
from geometry import axes, cross, dot, sub, unit, points, spacing
from sweep import compare, load, proj, mul, summ
from analyse import rows

def write(name, data):
    with (base/name).open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        for row in data:
            w.writerow({k:format(s,'.12g') if isinstance(s,float) else s for k,s in row.items()})

def norm(v): return math.hypot(*v)
def absmax(v): return max(map(abs,v))
def corner(vertices):
    h=tuple(max(x) for x in zip(*vertices))
    assert set(vertices)==set(product(*[(-x,x) for x in h]))
    return h
def sat(a,b,A,B):
    # Exact box axis family, using centre projections and oriented support radii.
    x,y=axes(a),axes(b)
    dirs=[('plate'+i,u) for i,u in zip('XYZ',x)]+[('tip'+i,u) for i,u in zip('XYZ',y)]
    dirs += [('edge'+i+j,cross(u,v)) for i,u in zip('XYZ',x) for j,v in zip('XYZ',y)]
    def radius(h,ax,n):return sum(t*abs(dot(e,n)) for e,t in zip(ax,h))
    def gap(n):return (abs(dot(n,sub(b[:3],a[:3])))-radius(A,x,n)-radius(B,y,n))*1e6
    return max((gap(unit(d)),name) for name,d in dirs if norm(d)>1e-12)

def details(path):
    state={}; contact=defaultdict(list)
    for line in path.read_text().splitlines():
        if line.startswith('STATE '):
            row=json.loads(line[6:])
            assert row['frame'] not in state
            state[row['frame']]=row
        if line.startswith('CONTACT '):
            f=int(line.split()[1].split('=')[1])
            def vec(k): return tuple(float(x) for x in re.search(k+r'=\((.*?)\)',line)[1].split(','))
            contact[f].append((float(line.split()[4].split('=')[1]),unit(vec('normal')),vec('impulse')))
    assert set(state)==set(range(500)) and set(contact)==set(range(261))
    for f,item in state.items():
        assert abs(item['t']-(f+1)*.00025)<1e-7 and item['contacts']>0
        if f<=260:
            assert item['contacts']==len(contact[f])
            assert min(x[0] for x in contact[f])==item['minSeparation']
    return state,contact

def kinetic(q,m):
    rot=proj(q[10:13],axes(q))
    return 5e5*m[0]*norm(q[7:10])**2,5e5*sum(i*w*w for i,w in zip(m[1:4],rot))
def qdot(p,q): return min(1.,dot(unit(p[3:7]),unit(q[3:7])))
def local(p,x): return proj(sub(x,p[:3]),axes(p))
def displacement(a,b,f,g):
    return mul(sub(local(a[f-1],b[f-1][:3]),local(a[g-1],b[g-1][:3])),1e6)
def axis(a,b):return proj(axes(b)[1],axes(a))

def transport(a,b,A,B,f,k):
    # Infer the active witness in tip coordinates from a fresh Y-face projection.
    pa,pb=a[k-1],b[k-1]
    x,_,z=local(pb,points(pa,[A])[0])
    assert abs(x)<=B[0] and abs(z)<=B[2]
    n0=axis(pa,pb)
    pa,pb=a[f-1],b[f-1]
    n=axis(pa,pb)
    d=mul(sub(local(pa,points(pb,[(x,-B[1],z)])[0]),A),1e6)
    old=dot(d,n0)
    tangent=sub(d,mul(n0,old))
    cosine=min(1.,dot(n,n0))
    return dict(cached_gap_um=old,lateral_um=norm(tangent),tilt_mrad=1e3*math.acos(cosine),
                lateral_term_um=dot(tangent,n),axial_term_um=old*(cosine-1),current_gap_um=dot(n,d))

result=rows(base/'inputs/measurements/impact.csv')
archived={r['variant']:r for r in result if r['case']==key}
assert set(archived)==set(tags)
history=[]; events=[]; summary=[]; grouped={}; byfamily={}
for tag in tags:
    rel=f'pc/{tag}/impact/{key}-1.log'
    path=base/'inputs'/rel
    out=compare(tag,dict(case=key,us=250,frictionless=0))
    assert set(archived[tag])==set(out)
    for col,val in out.items():
        expected=archived[tag][col]
        if isinstance(val,str): assert val==expected
        else: assert math.isclose(val,float(expected),rel_tol=1e-10,abs_tol=1e-10),(tag,col,val,expected)
    state,contact=details(path)
    a,b,vs,ws,m,_=load(path)
    A,B=corner(vs),corner(ws)
    assert len(a)==len(b)==501 and sorted(a)==sorted(b)==list(range(-1,500))
    margin=min(.25*min(*A,*B),.05)*1e6
    thresholds=[margin*x for x in (.5,.125,.25,.375,.375)]
    family=grouped.setdefault(hashes[rel], 'v5' if hashes[rel]==hashes[f'pc/v5/impact/{key}-1.log'] else tag)
    if family not in byfamily:
        satg={f:sat(a[f],b[f],A,B) for f in range(-1,500)}
        for f,(g,name) in satg.items():
            check=spacing(a[f],b[f],vs,ws)[0]*1000
            assert abs(g-check)<1e-8 if g<0 else check>=g-1e-8
            if f>=110: assert name=='tipY'
        assert all(contact[f][0][1]==contact[111][0][1] for f in range(111,169))
        assert math.dist(contact[111][0][1],contact[110][0][1])>.01
        assert all(x[0]>0 and not norm(x[2]) for f in range(111,261) for x in contact[f][1:])
        traj=[]
        # Test direct threshold predictions, never use measured impulses to set thresholds.
        anchor=111
        for f in range(500):
            pa,pb=a[f-1],b[f-1]
            ja=mul(sub(a[f][7:10],pa[7:10]),m['plate'][0]*1e6)
            jb=mul(sub(b[f][7:10],pb[7:10]),m['tip'][0]*1e6)
            ka,ra=kinetic(a[f],m['plate']); kb,rb=kinetic(b[f],m['tip'])
            K=ka+ra+kb+rb
            item=state[f]
            d=contact.get(f,[])
            sep=item['minSeparation']*1e6
            normal=unit(d[0][1]) if d else None
            row=dict(family=family,frame=f,end_ms=(f+1)*.25,count=item['contacts'],printed=len(d),
                     printed_nonzero=sum(norm(x[2])>0 for x in d) if d else '',
                     printed_total_uNs=sum(norm(x[2])*1e6 for x in d) if d else '',
                     printed_normal_step=math.dist(normal,contact[f-1][0][1]) if d and f else '',
                     sep_um=sep,pre_SAT_um=satg[f-1][0],post_SAT_um=satg[f][0],axis=satg[f][1],
                     sep_minus_pre_SAT_um=sep-satg[f-1][0],uNs=norm(jb),tip_Jx_uNs=jb[0],tip_Jy_uNs=jb[1],
                     tip_Jz_uNs=jb[2],plate_uNs=norm(ja),momentum_residual_uNs=norm(summ(ja,jb)),
                     report_axis_J_uNs=dot(jb,normal) if d else '',
                     report_tangent_J_uNs=norm(cross(jb,normal)) if d else '',
                     current_Y_J_uNs=dot(jb,axes(pb)[1]),current_tangent_J_uNs=norm(cross(jb,axes(pb)[1])),
                     tip_mm_s=norm(b[f][7:10])*1e3,plate_mm_s=norm(a[f][7:10])*1e3,
                     tip_rad_s=norm(b[f][10:13]),plate_rad_s=norm(a[f][10:13]),
                     tip_domega_rad_s=norm(sub(b[f][10:13],pb[10:13])),plate_domega_rad_s=norm(sub(a[f][10:13],pa[10:13])),
                     tip_translation_uJ=kb,tip_rotation_uJ=rb,plate_translation_uJ=ka,plate_rotation_uJ=ra,
                     energy_uJ=K,dK_nJ=(K-(traj[-1]['energy_uJ'] if traj else out['energy_initial_uJ']))*1000)
            if f>=111:
                k=anchor
                threshold=thresholds[state[k]['contacts']]
                drift=displacement(a,b,f,k)
                qa,qb=qdot(pa,a[k-1]),qdot(pb,b[k-1])
                travel=max(norm(A)*math.acos(qa),norm(B)*math.acos(qb))*1e6
                trans=absmax(drift)>threshold
                rot=min(qa,qb)<.9999 or travel>threshold
                observed=f>=120 and norm(jb)>.02
                t=transport(a,b,A,B,f,k)
                assert abs(t['current_gap_um']-satg[f-1][0])<1e-8
                assert abs(t['current_gap_um']-t['cached_gap_um']-t['lateral_term_um']-t['axial_term_um'])<1e-8
                row.update(base=k,threshold_um=threshold,delta_x_um=drift[0],delta_y_um=drift[1],delta_z_um=drift[2],
                           delta_max_um=absmax(drift),from111_um=absmax(displacement(a,b,f,111)),
                           quat_dot_min=min(qa,qb),radius_halfangle_um=travel,
                           **t,sep_minus_cached_um=sep-t['cached_gap_um'],translation_due=int(trans),
                           rotation_due=int(rot),impulse_outlier=int(observed))
                if trans or rot: anchor=f
                if observed or trans or rot:
                    events.append(dict(family=family,frame=f,base=k,count_before=state[f-1]['contacts'],count=item['contacts'],
                                       threshold_um=threshold,last_um=absmax(displacement(a,b,f-1,k)),now_um=absmax(drift),
                                       radius_halfangle_um=travel,translation_due=int(trans),rotation_due=int(rot),outlier=int(observed),
                                       last_sep_um=traj[-1]['sep_um'],sep_um=sep,**t,post_SAT_um=satg[f][0],
                                       uNs=norm(jb),tip_domega_rad_s=row['tip_domega_rad_s'],dK_nJ=row['dK_nJ']))
            traj.append(row)
        assert all(t['uNs']==0 for t in traj[:118])
        assert max(t['dK_nJ'] for t in traj)<=1e-7
        assert max(t['momentum_residual_uNs'] for t in traj)<.00054
        assert all(t['printed_nonzero']<=1 for t in traj[:261])
        # Use the same held witness sequence for both histories, including at
        # 497 where control departs from the clock. No feedback from outliers.
        history.extend(traj)
        byfamily[family]=traj
    traj=byfamily[family]
    spans=' '.join(f'{g[0]["frame"]}-{g[-1]["frame"]}x{c}' for c,seq in groupby(traj,key=lambda r:r['count']) for g in [list(seq)])
    predicted=[t['frame'] for t in traj[111:] if t['translation_due'] or t['rotation_due']]
    observed=[t['frame'] for t in traj[120:] if t['impulse_outlier']]
    stop=next((f for f in observed if f not in predicted),500)
    residual=max(abs(t['sep_minus_cached_um']) for t in traj[111:stop] if t['frame'] not in predicted)
    assert abs(residual)<.030
    peak60=min(traj[:240],key=lambda t:t['post_SAT_um'])
    peak125=min(traj,key=lambda t:t['post_SAT_um'])
    assert abs(-peak60['post_SAT_um']-out['peak_overlap_60ms_um'])<1e-8
    summary.append(dict(variant=tag,family=family,log_sha256=hashes[rel],count_runs=spans,
                        first_impulse=out['first_impulse_frame'],initial_TOI_ms=out['initial_TOI_ms'],
                        J118_uNs=traj[118]['uNs'],Jn118_uNs=out['first_normal_impulse_uNs'],J119_uNs=traj[119]['uNs'],
                        cross1=next(t['frame'] for t in traj[111:] if t['from111_um']>thresholds[1]),
                        cross4=next(t['frame'] for t in traj[111:] if t['from111_um']>thresholds[4]),
                        predicted=' '.join(map(str,predicted)),observed=' '.join(map(str,observed)),
                        peak60_frame=peak60['frame'],peak60_um=-peak60['post_SAT_um'],
                        peak125_frame=peak125['frame'],peak125_um=-peak125['post_SAT_um'],
                        max_retained_err_um=residual,peak_momentum_residual_uNs=max(t['momentum_residual_uNs'] for t in traj),
                        max_regular_J_uNs=max(t['uNs'] for t in traj[120:] if not t['impulse_outlier']),
                        energy_initial_uJ=out['energy_initial_uJ'],energy_60ms_uJ=traj[239]['energy_uJ'],
                        energy_125ms_uJ=traj[-1]['energy_uJ']))
assert len(grouped)==2 and len(history)==1000
write('summary.csv',summary)
write('events.csv',events)
fullcolumns=list(history[-1])
write('frames.csv',[{c:r.get(c,'') for c in fullcolumns} for r in history])
print('Verified archived impact rows for all seven tags, two distinct full histories')
