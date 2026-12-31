"""Optional local reconstruction of lab source panes. Assisted by Codex"""
import argparse,base64,gzip,hashlib,json,shutil,zipfile
from pathlib import Path

here=Path(__file__).resolve().parent
expected='96db0b382f107d68b068ca763c4edbbd92dd19778992f9748fdcec8ff65b1dec'
def sha(b):return hashlib.sha256(b).hexdigest()
def main(attachment,dest):
    if sha(attachment.read_bytes())!=expected:raise ValueError('Expected the original physx-10mm-repro.zip attached to issue 577.')
    if dest.exists():raise ValueError('Specify a new, empty destination outside this checkout.')
    with zipfile.ZipFile(attachment)as z:
        sources={Path(n).name:z.read(n).decode().splitlines(True) for n in z.namelist() if Path(n).name in ('plate_10p00mm.usda','main.cpp')}
    inputs={}
    for digest,edit in json.loads((here/'lab-edits.json').read_text(encoding='utf-8')).items():
        lines=sources[edit['base']]
        text=''.join(c if isinstance(c,str) else ''.join(lines[c[0]:c[1]]) for c in edit['commands'])
        if sha(text.encode())!=digest:raise ValueError('Reconstructed input does not match the recorded source.')
        inputs[digest]=text
    dest.mkdir(parents=True)
    names=set()
    for p in sorted(here.glob('PhysX-577-*.html')):
        if p.stem.endswith('-Replay'):
            shutil.copyfile(p,dest/p.name)
            continue
        s=p.read_text(encoding='utf-8')
        start=s.index('const DB=')+len('const DB=')
        db,end=json.JSONDecoder().raw_decode(s,start)
        count=0
        for row in db['fs']:
            name=row[0][0];digest=row[0][-1]
            if not name.startswith('lab/') or digest not in inputs:continue
            names.add(name)
            data=[inputs[digest],[],[],[]]
            row[2]=base64.b64encode(gzip.compress(json.dumps(data).encode(),mtime=0)).decode()
            count+=1
        if count!=(29 if p.stem.endswith('Trace-Guide')else 36):raise ValueError(p.name)
        body=json.dumps(db,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        (dest/p.name).write_bytes((s[:start]+body+s[end:]).encode())
        print(p.name,count,'lab listings reconstructed')
    if len(names)!=36:raise ValueError('Missing lab listings')
    print(len(names),'distinct lab paths verified. Open the seven pages in the new folder.')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('attachment',type=Path)
    cli.add_argument('destination',type=Path)
    args=cli.parse_args()
    main(args.attachment,args.destination)
