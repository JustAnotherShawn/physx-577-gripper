"""Compare the recorded tests to the stock engine and geometry V5. Assisted by Codex"""
import csv,sys,json,hashlib
from pathlib import Path
assert __debug__
home=Path(__file__).resolve().parent
prior=home/'prior';pc=prior/'pc'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def obj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):return list(csv.DictReader(p.read_text(encoding='utf-8-sig').splitlines()))
def manifest(path):
 seen=set()
 for line in path.read_text(encoding='utf-8-sig').splitlines():
    if not line.strip():continue
    h,n=line.split(None,1);n=n.lstrip('*').replace('\\','/')
    assert not Path(n).is_absolute() and '..' not in Path(n).parts and n not in seen and ':' not in n
    assert sha(path.parent/n)==h.lower(),n
    seen.add(n)
 return seen
def verify_module(r,gpu):
 assert r['exit_code']=='0' and r['frame_count']=='500' and r['verified']=='True' and int(r['observations'])>0 and not r['problem']
 assert r['expected_sha256']==r['loaded_file_sha256']==gpu
 assert r['nvcuda_seen']=='True' and r['gpu_enabled']=='1' and r['broadphase']=='4' and r['solver']=='1'
 assert all(v=='True'for k,v in r.items()if k.endswith('_convex'))
 assert r['launch_utc']<=r['first_seen_utc']<=r['last_seen_utc']<=r['exit_utc']
def log(d,k):return d/(k+'-1.log')
def find(d,k,table):
 r,=[r for r in rows(d/table)if r['case']==k];return r
commit='6dc53585d7db07346f53d0598a5fd3bfdce47d8d'
gpu='befc274ac6669b69d4290401672c535b7158d4d2d2cbbdc6d4a0c25f29a8afe9'
control='f37d026a34006c33c2f8e4849fb69de01be1d1362cefb90295372f30b8ed56da'
proof='8f40a9659782d14b56673b5d0fa28c887419f485b3dac4d1ed4eb1ae6ac749d8'
old='efe48e450a0a98f1bcd034c7815d800dbfcab7ab5b63f9c9b96213a133dcfded'
new='512fb06257cb1926444c34432858d553eba4603223c2d9ffe03c93e6a3cd1f66'
inputs={'SUPPORT-PLANAR046.md':'c772da59a39cf7edf174da30f095826f8325a1c3868cbcc3090e87a46bc4110d','planar046.patch':'f8063ddb1ac739b589be261e43045eeb794f0508cc3e0c21e0c1d329fae86d6f','planar046-targets.csv':'c689a3e04ae90e283215a28e342831c25b763cb58221a58522ab8cf0485540e6'}
def recorded(p,archived):
 r,=[r for r in rows(home/'capture-digests.csv')if r['path']==p.relative_to(home).as_posix()]
 assert r['public']==sha(p) and r['archived']==archived,p
def verify_build(p):
 recorded(p,proof)
 b=obj(p)
 assert b['name']=='planar046' and b['source_commit']==commit and b['inputs']==inputs
 assert b['library_sha256']==b['linked_unit']['dll_sha256']==gpu
 assert b['orig_sha256']==old and b['modified_sha256']==new
 assert b['patches']=={'planar046.patch':inputs['planar046.patch']} and len(b['patch_chain'])==1
 assert b['changes_against_stock']=={'physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu':[old,new]}
 assert b['verified'] and b['checked'] and b['architecture']=='sm_86' and b['physx_files_checked']==2170
 assert b['fresh_builds']==1 and b['gpu_build_exit']==0 and not b['nvcc_px577_flags']
 assert b['previous_stock']['PhysXGpu.dll']==control
 return b
def targets(g):
 assert sha(home/'targets.csv')==inputs['planar046-targets.csv']
 assert sha(home/'planar046.patch')==inputs['planar046.patch']
 return {('original_10' if r['suite']=='yaw' else r['case']):r for r in rows(home/'targets.csv') if (r['suite']+(r['case'] if r['suite']=='yaw'else''))==g}
