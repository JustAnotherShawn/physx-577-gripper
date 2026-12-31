"""Validate the frozen yaw reference subset before import. Assisted by Codex."""
from hashlib import sha256
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
ref=here/'reference'
arms=('stock','v5')
modes=(14,15)
log_name='original_10-1.log'
pin='a1847cc431c866c8caed2140132c2afbf9b3fa357fee4c5179604cc8b5e2c8cb'
def folder(arm,n):
    return Path('raw')/f'challenge-{arm}-{n}'

def sha(p):return sha256(p.read_bytes()).hexdigest()
def files():
    yield from map(Path, ('evaluate.py','check.py','torque.py','protocol.md',
                           'PhysX-Apache-2.0.md','PhysX-LICENSE.md'))
    for arm in arms:
        for suffix in ('','-screen','-torque','-steps'):
            yield Path(f'{arm}{suffix}.csv')
        for n in modes:
            for f in (log_name,'loaded-modules.csv'):
                yield folder(arm,n)/f

def verify(source=ref,stage=False):
    if not __debug__:raise SystemExit('Run without -O to enable integrity checks')
    manifest=source/'SHA256SUMS'
    assert sha(manifest)==pin,'wrong challenge manifest'
    checks={Path(path):digest for digest,path in
            (l.split('  ',1) for l in manifest.read_text().splitlines())}
    for p in checks if stage else files():
        assert sha(source/p)==checks[p],p
    if stage:
        ref.mkdir()
        for p in (*files(),Path('SHA256SUMS')):
            (ref/p).parent.mkdir(parents=True,exist_ok=True)
            (ref/p).write_bytes((source/p).read_bytes())
        verify()
    return checks

if __name__=='__main__':
    if len(sys.argv)==2: verify(Path(sys.argv[1]),True)
    else:verify()
    print('Verified all',len(list(files())),'selected files against the public manifest')
