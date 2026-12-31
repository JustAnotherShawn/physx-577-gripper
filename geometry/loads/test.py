"""Exercise the loaded-grasp CLI against exact archived fixtures. Assisted by Codex"""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import subprocess
import sys
import check

def run(*argv, bad=False):
    p = subprocess.run([sys.executable,'-B',str(check.HOME/'check.py'),*map(str,argv)],
                       capture_output=True,text=True)
    assert (p.returncode!=0)==bad,(argv,p.stdout,p.stderr)
    return p.stdout

def main():
    with TemporaryDirectory(dir=check.HOME) as d:
        root = Path(d)
        cand,stock = root/'candidate',root/'stock'
        cand.mkdir()
        stock.mkdir()
        for p in (check.HOME/'fixtures').glob('*/*'):
            record=p.relative_to(check.HOME/'fixtures').as_posix()
            if record.startswith(('control/','v5/')):
                dest = stock if record.startswith('control/') else cand
                (dest/Path(record).name).write_bytes(p.read_bytes())
        out = root/'review.csv'
        run(stock,'--gpu-sha256',check.STOCK,'--csv',out)
        rows = list(csv.DictReader(out.read_text().splitlines()))
        new = [r for r in rows if r['arm']=='candidate']
        assert len(new)==5 and all(r['same_archived_stock']=='1' and r['proof']=='gpu_checked' for r in new)
        v5 = [r for r in rows if r['arm']=='v5']
        assert len(v5)==5 and all(r['load_two_sided']=='50' and float(r['support_pct'])>99.93 for r in v5)
        assert [int(r['any_clear_50nm']) for r in v5]==[0,22,22,0,0]
        assert all(r['both_clear_50nm']=='0' for r in v5)
        run(stock,'--gpu-sha256','0'*64,bad=True)             # unexpected module
        run(cand,'--gpu-sha256',v5[0]['gpu_sha256'],bad=True) # alternate host needs a matching stock
        run(root,bad=True)                                    # real records on distinct hosts
        for branch in (cand,stock):
            (branch/'loaded-modules.csv').unlink()
        run(root,'--gpu-sha256',v5[0]['gpu_sha256'],bad=True)
        run(root,'--csv',root/'paired.csv')
        run(cand,'--stock',stock,'--csv',root/'explicit.csv')
        assert (root/'paired.csv').read_bytes()==(root/'explicit.csv').read_bytes()
        paired = list(csv.DictReader((root/'paired.csv').read_text().splitlines()))
        assert len(paired)==20
        assert all(r['same_v5']=='1' for r in paired if r['arm']=='candidate')
        assert all(r['same_archived_stock']=='1' for r in paired if r['arm']=='paired_stock')
        plus = cand/'tiltY_0p25_10-1.log'
        raw = plus.read_bytes()
        plus.write_bytes((cand/'tiltY_m0p25_10-1.log').read_bytes())
        run(cand,bad=True)                                      # same tilt magnitude, reversed sign
        plus.write_bytes(raw.replace(b'LOAD 251 ',b'MISSING 251 '))
        run(cand,bad=True)                                      # truncated load record
        plus.write_bytes(raw.replace(b'BITS -1 plate pose 3be56042',b'BITS -1 plate pose 3be56041'))
        run(cand,bad=True)                                      # single-word setup change
        plus.unlink()
        run(cand,bad=True)
        run(cand,'--partial')
    print('Archive, pairing, partial runs, output equality and rejection controls passed.')

if __name__=='__main__':
    main()
