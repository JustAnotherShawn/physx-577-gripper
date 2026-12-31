"""Verify the recorded PhysX #577 study. This does not simulate new frames. Assisted by Codex"""
from pathlib import Path
import csv
import hashlib
import subprocess
import sys

root=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def check_manifest():
    items=set()
    for row in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        h,name=row.split('  ',1)
        path=Path(name)
        if path.is_absolute() or '..' in path.parts or name in items or sha(root/path)!=h:
            raise ValueError(name)
        items.add(name)
    print(f'Checked {len(items):,} files against SHA256SUMS.',flush=True)

def calculations():
    count=0
    with (root/'experiments/tables.csv').open(encoding='utf8',newline='') as f:
        for row in csv.DictReader(f):
            p=root/'experiments'/row['study']/row['table']
            if row['sha256']!=sha(p):
                raise ValueError(p)
            with p.open(encoding='utf-8-sig',newline='') as table:
                if sum(1 for _ in csv.reader(table))!=1+int(row['data_rows']):
                    raise ValueError(p)
            count+=1
    print(f'Checked digests and row counts on {count} supplementary tables.',flush=True)
    for folder,script in [('correction-limit','response/check_setter.py'),('geometry','verify.py'),
                          ('handbook','verify.py'),('findings','verify.py'),('guides','evidence/verify.py')]:
        print(f'Checking {folder} …',flush=True)
        result=subprocess.run([sys.executable,'-B','-X','utf8',script],cwd=root/folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        lines=result.stdout.decode('utf8',errors='replace').strip().splitlines()
        if result.returncode:
            print('\n'.join(lines))
            result.check_returncode()
        if lines:print(lines[-1],flush=True)

if __name__=='__main__':
    if not __debug__ or sys.version_info<(3,11):
        raise SystemExit('Run with Python 3.11+ and assertions enabled.')
    check_manifest()
    calculations()
    print('Recorded results reproduced. The five loaded grasp failures remain.')
