from pathlib import Path
import hashlib,base64,struct,math,collections,re,json,csv
here=Path(__file__).resolve().parent
work=here.parent
runs=work/'runs';rb=next(runs.glob('*Z-row-0'))
meta=json.loads((rb/'push.json').read_text())
fields=meta['fields']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(rb/'push.patch')==meta['patch_sha256']
def repair(orig):
    def amend(m):
        k,row=m.groups()
        if '\n' not in row:return m.group()
        p=re.match(r'(^[0-9a-f ]+?)((?:\[Warning\]|ENDSTEP|BITS).*\n)( [0-9a-f ]+)$',row,re.S)
        assert p
        a,host,b=p.groups()
        if k=='J' and '[Warning]' in host:
            mid=re.search(r'BITS -1 link7 vertex 0 7 bcc8b43((?: [0-9a-f]{8}){8})9 bce56042',host)[1]
            a+=mid
            host=host.replace(mid,'',1)
        return host+'J577 '+k+' '+a+b+' ZJ'
    return re.sub(r'J577 (\w) (.*?) ZJ',amend,orig,flags=re.S)

def decode(x):
    return struct.unpack('>'+str(len(x))+'f',bytes.fromhex(''.join(x)))
def hrows(host,tag):
    return [l for l in host.splitlines() if l.startswith(tag+' ')]
