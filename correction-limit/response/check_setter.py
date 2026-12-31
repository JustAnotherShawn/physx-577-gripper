"""Recompute and verify the two limit changes against the recorded controls."""
import csv,json,hashlib,io
if not __debug__:raise RuntimeError('Run with assertions enabled')
from pathlib import Path
base=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
info=json.loads((base/'hashes.json').read_text())
states=[];pairs=[];gpu=set()
for i,name in enumerate(('control','fixed')):
    d=base/'raw'/('setter-'+name)
    meta=json.loads((d/'verified.json').read_text())
    assert meta['source_commit']=='6dc53585d7db07346f53d0598a5fd3bfdce47d8d'
    assert meta['variant']==name and meta['patch_applied']==bool(i)
    assert meta['patch_sha256']==sha(base.parent/'setter'/'PhysX-GPU-depenetration-update.patch')==info['patches']['PhysX-GPU-depenetration-update.patch']
    assert meta['driver_sha256']==sha(base/'limit_probe.cpp')
    assert len(meta['sources'])==2
    for k,v in meta['sources'].items():
        assert v['original_sha256']==info['base'][k] and v['built_sha256']==info['result' if i else 'base'][k]
    r,=csv.DictReader((d/'loaded-modules.csv').read_text(encoding='utf-8-sig').splitlines())
    assert r['exit_code']=='0' and r['verified']==r['exe_path_verified']==r['cuda_seen']=='True' and int(r['observations'])>0 and r['ovphysx_or_usd_seen']=='False'
    assert r['loaded_file_sha256']==r['expected_gpu_sha256']==meta['gpu_sha256'] and r['exe_sha256']==meta['executable_sha256']
    gpu.add(r['loaded_file_sha256'])
    D={}
    for line in (d/'output.log').read_text().splitlines():
        if not line.startswith('LIMIT '):continue
        g,m,n,*rest=line.split()[1:];key=(int(g),int(m),int(n))
        assert key not in D and len(rest)==8
        D[key]=tuple(map(float,rest))
    assert len(D)==64
    states.append(D)
    for g in range(2):
        for m in range(8):
            slow=bool(m>=4);flip=bool(m&1);expected=slow!=flip
            bad=g and i==0 and m in (1,5)
            actual=slow if bad else expected
            for n in range(4):
                assert abs(D[g,m,n][0]-(.1 if (expected if n else slow) else 3))<1e-6
                assert D[g,m,n][1:]==D[g,4 if actual else 0,n][1:]
            pairs.append([name,g,m,D[g,m,1][0],(D[g,m,1][1]-D[g,m,0][1])*1000,not bad])
assert len(gpu)==1
assert {(g,m) for g,m,n in states[0] if states[0][g,m,n]!=states[1][g,m,n]}=={(1,1),(1,5)}
with io.StringIO() as f:
    w=csv.writer(f);w.writerow(['core','gpu','mode','readback_m_s','recovery_mm','matches_requested_motion']);w.writerows(pairs)
    assert list(csv.reader(io.StringIO(f.getvalue())))==list(csv.reader((base/'setter.csv').read_text().splitlines()))
print('Setter confirmed on both changes, only two GPU trajectories differ across 128 samples.')
