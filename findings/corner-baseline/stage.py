"""Stage the published data subset after checking its historical manifest. Assisted by Codex."""
from pathlib import Path
from hashlib import sha256
from sys import argv
base = Path(__file__).resolve().parent
key = 'plusX_250_moving'
tags = ('control','0511','063','064','v3','v4','v5')
sources = ['pc/analyse.py','pc/sweep.py','pc/geometry.py','measurements/impact.csv'] + [f'pc/{v}/impact/{key}-1.log' for v in tags]
pin = 'e2b6c0acd201401878d6d62eac59198529dd6fa31723ce3b5c6186da4a21fd19'
def verify(source=base/'inputs',stage=False):
    raw = (source/'SHA256SUMS').read_bytes()
    assert sha256(raw).hexdigest() == pin
    hashes = {p:h for h,p in (line.split('  ',1) for line in raw.decode().splitlines())}
    selected = {'SHA256SUMS':raw}
    for name in hashes if stage else sources:
        data = (source/name).read_bytes()
        assert sha256(data).hexdigest()==hashes[name],name
        if name in sources:
            selected[name] = data
    assert set(selected) == {'SHA256SUMS',*sources}
    if stage:
        for name,data in selected.items():
            dest = base/'inputs'/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as f: f.write(data)
    print('Checked',len(hashes) if stage else len(sources),'files against pinned manifest')
    return hashes
if __name__=='__main__':
    verify(Path(argv[1]),True) if len(argv)==2 else verify()
