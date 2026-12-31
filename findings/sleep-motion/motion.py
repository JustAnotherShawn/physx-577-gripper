"""Independent jaw-relative motion audit. Assisted by Codex"""
from pathlib import Path
from itertools import product
import csv, math, hashlib, json, struct
home=Path(__file__).resolve().parent
PINS={
    'rot':'51fd3617e6567f2e890d38973d554369715543d9ee6df520109d5252c67718fa',
    'bias':'cb7b117b8a2daf9a88fcdbf5f2a928bda963e6cc1c54e401dcfddbb5ae7e58b8',
    'keep_rot':'ec0ded3af7e66e3400af6165182a3cb79d40fc95b4a1dca40b971ef091417489',
    'keep_bias':'bbd6c2861e7cf5b0cea90228974a52eda57cbf92435eacd0c203923b6218a352'}
assert __debug__
CASES=list(product((0,1),range(3)))
BODIES=('plate','left','right')
CUT=(.5,1.,2.)
def read(name):
    pin=PINS[name]
    root=home/'input'/name
    raw=(root/'output.log').read_bytes()
    t=json.loads((root/'verified.json').read_bytes())
    assert t['verified']and t['output_sha256']==pin==hashlib.sha256(raw).hexdigest()
    lines=raw.decode('utf-8-sig').splitlines()
    n=0;r={}
    for g,m in CASES:
        assert lines[n]==f'GRIP_BEGIN {g} {m}'
        end=lines.index(f'GRIP_END {g} {m}',n)
        r[g,m]=lines[n+1:end];n=end+1
    assert n==len(lines)
    return r,t
