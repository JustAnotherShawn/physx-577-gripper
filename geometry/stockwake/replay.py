"""Check the archived stock load onset and adjacent controls. Assisted by Codex."""
from pathlib import Path
from hashlib import sha256
import csv,json,math,struct,io,sys
if not __debug__:raise SystemExit('Use Python without -O')
root=Path(__file__).resolve().parent
inp=root/'inputs'
def digest(p):return sha256(p.read_bytes()).hexdigest()
assert digest(inp/'index.csv')=='1de14ebcfaf0eabc1d66c9312bcb872100b3dcb3e8013708a35119a18cb84274'
rows=list(csv.DictReader((inp/'index.csv').open()))
stock='f37d026a34006c33c2f8e4849fb69de01be1d1362cefb90295372f30b8ed56da'
def initial_gap(lines,state,load):
    # Cooked box SAT from rounded plate and prismatic jaw coordinates.
    v={'plate':[],'left':[],'right':[]}
    for line in lines:
        if not line.startswith('BITS -1 '):continue
        s=line.split()
        if s[3]=='vertex':v[s[2]].append(struct.unpack('>fff',bytes.fromhex(''.join(s[-3:]))))
    assert all(len(g)==8 for g in v.values())
    assert max(t[0] for t in v['left'])==min(t[0] for t in v['right'])==0
    q=list(map(float,load.split()[-4:]))
    x,y,z,w=(a/math.hypot(*q) for a in q)
    R=((1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)),
       (2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)),
       (2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)))
    def dot(a,b):return sum(x*y for x,y in zip(a,b))
    def cross(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
    def plus(a,b):return tuple(x+y for x,y in zip(a,b))
    plate=[plus(state['position'],[dot(row,t) for row in R])for t in v['plate']]
    A=list(zip(*R));B=[(1,0,0),(0,1,0),(0,0,1)]
    axes=A+B+[cross(a,b) for a in A for b in B]
    def gap(i,name):
        line,=[l for l in lines if l.startswith(f'BITS -1 {name} pose ')]
        pose=struct.unpack('>13f',bytes.fromhex(''.join(line.split()[4:])))
        assert pose[3:7]==(0,0,0,1)
        jaw=[plus((-state['q'][i],pose[1],pose[2]),t) for t in v[name]]
        def separation(n):
            p=[dot(t,n)for t in plate];j=[dot(t,n)for t in jaw]
            return max(min(p)-max(j),min(j)-max(p))/math.hypot(*n)
        return max(separation(n)for n in axes if math.hypot(*n)>1e-12)*1e6
    return gap(0,'left'),gap(1,'right')

data=[];streams=[]
for item in rows:
    p=inp/item['log']
    assert digest(p)==item['sha256']
    if item['arm'] in ('regression','swap'):assert item['loaded_file_sha256']==stock
    lines=p.read_text().splitlines()
    bits=[l for l in lines if l.startswith('BITS -1 ')]
    st=[l for l in lines if l.startswith('STATE ')]
    states=[json.loads(l[6:]) for l in st]
    loads=[l for l in lines if l.startswith('LOAD ')]
    assert [s['frame'] for s in states]==list(range(500))
    assert [int(l.split()[1]) for l in loads]==([] if item['arm']=='swap' else list(range(500)))
    streams.append((bits,st,loads))
    pre,post=states[249:251]
    assert pre['t']==1 and post['t']==1.004
    def quiet(s):return not any(s['velocity']) and s['angularSpeed']==0 and s['contacts']==0
    last=max((s['frame'] for s in states[:250] if s['contacts']),default=-1)
    deep=next((s['frame'] for s in states if s['contacts'] and s['minSeparation']<-.005),'')
    gap=initial_gap(lines,pre,loads[249]) if loads else ('','')
    if loads and quiet(pre):assert min(gap)>-10
    r=dict(arm=item['arm'],case=item['case'],last_pre_report=last,
           quiet_202_249=int(all(quiet(t) for t in states[202:250])),
           opening249_mm=(pre['q'][0]-pre['q'][1])*1000,
           gap_left_um=gap[0],gap_right_um=gap[1],
           first_below_minus5=deep,points250=post['contacts'],
           report250_mm=post['minSeparation']*1000 if post['contacts'] else '',
           sum250_Ns=loads[250].split()[2] if loads else '',
           vx250_mps=post['velocity'][0],spin250_rad_s=post['angularSpeed'])
    data.append(r)
    if sys.argv[1:]!=['--emit']:print(item['arm'],item['case'],deep,gap,r['report250_mm'],r['vx250_mps'])
for i in (0,1):
    assert data[i]['first_below_minus5']==250 and data[i]['quiet_202_249']
    assert rows[i]['scene_sha256']==rows[i+4]['scene_sha256']
    assert streams[i][0]==streams[i+4][0] and streams[i][1][:250]==streams[i+4][1][:250]
    assert data[i+4]['first_below_minus5']=='' and data[i+4]['points250']==0
assert streams[0][1:]==streams[1][1:]
def differences(i,j):
    a,b=streams[i][0],streams[j][0]
    assert len(a)==len(b)
    return [(x.split()[2],k) for x,y in zip(a,b)
            for k,(c,d) in enumerate(zip(x.split()[4:],y.split()[4:])) if c!=d]
assert differences(0,2)==[('plate',6),('left',4),('left',6),('right',4),('right',6)]
assert differences(1,2)==[('plate',6),('left',4),('right',4)]
assert all(' mass ' in x for x,y in zip(streams[0][0],streams[2][0]) if x!=y)
assert len({rows[i]['exe_sha256'] for i in (0,1,2,3,6)})==1
assert len({rows[i]['scene_sha256'] for i in (2,6,7)})==1
assert streams[2][0]==streams[6][0]==streams[7][0]
assert data[2]['first_below_minus5']==135 and data[6]['first_below_minus5']==250
assert streams[3][1][249]==streams[6][1][249] and streams[3][2][249]!=streams[6][2][249]
assert data[3]['first_below_minus5']==data[7]['first_below_minus5']==''
for channel in (1,2):
    assert streams[6][channel][:250]==streams[7][channel][:250]
    assert streams[6][channel][250]!=streams[7][channel][250]
s=io.StringIO()
w=csv.DictWriter(s,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
p=root/'comparison.csv'
if sys.argv[1:]==['--emit']: print(s.getvalue(),end='')
else:
    saved=list(csv.DictReader(p.open()))
    assert len(saved)==len(data)
    for a,b in zip(saved,data):
        for k,v in b.items():
            if str(v)!=a[k]:assert math.isclose(float(a[k]),float(v),abs_tol=1e-8,rel_tol=1e-12)
