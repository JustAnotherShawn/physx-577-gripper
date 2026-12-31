"""Replay compact extracts of the three GPU streams. Assisted by Codex"""
import os,sys,tempfile
from pathlib import Path
from receipts import home,manifest,prior_runs,rows,obj,sha,log,find,verify_module,baselines,gpu_pins,pc
import audit
def run():
 marks=manifest(home/'SHA256SUMS')
 assert {'replay.py','receipts.py','audit.py','impacts.csv','grips.csv','frames.csv'}.issubset(marks)
 name='refresh045'
 gpu='aa20fa4297018b55bdc659d8fc20033b7a45b07bf1d4a7f29e83dfcb7394c2ff'
 build=obj(home/'build.json')
 assert build['library_sha256']==build['linked_unit']['dll_sha256']==gpu
 assert build['checked'] and build['architecture']=='sm_86' and build['verified']
 for n,h in build['patches'].items():assert sha(home/n)==h
 assert build['modified_sha256']=='bb4024b28972ba1bd91791e6d82184deea95fa41f7024154e355d54fbceb0dfc'
 records={}
 for e in baselines:
    k,s=e['case'],e['suite'];d=home/'observations'/s;p=log(d,k)
    v=obj(d/'verified.json')
    assert v['build_summary_sha256']==sha(home/'build.json') and v['gpu_sha256']==gpu
    assert v['previous_gpu_sha256']==gpu_pins['v5'] and v['source_commit']==build['source_commit']
    assert v['observations']==rows(d/'loaded-modules.csv') and v['logs']==rows(d/'capture-checks.csv')
    m=find(d,k,'loaded-modules.csv');verify_module(m,gpu)
    c=find(d,k,'capture-checks.csv')
    assert m['exe_sha256']==e['exe_sha256'] and m['scene_sha256']==e['scene_sha256']
    assert c['pid']==m['pid'] and c['loaded_sha256']==gpu and c['setup_matches_V5']=='True'
    assert sha(p)==c['GPU_through_SUMMARY_lf_sha256']
    records[name,k]=p
 with tempfile.TemporaryDirectory()as work:
    audit.home=Path(work)
    impacts,frames,grips=audit.run(records)
    assert len(impacts)==15 and len(frames)==7500 and len(grips)==12
    for n in ('impacts.csv','frames.csv','grips.csv'):
        x,y=rows(home/n),rows(Path(work)/n)
        assert len(x)==len(y)
        for r,q in zip(x,y):
            assert r.keys()==q.keys()
            for k in r:
                if r[k]!=q[k]:
                    import math
                    assert math.isclose(float(r[k]),float(q[k]),rel_tol=1e-9,abs_tol=1e-10),(k,r[k],q[k])
    assert sum(not int(x['state_equal']) or not int(x['contact_equal']) for x in impacts+grips if x['variant']==name)==1
    r,=[x for x in impacts if x['case']=='plusX_250_moving' and x['variant']==name]
    assert r['first_pose_diff']==169 and r['contact']==118 and 1.57<r['peak_um']<1.58
 print('27 streams, 13,500 recorded steps verified. No live simulation.')
if __name__=='__main__':run()
