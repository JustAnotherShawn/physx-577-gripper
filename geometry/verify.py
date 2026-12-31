"""Offline verification for recorded PLANAR046 simulation. Assisted by Codex"""
from proof import *
from measure import measure
import math,shutil,subprocess,tempfile
if not __debug__:raise SystemExit('Run without -O')
def execute(*args):
 p=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=home,stdout=subprocess.PIPE,text=True)
 if p.returncode:print(p.stdout[-700:]);p.check_returncode()
def equal(first,second):
 a,b=rows(first),rows(second)
 assert a and len(a)==len(b),(first,second)
 for x,y in zip(a,b):
    assert x.keys()==y.keys()
    for k,u in x.items():
        if u==y[k]:continue
        assert len(u)<32 and math.isclose(float(u),float(y[k]),abs_tol=1e-9,rel_tol=1e-9),(first,k,u,y[k])
def stream(p,prefix):
 return [s for s in p.read_text(encoding='utf-8-sig').splitlines()if s.startswith(prefix+' ')]
def verify():
 records=manifest(home/'SHA256SUMS')
 assert {'verify.py','proof.py','measure.py','grips.csv','impacts.csv','frames.csv','loaded.csv','build.json','planar046.patch','targets.csv'}.issubset(records)
 b=verify_build(home/'build.json')
 dlls={'ovphysx.dll':'ccce829e7cb612afc0bd8a50f72286b02c1d330a667da5bb492040b31d3491cb','ovphysx_internal.dll':'05971e1d6c12a14550ef2af579c74c22129f077a4966fbf6488cc1f0f180e300','ovstage.dll':'141585c20c958e3806914085a65c8b75f51b227e90bcf095a87d11d3265974db'}
 groups=('gripper','impact','yaw14','yaw15','regression')
 count=0;changed=set()
 for g in groups:
    d=home/'streams'/g;ref=home/'stock'/g;fixture=home/'fixtures'/g
    v=obj(d/'verified.json')
    spec,=[r for r in rows(home/'fixtures/sources.csv') if r['suite']==g]
    assert spec['source_sha256']==v.get('source_sha256',v.get('retained_driver_sha256'))
    if 'source_cross_check_sha256'in v:assert sha(d/'source-cross-check.json')==v['source_cross_check_sha256']
    modules=rows(d/'loaded-runtime.csv')
    for k,r in targets(g).items():
        assert find(d,k,'loaded-modules.csv')['scene_sha256']==r['scene_sha256']
        m=find(d,k,'loaded-modules.csv')
        assert {x['module']:x['sha256'] for x in modules if x['pid']==m['pid']}==dlls
        p,q=log(d,k),log(ref,k)
        x,y=stream(p,'STATE'),stream(q,'STATE')
        assert len(x)==len(y)==500
        if x!=y:changed.add((g,k))
        else:
            for channel in ['BITS','CONTACT','LOAD','SUMMARY']:
                assert stream(p,channel)==stream(q,channel),(g,k,channel)
        count+=1
 assert count==16 and changed=={('gripper','original_10'),('gripper','original_9p999999'),('regression','original_10')}
 with tempfile.TemporaryDirectory() as temp:
    t=Path(temp)
    measure(groups,t)
    for n in ('grips.csv','impacts.csv','frames.csv'):equal(home/n,t/n)
    execute('yaw/compare.py','streams/yaw14','streams/yaw15','--out',t/'yaw','--label','planar046','--gpu-sha256',gpu)
    for n in ('summary','comparisons','motion','steps','symmetry'):equal(home/'yaw/planar'/(n+'.csv'),t/'yaw'/(n+'.csv'))
    execute('loads/check.py','streams/regression','--gpu-sha256',gpu,'--csv',t/'loaded.csv')
    equal(home/'loaded.csv',t/'loaded.csv')
    assert sha(home/'host-replay/planar.patch')==inputs['planar046.patch']
    execute('host-replay/verify.py')
    execute('spec-review/check.py')
    for sub in ('onset','stockwake','loads','stock','streams'):
        if (home/sub).is_dir():shutil.copytree(home/sub,t/sub)
    execute(t/'onset/witness.py')
    equal(home/'onset/witness.csv',t/'onset/witness.csv')
    execute(t/'stockwake/replay.py')
 # Check every point in the interactive range against its recorded source.
 chart=json.JSONDecoder().raw_decode((home/'index.html').read_text(encoding='utf-8').split('const data=',1)[1])[0]
 assert len(chart)==3
 for pair,(suite,case) in zip(chart,[('gripper','original_10'),('gripper','original_9p999999'),('regression','original_10')]):
    assert len(pair)==2
    for series,arm in zip(pair,['stock','streams']):
        states=[json.loads(l[6:]) for l in stream(log(home/arm/suite,case),'STATE')]
        expected=[[round(x['minSeparation']*1000,5) if x['contacts'] else None,x['contacts']] for x in states[125:266]]
        assert series==expected,(suite,case,arm)
 cases={r['case']:r for r in rows(home/'grips.csv')if r['variant']=='planar046'}
 for k in ['original_10','original_9p999999']:
    assert float(cases[k]['peak_drift_mm'])==.00088 and not cases[k]['first_below_minus5']
 for k in ['original_9p99','original_10p01']:assert cases[k]['full_stream_equal']=='1'
 assert len([r for r in rows(home/'impacts.csv')if r['variant']=='planar046' and r['full_stream_equal']=='1'])==5
 starts={r['case']:r for r in rows(home/'loaded.csv')if r['arm']=='candidate'}
 assert len(starts)==5 and starts['original_10']['first_below_minus5']=='250'
 assert all(r['same_archived_stock']=='1' and r['first_below_minus5'] in ('137','140')for k,r in starts.items()if k!='original_10')
 print('16 paired simulations, 16,000 recorded steps verified. Two unloaded launches prevented. Five loaded tests still fail.')
if __name__=='__main__':verify()
