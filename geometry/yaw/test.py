"""Replay baseline tables and exercise both candidate paths. Assisted by Codex."""
from pathlib import Path
import csv, subprocess, sys, tempfile
from compare import expected_gpu, ref, arms, modes, log_name, folder, here, score, verify_table, readcsv

def execute(*args):
    return subprocess.run([sys.executable,'-B',here/'compare.py',*args],check=True,
                          text=True,stdout=subprocess.PIPE).stdout

def refused(*args):
    try:score(*args)
    except (AssertionError,ValueError):return
    raise AssertionError('Expected invalid test to fail')

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=here) as temp:
        tmp=Path(temp)
        baseline=tmp/'baseline'
        execute('--out',baseline)
        for src in (here/'baseline').glob('*.csv'):
            verify_table(readcsv(src),readcsv(baseline/src.name))
        for arm in arms:
            out=tmp/arm
            a=ref/folder(arm,14)
            b=ref/folder(arm,15)/log_name
            execute(a,b,'--out',out,'--gpu-sha256',expected_gpu[arm])
            rows=readcsv(out/'comparisons.csv')
            assert len(rows)==6
            assert all((x['same_trajectory']=='1')==(x['build']=='candidate' and x['baseline']==arm) for x in rows)
            assert all(float(v)==0 for x in rows if x['same_trajectory']=='1' for k,v in x.items() if 'delta_' in k)
        p=ref/folder('stock',14)/log_name
        refused(p,15)
        refused(p,14,'test',expected_gpu['v5'])
        copy=tmp/'copy.log'
        data=p.read_bytes()
        copy.write_bytes(data)
        assert score(copy,14)['summary']['module_check']=='unverified'
        refused(copy,14,'test',expected_gpu['stock'])
        for old,new in [(b'BITS -1 plate pose 3be55753',b'BITS -1 plate pose 3be55754'),
                        (b'INTERVAL 0 0 100',b'INTERVAL 0 0 101'),
                        (b'ENDSTEP 499',b'MISSING 499'),(b'CONTACT frame=2 ',b'OMITTED frame=2 ')]:
            assert old in data
            copy.write_bytes(data.replace(old,new,1))
            refused(copy,14)
        print('Baseline replay, four CLI comparisons, unverified log handling and seven negative tests passed.')
