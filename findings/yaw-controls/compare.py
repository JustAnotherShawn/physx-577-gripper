"""Score the stationary +1 and −1 degree yaw challenge offline. Assisted by Codex."""
import argparse, csv, json, math, re, sys
from pathlib import Path
from stage import ref, here, modes, arms, log_name, folder, sha, verify
sys.dont_write_bytecode=True
verify()
sys.path.insert(0,str(ref))
from evaluate import decode, measure, axes, dot, cross, sub, world, bodies
from check import sequence, readcsv
from torque import masscenter, angular, velocity

expected_gpu={'stock':'f37d026a34006c33c2f8e4849fb69de01be1d1362cefb90295372f30b8ed56da',
              'v5':'6135865a199046f66eeff29dfe19cdec8ffe17685d03892eb572fcc2be997ea6'}
host='6ec4405fe00575140b10ed5bf0b295a367d62f9889f844dff17d8ec9e655ada7'
scene='edf175cd59bb7a0162f71a0a94acaa2545c2c7e63ef8c796183a73e0e2bb716d'  # Recorded digest. No USD file is distributed.
def ensure(test,message):
    if not test:raise ValueError(message)

def locate(path):
    p=Path(path)
    if p.is_file():return p
    ensure(p.is_dir(),f'Input missing {p.name}')
    direct=p/log_name
    if direct.is_file():return direct
    matches=list(p.rglob(log_name))
    ensure(len(matches)==1,f'Expected one {log_name}, found {len(matches)}. Specify the log directly.')
    return matches[0]

def module(path,expected=None):
    p=path.parent/'loaded-modules.csv'
    if not p.is_file():
        ensure(not expected,'Missing sibling loaded-modules.csv for requested GPU check')
        return 'unverified','','',''
    rows=[r for r in readcsv(p) if r['case']=='original_10']
    ensure(len(rows)==1,'Expected exactly one original_10 module record')
    r=rows[0]
    ensure(r['exit_code']=='0' and r['verified'].lower()=='true' and r['nvcuda_seen'].lower()=='true'
           and int(r['observations'])>0,'Unverified module or failed launch')
    ensure(r['gpu_enabled']==r['solver']=='1' and r['frame_count']=='500' and r['broadphase']=='4',
           'Unexpected GPU, solver, frame count or broadphase')
    ensure(r['exe_sha256']==host and r['scene_sha256']==scene,'Different executable or scene')
    loaded=r['loaded_file_sha256'].lower()
    ensure(re.fullmatch('[a-f0-9]{64}',loaded) and loaded==r['expected_sha256'].lower(),'Wrong loaded module')
    if expected:ensure(loaded==expected.lower(),'Loaded module differs from supplied digest')
    scene_path=p.parent/'original_10.usda'
    if scene_path.is_file():ensure(sha(scene_path)==scene,'Scene file differs from baseline')
    return 'pinned' if expected else 'record_only',loaded,r['exe_sha256'],r['scene_sha256']

def contact_motion(lines,pre,post,m):
    # Host emits local points in the post-step plate frame. Reconstruct entry
    # point velocities from pre-step centers, velocities and angular velocities.
    p,q=pre['plate'],post['plate']
    center=masscenter(p,m['plate'])
    delta=sub(angular(q,m['plate']),angular(p,m['plate']))[2]
    active=[];torques=[0.,0.]
    for text in lines:
        def vec(key):
            v=tuple(map(float,text.split(key+'=(')[1].split(')')[0].split(',')))
            ensure(len(v)==3 and all(map(math.isfinite,v)),'Malformed contact vector')
            return v
        normal,impulse=vec('normal'),vec('impulse')
        point=world(q,axes(q),vec('local'))
        ensure(math.isfinite(float(text.split('sep=')[1].split()[0])),'Invalid separation')
        if math.hypot(*impulse)<=1e-7:continue
        side=int(normal[0]>=0)
        name=bodies[side+1];jaw=pre[name]
        arm=sub(point,center)
        rel=sub(velocity(p,arm),velocity(jaw,sub(point,masscenter(jaw,m[name]))))
        active.append(-dot(normal,rel))
        torques[side]-=cross(arm,impulse)[2]
    return dict(active_points=len(active),opening_min_mps=min(active,default=''),
                opening_max_mps=max(active,default=''),spin_z=q[12],measured_dLz=delta,
                estimated_left=torques[0],estimated_right=torques[1],residual=delta-sum(torques))