def extract(mode):
    d,=runs.glob('*Z-row-'+str(mode))
    verify=json.loads((d/'verification.json').read_text())
    file=d/'original_10-1.log'
    if sha(file)!=verify['raw_sha256']:
        mask={a.split()[1]:a.split()[0]for a in (d/'files.sha256').read_text().splitlines()}
        assert sha(file)==mask[file.name]
    for f in ('push.json','push.patch'):assert sha(d/f)==sha(rb/f)
    with (d/'loaded-modules.csv').open(newline='') as f:m,=csv.DictReader(f)
    assert m['loaded_file_sha256']==m['expected_sha256']==verify['gpu'] and m['verified']=='True' and m['gpu_enabled']=='1'
    assert m['exit_code']=='0' and m['frame_count']=='23' and m['exe_sha256']==verify['exe'] and m['scene_sha256']==verify['scene']
    orig=repair(file.read_text(errors='replace'))
    mat=list(re.finditer(r'J577 (\w) ((?:[\da-f]{8} )+)ZJ\n?',orig))
    assert len(mat)==orig.count('J577')==orig.count('ZJ')==28887
    assert collections.Counter(x[1] for x in mat)==collections.Counter(verify['markers'])
    starts=[i for i,x in enumerate(mat) if x[1]=='P'and mat[i-1][1]!='P']
    assert len(starts)==23 and starts[0]==1170
    assert ''.join(x[1] for x in mat[:1170])=='MJJ'*390
    rows={}
    for n,x in enumerate(mat):
        tok=x[2].split()
        vals=decode(tok)
        assert all(math.isfinite(v) for v in vals)
        rows[n]=dict(zip(fields[x[1]],vals,strict=True))
    host=re.sub(r'J577 (\w) ((?:[\da-f]{8} )+)ZJ\n?', '',orig)
    states=[json.loads(l[6:]) for l in hrows(host,'STATE')]
    intervals=[list(map(int,l.split()[1:]))for l in hrows(host,'INTERVAL')]
    assert [x['frame']for x in states]==list(range(23)) and len(intervals)==23
    contacts=collections.defaultdict(list)
    for l in hrows(host,'CONTACT'):
        match=re.match(r'CONTACT frame=(\d+) local=\(([^)]+)\) normal=\(([^)]+)\) sep=([^ ]+) impulse=\(([^)]+)\)',l)
        i,pt,n,s,j=match.groups()
        contacts[int(i)].append(dict(nx=float(n.split(',')[0]),gap=float(s),j=math.hypot(*map(float,j.split(','))),raw=l))
    out=[]
    for z,(start,end) in enumerate(zip(starts,starts[1:]+[len(mat)])):
        idx,us,dt=intervals[z]
        assert idx==z and dt==(250 if z<3 else 5) and us==(z*250 if z<3 else 750+5*(z-3))
        unit='ANRNRNRNRFFVMJJ' if z<3 else 'ANRNRFFVANRNRFFVMJJ'
        assert ''.join(x[1] for x in mat[start:end])=='PPPP'+unit*65
        asserts={}
        prep={}
        for i in range(start,start+4):
            x=rows[i]
            side='R' if x['normal.x']>0 else 'L'
            k=side+str(int(x['j']));assert k not in prep
            prep[k]=x
            assert abs(x['totalDt']*1e6-dt)<1e-4 and abs(x['stepDt']*64-x['totalDt'])<1e-10
        assert len(contacts[z])==states[z]['contacts']==4
        seen=set()
        for step in range(65):
            st=start+4+step*len(unit)
            order=[];t=rows[st]['elapsedTime'];sl=rows[st]['minPen']
            assert abs(t*1e6-dt*step/64)<.0004
            assert (sl==0)==(step==64)
            for i in range(st,st+len(unit)):
                rec=mat[i];kind=rec[1];x=rows[i]
                if 'elapsedTime'in x:assert x['elapsedTime']==t
                if 'minPen'in x:assert x['minPen']==sl
                if kind=='M':assert x['isVelocityIteration']==(step==64)
                if kind=='J':assert x['isVelIter']==(step==64)
                if kind!='N':continue
                k=('R' if x['normal.x']>0 else 'L')+str(int(x['i']))
                p=prep[k];order.append(k)
                assert p['normal.x']==x['normal.x'] and p['totalError']==x['separation'] and p['scaledBias']==x['biasCoefficient']
                assert x['appliedForce']==asserts.get(k,0)
                asserts[k]=x['newForce']
                assert math.isclose(x['sep'],max(sl,x['separation']+x['deltaBias']),rel_tol=2e-7,abs_tol=1e-13)
                assert math.isclose(x['biased'],min(-x['maxPenBias'],x['biasCoefficient']*x['sep']),rel_tol=2e-7,abs_tol=2e-6)
                assert math.isclose(x['newForce'],min(x['maxImpulse'],x['appliedForce']+max(x['tempDeltaF'],-x['appliedForce'])),rel_tol=2e-7,abs_tol=1e-8)
                if step==64:
                    matched=[j for j,c in enumerate(contacts[z]) if abs(c['nx']-p['normal.x'])<=1e-7 and abs(c['gap']-p['separation'])<5.1e-9]
                    assert len(matched)==1,(mode,z,k,matched)
                    ix=matched[0];assert ix not in seen;seen.add(ix)
                    contacts[z][ix]['key']=k
                    assert abs(contacts[z][ix]['j']-x['newForce'])<2e-6,(mode,z,k,contacts[z][ix]['j'],x['newForce'])
            assert order==(['L0','L1','L2','L3'] if z<3 else ['L0','L1','R0','R1'])
            assert rows[st+len(unit)-2]['linkID']==2 and rows[st+len(unit)-1]['linkID']==1
        binary=bytes.fromhex(''.join(m[2] for m in mat[start:end]))
        out.append(dict(us=us,dt=dt,unit=unit,firstOrdinal=start+1,records=base64.b64encode(binary).decode(),host=states[z],contacts=contacts[z]))
    untraced=(runs/verify['original']/'original_10-1.log').read_text(errors='replace')
    same={k:hrows(host,k)==hrows(untraced,k)[:len(hrows(host,k))] for k in ('STATE','CONTACT','BITS','INTERVAL','PUSH')}
    print(mode,d.name,verify['markers'],same)
    return dict(host=host,rows=rows,markers=[x[1] for x in mat],groups=out,hash=verify['raw_sha256'],run=d.name,push=hrows(host,'PUSH'),same=same,exe=verify['exe'],dll=verify['gpu'],scene=verify['scene'])