def unpack(b):return struct.unpack('>'+str(len(b))+'f',bytes.fromhex(''.join(b)))
def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))
def sub(x,y):return tuple(a-b for a,b in zip(x,y,strict=True))
def step(x,n,d):return tuple(a+b*d for a,b in zip(x,n,strict=True))
def axes(p):
    norm=math.hypot(*p[3:7]);assert abs(norm-1)<1e-5
    x,y,z,w=[v/norm for v in p[3:7]]
    return ((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),
            (2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),
            (2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
def parse(lines):
    poses={};wc={};loaded={};hulls={b:[]for b in BODIES}
    for t in lines:
        if t.startswith('BITS '):
            _,i,b,k,*words=t.split()
            if b not in BODIES:continue
            if k=='pose':poses[int(i),b]=tuple(words[:7])
            if k=='vertex':hulls[b].append(unpack(words[2:]))
            if k=='shape':
                assert words[:2]==['0','5']
                assert unpack(words[4:18])==(0,0,0,0,0,0,1,1,1,1,0,0,0,1)
        if t.startswith('WAKE '):
            _,i,phase,*parts=t.split()
            wc[int(i),phase]=tuple(map(float,parts))
        if t.startswith('NORMAL '):
            _,i,_,side,val,*_=t.split()
            if float(val)>0:loaded.setdefault(int(i),set()).add(int(side))
    limits={}
    for b,verts in hulls.items():
        a=tuple(tuple(sorted(set(v)))for v in zip(*verts))
        assert all(len(u)==2 for u in a) and set(product(*a))==set(verts)
        limits[b]=a
    assert len(poses)==1503 and len(wc)==1500
    return poses,wc,loaded,limits

def gaps(pose,hull,inset=.0001):
    # Local plate +Z points towards the left jaw. Shoot an inward ray in each jaw frame.
    p=pose['plate'];A=axes(p);n=A[2];out={};margins=[]
    assert n[0]<-.99
    for name,side,sign in [('left','L',1),('right','R',-1)]:
        J=pose[name];B=axes(J);direction=tuple(sign*u for u in B[0])
        zface=hull['plate'][2][int(sign>0)]
        assert abs(dot(direction,n))>.99
        # The bottom of the *plate* at nominal seating defines the low edge.
        zlow=.25+hull['plate'][0][0]-.13503+inset
        for yz,y in [('m',hull[name][1][0]),('p',hull[name][1][1])]:
            for hz,z in [('b',zlow),('t',hull[name][2][1])]:
                assert hull[name][2][0]<=z<=hull[name][2][1]
                x=hull[name][0][int(sign>0)]
                u=step(step(step(J[:3],B[0],x),B[1],y),B[2],z)
                g=(zface-dot(sub(u,p[:3]),n))/dot(direction,n)
                v=sub(step(u,direction,g),p[:3])
                assert abs(dot(v,n)-zface)<1e-14
                for k in (0,1):
                    c=dot(v,A[k]);lo,hi=hull['plate'][k];margins.extend([c-lo,hi-c])
                out[side+yz+hz]=1e6*g
    assert min(margins)>0,min(margins)
    return out,1e6*min(margins),math.atan2(n[2],-n[0])*1e6

def spread(values):return max(values)-min(values)
def motion(samples,lo,hi):
    return max(spread([samples[i][0][key]for i in range(lo,hi+1)])for key in samples[lo][0])
def cases(inset=.0001):
    runs={};proof={}
    for name in PINS:runs[name],proof[name]=read(name)
    for module in ('rot','bias'):
        pair='keep_'+module
        assert proof[module]['loaded_gpu_sha256']==proof[pair]['loaded_gpu_sha256']
        for g,m in CASES:
            orig=runs[module][g,m];kept=runs[pair][g,m]
            if g==0:assert orig==runs['rot'][g,m] and kept==runs['keep_rot'][g,m]
            def pre(x):return x[:next(j for j,t in enumerate(x)if t.startswith('WAKE 210 PRE '))+1]
            assert pre(orig)==pre(kept)
            a,w,l,h=parse(orig);b,v,r,k=parse(kept);assert h==k
            zero=next(i for i in range(250)if w[i,'POST'][:4]==(0,0,0,0))
            assert w[zero+1,'POST'][:4]==(1,0,1,0)
            assert all(a[i,n]==b[i,n] for i in range(zero+2)for n in BODIES)
            assert all(a[i,n]==a[zero+1,n] for i in range(zero+1,250) for n in BODIES)
            assert all(w[i,'POST'][:4]==(1,0,1,0) for i in range(zero+1,250))
            assert all(l.get(i)=={1,2} for i in range(zero-7,zero+1))
            assert all(r.get(i)=={1,2} for i in range(zero-7,250))
            assert all(abs(v[210,'INPUT'][j]-.34)<1e-7 for j in [1,3])
            assert all(v[i,'POST'][::2][:2]==(0,0) and v[i,'POST'][4:]==(0,0,0) for i in range(zero-7,250))
            def measure(x,i):return gaps({n:unpack(x[i,n])for n in BODIES},h,inset)
            samples={i:measure(b,i) for i in range(zero-7,250)}
            assert all(samples[i]==measure(a,i)for i in range(zero-7,zero+1))
            yield module,g,m,zero,samples

def departure(x,j,stop):
    return max(abs(x[i][0][k]-x[j][0][k])for k in x[j][0]for i in range(j,stop+1))

def measure(x,z,meta):
    rows=[]
    for end in range(z,242):
        interval=range(end-7,end+1)
        ranges={key:spread([x[i][0][key]for i in interval])for key in x[end][0]}
        peak=max(ranges,key=ranges.get)
        centers={j:spread([sum(v for k,v in x[i][0].items()if k[0]==j)/4 for i in interval])for j in ('L','R')}
        rows.append(dict(**meta,zero=z,offset=end-z,first=end-7,last=end,
            motion_um=ranges[peak],peak_site=peak,center_motion_um=max(centers.values()),
            pitch_proxy_um=.04103*spread([x[i][2]for i in interval]),
            **{k+'_range_um':v for k,v in ranges.items()},
            next8_from_now_um=motion(x,end,end+8),next8_only_um=motion(x,end+1,end+8),
            departure_now_um=departure(x,end,249),departure_after_step_um=departure(x,end+1,249),
            **{f'flag_{cut:g}um':int(ranges[peak]>cut)for cut in CUT}))
    return rows

def summary(landmarks):
    for offset in (0,8,14):
        rows=[r for r in landmarks if r['offset']==offset and not r['duplicate_cpu']]
        assert len(rows)==9
        for cut in CUT:
            for outcome in ('next8_from_now_um','departure_after_step_um'):
                for limit in sorted({cut,.5}):
                    counts={'TP':0,'FP':0,'FN':0,'TN':0}
                    for r in rows:
                        flag=r['motion_um']>cut
                        hit=r[outcome]>limit
                        counts[('T'if flag==hit else 'F')+('P'if flag else 'N')]+=1
                    yield dict(offset=offset,screen_um=cut,outcome=outcome,limit_um=limit,
                               flagged=counts['TP']+counts['FP'],**counts)

def save(name,rows):
    with (home/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)

def run():
    rolling=[];points=[];sensitivity=[]
    for module,g,m,z,x in cases():
        meta=dict(module=module,gpu=g,tilt=m,duplicate_cpu=int(module=='bias'and g==0))
        rolling.extend(measure(x,z,meta))
        for i,(sites,margin,pitch) in x.items():
            points.append(dict(**meta,frame=i,original_through_zero=int(i<=z),same_as_frozen_call=int(i==z+1),
                plate_margin_um=margin,pitch_urad=pitch,**{k+'_gap_um':v for k,v in sites.items()}))
    checks=[r for r in rolling if r['offset']in (0,8,14)]
    assert len(checks)==36
    for inset_um in (50,100,250):
        for module,g,m,z,x in cases(inset_um*1e-6):
            for row in checks:
                if (row['module'],row['gpu'],row['tilt'])!=(module,g,m):continue
                end=row['last'];v=motion(x,end-7,end)
                sensitivity.append(dict(module=module,gpu=g,tilt=m,end=end,inset_um=inset_um,
                    min_margin_um=min(t[1]for t in x.values()),motion_um=v,
                    same_flags=int(all((v>cut)==(row['motion_um']>cut) for cut in CUT))))
    saves=dict(sites=points,rolling=rolling,checks=checks,thresholds=list(summary(checks)),sensitivity=sensitivity)
    for k,v in saves.items():save(k,v)
    print('Four verified logs. Paired normal impulses in all inspected active calls. Frozen poses match through first sleep.')
    print('Minimum margin (um)',min(r['plate_margin_um']for r in points))
    print('Inset sensitivity changes',sum(not r['same_flags'] for r in sensitivity))
    print('module gpu tilt | zero, +8, +14 | departure from first sleep through POST 249 (um)')
    for i in range(0,len(checks),3):
        a,b,c=checks[i:i+3]
        if not a['duplicate_cpu']:
            print(a['module'],a['gpu'],a['tilt'],*(f"{v['motion_um']:.4f}"for v in (a,b,c)),f"{a['departure_after_step_um']:.4f}")
if __name__=='__main__':run()
