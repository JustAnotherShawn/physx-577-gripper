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
assert sha(prior/'SHA256SUMS')=='598bfc4aadd92600f5ed16e72c63f9df98eae40e2ae6f7bd9c74cc6261cdb013'
assert len(manifest(prior/'SHA256SUMS'))==34
assert sha(home/'baseline.csv')=='29621e0025543ef5de1a93e97c267370746d05cabef8ca667ce4f35dfdc6a4fb'
baselines=rows(home/'baseline.csv')
gpu_pins={'control':obj(pc/'matched-control.json')['PhysXGpu.dll'],'v5':obj(pc/'matched-v5.json')['library_sha256']}
def log(d,k):return d/(k+'-1.log')
def find(d,k,table):
 r,=[r for r in rows(d/table)if r['case']==k];return r
def prior_runs():
 runs={}
 for b,h in gpu_pins.items():
    for e in baselines:
        suite,k=e['suite'],e['case'];d=pc/b/suite
        m=find(d,k,'loaded-modules.csv');verify_module(m,h)
        assert e['scene_sha256']==m['scene_sha256']
        p=log(d,k)
        if b=='v5':
            assert e['exe_sha256']==m['exe_sha256'] and sha(p)==e['V5_log_sha256']
            assert find(d,k,'matrix.csv')==find(pc/'control'/suite,k,'matrix.csv')
        runs[b,k]=p
 return runs
if __name__=='__main__':print(len(prior_runs()),'logs checked')