def check(g,d,base,raw=False):
 t=targets(g);v=obj(d/'verified.json')
 if g.startswith('yaw'):
    k='original_10';r=t[k]
    assert v['verified'] and v['initial_bits_match'] and v['intervals_match'] and v['reference_identity']==r
    assert v['inputs']==inputs and v['source_commit']==commit and v['gpu_source_sha256']==new
    assert v['library_sha256']==gpu and v['environment']=={'PX577_EXTRA':g[3:]} and int(v['mode'])==int(g[3:])
    m=find(d,k,'loaded-modules.csv');ref=find(base,k,'loaded-modules.csv')
    verify_module(m,gpu);verify_module(ref,control)
    assert m==v['measured_module'] and m['exe_sha256']==r['stock_host']==v['host_sha256']==ref['exe_sha256']
    assert m['scene_sha256']==r['scene_sha256']==v['scene_sha256']==ref['scene_sha256']
    assert r['stock_log']==v['stock_reference_log']['expected_masked_sha256']
    for directory,side in ((base,'stock_reference_log'),(d,'actual')):
        entry=v[side]
        recorded(log(directory,k),entry['expected_masked_sha256'])
        lines=log(directory,k).read_text().splitlines()
        for tag in ('bits','state','contact','summary','interval','endstep'):
            channel=''.join(s+'\n' for s in lines if s.startswith(tag.upper()+' '))
            assert hashlib.sha256(channel.encode()).hexdigest()==entry[tag+'_sha256_lf'],tag
    assert v['actual']['states']==v['actual']['intervals']==v['actual']['endsteps']==500
    if raw:
        a=d/'gpu-build';b=verify_build(a/'verified.json')
        assert b['build_log_sha256']==sha(a/'02-gpu-build.log') and sha(a/'cudaGJKEPA.cu')==new
        assert sha(d/(k+'.usda'))==r['scene_sha256'] and v['run']==d.name and sha(d/'main.cpp')==v['retained_driver_sha256']
        for n,h in inputs.items():assert sha(d/n)==h
    return {k:log(d,k).read_bytes()}
 assert v['verified'] and v['group']==g and v['host_builds']==0 and v['frames_per_case']==500
 assert v['gpu_proof_sha256']==proof and v['source_commit']==commit and v['inputs']==inputs
 assert v['gpu_sha256']==gpu and v['previous_gpu_sha256']==control
 assert v['prior_source_sha256']==old and v['new_source_sha256']==new
 assert v['observations']==rows(d/'loaded-modules.csv') and v['logs']==rows(d/'capture-checks.csv')
 assert set(t)==set(v['cases']) and len(t)==v['processes']==len(v['observations'])==len(v['logs'])
 if raw:
    a=d/'gpu-build';b=verify_build(a/'verified.json')
    assert b['build_log_sha256']==sha(a/'02-gpu-build.log') and sha(a/'cudaGJKEPA.cu')==new
    assert v['run']==d.name and v['source_sha256']==sha(d/'main.cpp')
    assert v['receipt_sha256']==sha(d/'receipt.txt') and v['source_cross_check_sha256']==sha(d/'source-cross-check.json')
    for n,h in inputs.items():assert sha(d/n)==h
 data={}
 for k,r in t.items():
    m=find(d,k,'loaded-modules.csv');verify_module(m,gpu)
    c=find(d,k,'capture-checks.csv');ref=find(base,k,'loaded-modules.csv');verify_module(ref,control)
    assert c['setup_matches_stock']=='True' and c['pid']==m['pid'] and c['loaded_sha256']==gpu
    assert m['exe_sha256']==r['stock_host']==v['host_sha256']==ref['exe_sha256']
    assert m['scene_sha256']==r['scene_sha256']==ref['scene_sha256']
    if raw:assert sha(d/(k+'.usda'))==r['scene_sha256']
    assert sha(log(base,k))==r['stock_log']
    if not g.startswith('yaw'):assert find(d,k,'matrix.csv')==find(base,k,'matrix.csv')
    p=log(d,k)
    if raw:assert sha(p)==c['masked_log_sha256']
    x=p.read_text(encoding='utf-8-sig').splitlines()
    i,=[u for u,l in enumerate(x)if l.startswith('GPU ')]
    j,=[u for u,l in enumerate(x)if l.startswith('SUMMARY ')]
    data[k]=('\n'.join(x[i:j+1])+'\n').encode()
    assert hashlib.sha256(data[k]).hexdigest()==c['GPU_through_SUMMARY_lf_sha256']
    for tag in ('BITS','STATE','CONTACT','SUMMARY','LOAD'):
        assert sum(l.startswith(tag+' ')for l in x)==int(c[tag]),(tag,k)
    assert int(c['STATE'])==500 and int(c['SUMMARY'])==1
    if not raw:assert p.read_bytes()==data[k]
 return data