def screen(row,steps):
    limit=max(1e-6,row['initial_J']*.001)
    differences=[b['total_J']-a['total_J'] for a,b in zip(steps,steps[1:])]
    k=differences.index(max(differences))
    j=next((i for i,s in enumerate(steps) if s['depth_mm']<=.001),None)
    after=steps[j+1:] if j is not None else []
    return dict(mode=row['mode'],name=row['label'],energy_gain_review=int(row['excess_J']>limit),
                remaining_depth_review=int(steps[-1]['depth_mm']>.001),review_J=limit,
                peak_above_start_J=row['excess_J'],largest_step_gain_J=differences[k],
                step_start_us=steps[k]['end_us'],step_end_us=steps[k+1]['end_us'],
                worst_after_within_1um_mm=max((s['depth_mm'] for s in after),default=0) if j is not None else '',
                max_jaw_mps=row['max_jaw_speed'],first_over_1um_us=0,
                first_return_to_1um_us=steps[j]['end_us'] if j is not None else '',
                next_over_1um_us=next((s['end_us'] for s in after if s['depth_mm']>.001),''),
                rebound_J=row['peak_J'],from_min_us=0,rebound_peak_us=row['peak_us'])

def score(path,mode,build='candidate',expected=None):
    ensure(mode in modes,'Expected yaw 14 or 15')
    path=locate(path)
    status,digest,exe,usd=module(path,expected)
    lines,states,shapes,m,iv,imp,public=decode(path)
    # Compare every represented starting word, including cook and mass frames.
    markers=('AXIS ','GPU ','MASS ','SHAPES ','SHAPE ','JOINTS ','EXTRA ','BITS -1 ','INTERVAL ')
    control=(ref/folder('stock',mode)/log_name).read_text().splitlines()
    ensure([x for x in lines if x.startswith(markers)]==[x for x in control if x.startswith(markers)],
           f'Case {mode} setup, initial words or intervals differ from stock')
    ensure(sum(x.startswith('SUMMARY ') for x in lines)==1,'Missing or duplicated final summary')
    ensure(all(set(s)==set(bodies) for s in states.values()),'Missing body samples')
    ensure(not any(x for p in states[-1].values() for x in p[7:]),'Nonstationary launch')
    ensure(all(math.dist(s['velocity'],states[k]['plate'][7:10])<2e-7 for k,s in enumerate(public)),
           'Public velocity differs from body words')
    channels={typ:sequence(lines,[typ]) for typ in ('BITS','STATE','CONTACT')}
    ensure(all(0<=i<500 for i in channels['CONTACT']),'Out-of-range contact frame')
    main,steps=measure(path,mode,build)
    ensure(main['initial_J']==0 and main['initial_L_mm']<0 and main['initial_R_mm']<0,'Unexpected start')
    motion=[]
    orig=masscenter(states[-1]['plate'],m['plate'])
    for k in range(500):
        a,b=states[k-1],states[k]
        pts=channels['CONTACT'].get(k,[])
        s=contact_motion(pts,a,b,m)
        motion.append(dict(build=build,mode=mode,n=k,end_us=(k+1)*100,**s,
                           com_offset_um=1e6*math.dist(masscenter(b['plate'],m['plate']),orig),
                           contacts=len(pts),delta_K_J=steps[k+1]['total_J']-steps[k]['total_J']))
    flags=screen(main,steps)
    summary=dict(main,**{k:v for k,v in flags.items() if k not in ('mode','name')},
                 second_J=steps[2]['total_J'],second_gain_J=motion[1]['delta_K_J'],
                 second_active=motion[1]['active_points'],second_min_opening_mps=motion[1]['opening_min_mps'],
                 second_max_opening_mps=motion[1]['opening_max_mps'],second_wz=motion[1]['spin_z'],
                 second_dLz=motion[1]['measured_dLz'],second_Lz_residual=motion[1]['residual'],
                 module_check=status,gpu_sha256=digest,exe_sha256=exe,scene_sha256=usd,log_sha256=sha(path))
    return dict(summary=summary,steps=steps,motion=motion,channels=channels,flags=flags)

def compare_scores(new,old):
    a,b=new['summary'],old['summary']
    ensure(a['mode']==b['mode'] and a['initial_sha256']==b['initial_sha256'],'Different initial conditions')
    result=dict(build=a['build'],baseline=b['build'],mode=a['mode'])
    for typ in ('BITS','STATE','CONTACT'):
        x,y=new['channels'][typ],old['channels'][typ]
        changes=[n for n in range(500) if x.get(n,[])!=y.get(n,[])]
        result['first_changed_'+typ]=changes[0] if changes else ''
        result['changed_frames_'+typ]=len(changes)
    result['same_trajectory']=int(not any(result['changed_frames_'+k] for k in ('BITS','STATE','CONTACT')))
    for k in ('first_J','second_J','second_gain_J','peak_J','peak_us','end_J','max_depth_mm',
              'end_depth_mm','peak_spin','peak_COM_mm','max_jaw_speed','max_mimic_um'):
        result['delta_'+k]=a[k]-b[k]
    for k in ('total_J','L_mm','R_mm','L_Ns','R_Ns','wz','COM_mm'):
        result['max_abs_delta_'+k]=max(abs(s[k]-t[k]) for s,t in zip(new['steps'],old['steps']))
    return result

