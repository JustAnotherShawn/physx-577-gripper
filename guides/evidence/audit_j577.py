"""Check four J577 short logs against their PUSH controls using Python 3.10+.
Run in this directory with the directory containing all eight run folders as
the optional argument. The CSVs are written to this script's own folder.
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,itertools,json,math,re,struct,sys
here=Path(__file__).resolve().parent
runs=Path(sys.argv[1]) if len(sys.argv)>1 else here/'runs'
MODES=(0,4,6,3)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def digest(records):return hashlib.sha256(('\n'.join(records)+'\n').encode()).hexdigest()
def save(f,rows):
    with (here/f).open('w',newline='',encoding='utf8') as a:
        w=csv.DictWriter(a,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def one(f):
    x,=list(csv.DictReader(f.open(encoding='utf-8-sig')))
    return x
def f32(x):return struct.unpack('>f',struct.pack('>f',x))[0]
def single(rows,key):
    values={x[key] for x in rows}
    assert len(values)==1,(key,values)
    return next(iter(values))

# Three device messages in warm-up or the first recorded step cross host records.
# Rejoin only the fragments of the captured strings. No reference data are used.
def recover(raw,mode):
    lines=raw.splitlines()
    if mode==0:
        a,=[i for i,x in enumerate(lines) if x.startswith('J577 J ') and '[Warning]' in x]
        b,=[i for i,x in enumerate(lines) if x.startswith('BITS -1 link7 vertex 0 7 ')]
        c,=[i for i,x in enumerate(lines) if x.startswith(' ') and x.endswith(' ZJ')]
        assert a<b<c
        part,warn=lines[a].split('[Warning]',1)
        x,y,z=re.fullmatch(r'(BITS -1 link7 vertex 0 7 [0-9a-f]{7})((?: [0-9a-f]{8}){8})([0-9a-f](?: [0-9a-f]{8}){2})',lines[b]).groups()
        j=part+y+lines[c]
        assert len(j.split())==25 and j.startswith('J577 J ') and j.endswith(' ZJ')
        # The inverse splice reconstructs the original three mixed lines.
        assert [j[:len(part)]+'[Warning]'+warn,x+j[len(part):len(part)+len(y)]+z,j[len(part)+len(y):]]==[lines[a],lines[b],lines[c]]
        lines[b]=x+z;del lines[c];lines[a:a+1]=[j,'[Warning]'+warn]
    elif mode==3:
        for typ,hostmark in [('M','ENDSTEP 0'),('J','BITS 0 plate pose ')]:
            i,=[i for i,x in enumerate(lines)if x.startswith('J577 '+typ+' ') and hostmark in x]
            j=next(k for k in range(i+1,len(lines)) if lines[k].startswith(' ')and lines[k].endswith(' ZJ'))
            part,host=lines[i].split(hostmark,1)
            s=part+lines[j]
            assert s[:len(part)]+hostmark+host==lines[i] and s[len(part):]==lines[j]
            lines[i]=s
            del lines[j]
            lines.insert(i+1,hostmark+host)
    return lines

def analyze(mode):
    src,=runs.glob('*Z-row-'+str(mode));base,=runs.glob('*Z-push-'+str(mode))
    raw=src/'original_10-1.log'
    probe=json.loads((src/'verification.json').read_text())
    traced=one(src/'loaded-modules.csv');plain=one(base/'loaded-modules.csv')
    for m in [traced,plain]:
        assert m['verified']=='True' and int(m['observations'])>0 and m['exit_code']=='0'
        assert m['expected_sha256']==m['loaded_file_sha256']
    assert traced['exe_sha256']==plain['exe_sha256']==probe['exe']
    assert traced['scene_sha256']==plain['scene_sha256']==probe['scene']=='edf175cd59bb7a0162f71a0a94acaa2545c2c7e63ef8c796183a73e0e2bb716d'
    assert traced['loaded_file_sha256']==probe['gpu']
    # Returned logs mask a workspace path in the startup diagnostic.
    captured_digest=sha(raw)
    if captured_digest!=probe['raw_sha256']:
        names={x.split()[1]:x.split()[0] for x in (src/'files.sha256').read_text().splitlines()}
        assert names[raw.name]==captured_digest
    schema=json.loads((src/'push.json').read_text())
    assert sha(src/'push.patch')==schema['patch_sha256']
    fields=schema['fields']
    lines=recover(raw.read_text(errors='replace'),mode)
    host=[x for x in lines if not x.startswith('J577 ')]
    ctrl=(base/'original_10-1.log').read_text(errors='replace').splitlines()
    verify={}
    for name,expected in [('STATE',23),('BITS',120),('CONTACT',92),('INTERVAL',23),('ENDSTEP',23),('PUSH',2),('RESTART',1)]:
        prefix=name+' '
        a=[s for s in host if s.startswith(prefix)]
        b=[s for s in ctrl if s.startswith(prefix)][:expected]
        assert len(a)==len(b)==expected,(name,len(a),mode)
        verify[name+'_prefix_match']=a==b
        assert a==b,(mode,name,next((i for i,(u,v) in enumerate(zip(a,b))if u!=v),None))
    stages=['STATE ','CONTACT ','BITS ','INTERVAL ','PUSH ','ENDSTEP ','RESTART ']
    rowsignal=[s for s in host if s.startswith(tuple(stages))]
    states=[json.loads(s[6:])for s in host if s.startswith('STATE ')]
    times=[tuple(map(int,s.split()[1:]))for s in host if s.startswith('INTERVAL ')]
    caps=[s.split()[1:]for s in host if s.startswith('PUSH ')]
    onset=int(caps[0][1]);prev=float(caps[0][3]);new=float(caps[1][3])
    assert len(caps)==2 and all(int(x[0])==mode for x in caps)
    contacts=defaultdict(list)
    for line in host:
        if line.startswith('CONTACT '):
            match=re.fullmatch(r'CONTACT frame=(\d+) local=\(([^)]+)\) normal=\(([^)]+)\) sep=(\S+) impulse=\(([^)]+)\)',line)
            assert match
            xyz=tuple(map(float,match[3].split(',')))
            contacts[int(match[1])].append((float(match[4]),xyz,math.hypot(*map(float,match[5].split(',')))))
    device=[];loc='warmup'
    for line in lines:
        if line.startswith('INTERVAL '):loc=line.split()[1]
        elif line.startswith('ENDSTEP '):loc='after '+line.split()[1]
        if not line.startswith('J577 '):continue
        assert re.fullmatch(r'J577 [ANRFVPJLM] (?:[a-f0-9]{8} )+ZJ',line)
        p=line.split();fam=p[1]
        vals=struct.unpack('>'+str(len(p)-3)+'f',bytes.fromhex(''.join(p[2:-1])))
        assert all(math.isfinite(v) for v in vals)
        device.append((fam,dict(zip(fields[fam],vals,strict=True)),loc))
    count=Counter(i[0]for i in device)
    assert all(count[k]==probe['markers'][k]for k in fields)
    assert count['L']==0
    assert len(device)==sum(probe['markers'].values())==28887
    starts=[i for i,(fam,_,_) in enumerate(device) if fam=='P' and device[i-1][0]!='P']+[len(device)]
    assert len(starts)==24
    warm=device[:starts[0]]
    assert ''.join(x[0]for x in warm)=='MJJ'*390
    allerrs=defaultdict(list);result=[]
    for i,(index,end) in enumerate(zip(starts,starts[1:])):
        j,t,h=times[i];assert j==i==states[i]['frame']
        assert states[i]['contacts']==len(contacts[i])==4
        cluster=device[index:end];q=defaultdict(list)
        for k,d,marker in cluster:q[k].append(d)
        assert len(q['P'])==4 and len(q['M'])==65 and len(q['J'])==130
        assert len(q['N'])==len(q['R'])==260
        signature=''.join(r[0] for r in cluster)
        expected='PPPP'+('ANRNRNRNRFFVMJJ' if i<3 else 'ANRNRFFVANRNRFFVMJJ')*65
        assert signature==expected,(mode,i,signature[:42])
        px=sorted(q['P'],key=lambda r:r['separation'])
        c=sorted(contacts[i])
        diff=max(abs(a['separation']-b[0]) for a,b in zip(px,c))
        assert diff<5.1e-9 and abs(single(px,'totalDt')*1e6-h)<1e-4,(mode,i,diff)
        assert abs(min(r['separation']for r in px)-states[i]['minSeparation'])<5.1e-9
        assert single(px,'restitution')==0.
        ma=single(px,'b0.penBiasClamp');mb=single(px,'b1.penBiasClamp')
        mgpu=single(px,'maxPenBias')
        assert mgpu==max(ma,mb)==single(q['N'],'maxPenBias')==single(q['A'],'maxPenBias')
        hostcap=prev if t<onset else new
        prep={(r['normal.x'],r['j']):r for r in px}
        heads={r['normal.x']:r for r in q['A']}
        for n,r in zip(q['N'],q['R'],strict=True):
            assert all(n[f]==r[f] for f in fields['N'][:6])
            assert n['separation']==prep[n['normal.x'],n['i']]['totalError']
            assert n['biasCoefficient']==prep[n['normal.x'],n['i']]['scaledBias']
        errs=defaultdict(list)
        def test(k,actual,calc):
            errs[k].append(abs(actual-calc))
        for n in q['N']:
            k=n['normal.x'];a=heads[k]
            delta=n['deltaV']+n['delta0.top.dot(raXn)']-n['delta1.top.dot(rbXn)']-n['targetVel']*n['elapsedTime']
            test('projected_motion_m',n['deltaBias'],delta)
            test('residual_m',n['sep'],f32(max(n['minPen'],n['separation']+n['deltaBias'])))
            test('bias_mps',n['biased'],f32(min(-n['maxPenBias'],n['biasCoefficient']*n['sep'])))
            test('normal_speed_mps',n['normalVel'],f32(n['v0']-n['v1']))
            R=n['resp0']+n['resp1']
            recip=1/(R+a['cfm']) if R>0 else 0.
            test('inverse_response_kg',n['recipResponse'],recip)
            assert n['velMultiplier']==n['recipResponse']
            trial=n['recipResponse']*n['biased']-(n['normalVel']-n['targetVel'])*n['velMultiplier']
            test('trial_Ns',n['tempDeltaF'],trial)
            rounded_velocity=f32(f32(n['normalVel']-n['targetVel'])*n['velMultiplier'])
            gpu_trial=f32(n['recipResponse']*n['biased']-rounded_velocity)
            test('trial_rounded_Ns',n['tempDeltaF'],gpu_trial)
            assert gpu_trial==n['tempDeltaF']
            old=n['appliedForce']
            total=f32(min(n['maxImpulse'],old+max(-old,n['tempDeltaF'])))
            test('projected_total_Ns',n['newForce'],total)
            test('delta_Ns',n['deltaF'],f32(n['newForce']-old))
            assert 0<=n['newForce']<=n['maxImpulse']
        for x in q['J']:
            test('joint_sum_Ns',x['deltaF'],sum(x[k]for k in ['driveDeltaF','frictionDeltaF','posLimitDeltaF','velLimitDeltaF']))
            assert x['doVelLimit']==1 and x['doFrictionDrivePosLimit']==1
            assert abs(x['jointV'])<=x['maxJointVel']+1e-6
        for x in q['F']:
            for k in ('0','1'):
                test('tangent_total_Ns',x['newAppliedForce'+k],f32(x['ratio']*x['totalImpulse'+k]))
                test('tangent_delta_Ns',x['deltaF'+k],f32(x['newAppliedForce'+k]-x['appliedForce'+k]))
        for x in q['M']:
            assert x['naturalFrequency']==x['dampingRatio']==0
            E=x['qA']+x['qB']*x['gearRatio']+x['offset']
            bias=0 if x['isVelocityIteration']else x['biasCoefficient']*E*x['recipDt']
            test('mimic_Ns',x['jointImpDofA'],-(bias+x['qADot']+x['gearRatio']*x['qBDot'])/x['mimicJointRecipEffectiveInertia'])
        assert sum(x['isVelocityIteration']for x in q['M'])==1
        assert sum(x['isVelIter']for x in q['J'])==2
        for z in errs:allerrs[z].extend(errs[z])
        disp='/'.join(dict.fromkeys(marker for k,d,marker in cluster if k=='N'))
        entry=dict(mode=mode,step=i,start_us=t,end_us=t+h,host_slot_of_N=disp,
                   host_cap_mps=hostcap,solver_b0_signed_mps=ma,solver_b1_signed_mps=mb,
                   row_signed_cap_mps=mgpu,cap_matches=math.isclose(hostcap,-mgpu,abs_tol=2e-7),
                   P=len(px),N=len(q['N']),F=len(q['F']),J=len(q['J']),M=len(q['M']),
                   max_gap_to_host_um=diff*1e6)
        for side,mult in [('left',-1),('right',1)]:
            ns=[x for x in q['N']if x['normal.x']*mult>.5]
            cs=[x for x in contacts[i]if x[1][0]*mult>.5]
            ds=[x for x in q['F'] if x['normal.x']*mult>.5]
            assert len(ns)==len(cs)*65
            for idx in range(len(cs)):
                rr=[x for x in ns if x['i']==idx]
                assert len(rr)==65 and rr[-1]['minPen']==0 and all(r['minPen']<0 for r in rr[:-1])
                assert all(math.isclose(r['elapsedTime'],j*h*1e-6/64,abs_tol=5e-10)for j,r in enumerate(rr))
                assert [r['appliedForce']for r in rr]==[0]+[r['newForce']for r in rr[:-1]]
            total=sum(r['newForce']for r in ns if r['minPen']==0)
            hosttotal=sum(x[2]for x in cs)
            test('final_to_host_Ns',total,hosttotal)
            allerrs['final_to_host_Ns'].append(abs(total-hosttotal))
            act=next((x['elapsedTime']*1e6 for x in ns if x['newForce']>0),'')
            friction_last=[math.hypot(x['newAppliedForce0'],x['newAppliedForce1']) for x in ds if x['minPen']==0]
            vals=dict(reported_gap_mm=min((x[0] for x in cs),default=0)*1000 if cs else '',
                      first_active_elapsed_us=act,final_normal_Ns=total,host_normal_sum_Ns=hosttotal,
                      peak_row_bias_mps=max((x['biased']for x in ns),default=''),
                      rows_at_ceiling=sum(x['biased']==-mgpu for x in ns),
                      friction_limit_hits=sum(x['ratio']<1 for x in ds),
                      sum_final_friction_norm_Ns=sum(friction_last))
            entry.update({side+'_'+k:v for k,v in vals.items()})
        for link in [1,2]:
            js=[x for x in q['J'] if x['linkID']==link]
            assert len(js)==65
            for key in ['driveDeltaF','velLimitDeltaF','posLimitDeltaF','frictionDeltaF']:
                entry[f'link{link}_sum_{key}_Ns']=sum(x[key] for x in js)
            entry[f'link{link}_peak_pre_speed_mps']=max(abs(x['j577pre'])for x in js)
            entry[f'link{link}_peak_post_speed_mps']=max(abs(x['jointV'])for x in js)
        entry['mimic_A_sum_Ns']=sum(x['jointImpDofA']for x in q['M'])
        entry['mimic_B_sum_Ns']=sum(x['jointImpDofB']for x in q['M'])
        entry['max_normal_projection_error_Ns']=max(errs['projected_total_Ns'])
        entry['max_normal_trial_error_Ns']=max(errs['trial_Ns'])
        entry['max_normal_trial_rounded_error_Ns']=max(errs['trial_rounded_Ns'])
        result.append(entry)
    checks=dict(mode=mode,trace=src.name,reference=base.name,raw_sha256=probe['raw_sha256'],
                device_sha256=probe['gpu'],control_sha256=plain['loaded_file_sha256'],
                exe_sha256=probe['exe'],scene_sha256=probe['scene'],motion_prefix_sha256=digest(rowsignal),
                push_onset_us=onset,requested_mps=new,first_gpu_0p1_us=next((x['start_us']for x in result if abs(x['row_signed_cap_mps']+.1)<1e-6),''),
                unmatched_cap_steps=sum(not x['cap_matches'] for x in result),warmup_J=780,warmup_M=390,
                spliced_records={0:1,4:0,6:0,3:2}[mode],**verify,
                **{'records_'+k:count[k]for k in fields}, **{'max_abs_' + k:max(v)for k,v in allerrs.items()})
    print(mode,{k:v for k,v in checks.items() if k.startswith('max_')})
    return checks,result
if __name__=='__main__':
    pairs=[analyze(m)for m in MODES]
    save('run-checks.csv',[c for c,r in pairs])
    save('steps.csv',[r for c,rr in pairs for r in rr])