def verify_table(expected,actual):
    ensure(len(expected)==len(actual),'Unexpected reference row count')
    for x,y in zip(expected,actual):
        for k,val in x.items():
            if str(y[k])==val:continue
            ensure(math.isclose(float(y[k]),float(val),rel_tol=1e-8,abs_tol=1e-10),
                   f'Archived discrepancy {k}, expected {val} got {y[k]}')

def baselines():
    data={(arm,n):score(ref/folder(arm,n),n,arm,expected_gpu[arm]) for arm in arms for n in modes}
    for arm in arms:
        def refrows(suffix):
            return [x for x in readcsv(ref/(arm+suffix+'.csv')) if int(x['mode']) in modes]
        results=[data[arm,n] for n in modes]
        verify_table(refrows(''),[a['summary'] for a in results])
        verify_table(refrows('-steps'),[s for a in results for s in a['steps']])
        verify_table(refrows('-torque'),[s for a in results for s in a['motion'][:6]])
        check=[]
        for n,a in zip(modes,results):
            v=dict(a['flags'])
            if arm=='stock':v.update(compare_scores(a,data['v5',n]))
            check.append(v)
        verify_table(refrows('-screen'),check)
    return data

def symmetry(a,b):
    x,y=a['summary'],b['summary']
    return dict(build=x['build'],peak_plus_minus_J=x['peak_J']-y['peak_J'],
                peak_plus_minus_us=x['peak_us']-y['peak_us'],second_wz_sum=x['second_wz']+y['second_wz'],
                second_abs_K_diff_J=abs(x['second_J']-y['second_J']),
                max_abs_K_diff_J=max(abs(i['total_J']-j['total_J']) for i,j in zip(a['steps'],b['steps'])),
                max_abs_wz_sum=max(abs(i['wz']+j['wz']) for i,j in zip(a['steps'],b['steps'])))

def write(path,rows):
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cases',nargs='*',metavar='CASE')
    ap.add_argument('--out',type=Path,help='Fresh output directory, relative to current directory')
    ap.add_argument('--gpu-sha256',help='Require adjacent matching module records on both cases')
    ap.add_argument('--label',default='candidate')
    args=ap.parse_args()
    if len(args.cases) not in (0,2):ap.error('Supply case 14 and case 15 together, or neither')
    if args.gpu_sha256 and not args.cases:ap.error('Supply both candidate paths')
    if args.label in arms or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*',args.label):ap.error('Choose a distinct simple label')
    data=baselines()
    deltas=[compare_scores(data['v5',n],data['stock',n]) for n in modes]
    labels=list(arms)
    if args.cases:
        labels.append(args.label)
        for n,p in zip(modes,args.cases):
            v=score(p,n,args.label,args.gpu_sha256)
            data[args.label,n]=v
            deltas.extend(compare_scores(v,data[arm,n]) for arm in arms)
        ensure(len({data[args.label,n]['summary']['gpu_sha256'] for n in modes})==1,'Different candidate modules or unequal metadata')
    pairs=[symmetry(data[label,14],data[label,15]) for label in labels]
    print('Verified challenge reference summaries, 2004 states, screens and 24 torque rows.')
    print('arm case first_J second_J peak_J peak_us return1um_us recur_us end_depth_mm second_wz module')
    for item in data.values():
        r=item['summary']
        print(r['build'],r['mode'],*(format(r[k],'.9g') for k in ('first_J','second_J','peak_J')),
              r['peak_us'],r['first_return_to_1um_us'] or '-',r['next_over_1um_us'] or '-',
              format(r['end_depth_mm'],'.8g'),format(r['second_wz'],'.8g'),r['module_check'])
    for d in deltas:
        print(d['build'],d['mode'],'vs',d['baseline'],'changed BITS, STATE, CONTACT frames',
              *(d['changed_frames_'+k] for k in ('BITS','STATE','CONTACT')))
    if args.out:
        dest=args.out
        dest.mkdir(parents=True,exist_ok=False)
        write(dest/'summary.csv',[r['summary'] for r in data.values()])
        write(dest/'comparisons.csv',deltas)
        write(dest/'symmetry.csv',pairs)
        for table in ('steps','motion'):
            write(dest/(table+'.csv'),[row for item in data.values() for row in item[table]])
        with (dest/'SHA256SUMS').open('x') as f:
            for p in sorted(dest.glob('*.csv')):f.write(f'{sha(p)}  {p.name}\n')

if __name__=='__main__':main()
