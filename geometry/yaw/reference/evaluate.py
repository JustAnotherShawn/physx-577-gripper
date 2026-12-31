"""Decode the original body bits independently of the contact report. No SDK required."""
from pathlib import Path
import hashlib,struct,json,itertools,math,re,csv,sys
from collections import defaultdict
here=Path(__file__).resolve().parent
bodies=('plate','link7','link8')
names=['Rest L','Rest R','Short → long','Long → short','Rest LR','299 µm','301 µm','Slide','COM out, edge in','COM in, edge out','Strike L','Strike R','Leave L, hit R','Clear, still','Yaw +1°','Yaw −1°','2 µm in','2 µm clear','Oblique','Spin into contact']
clear={10,11,12,13,17,18,19}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(f,data):
    with f.open('w',newline='') as a:
        w=csv.DictWriter(a,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
def unpack(words):return struct.unpack('>'+str(len(words))+'f',bytes.fromhex(''.join(words)))
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def sub(a,b):return a[0]-b[0],a[1]-b[1],a[2]-b[2]
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def axes(p):
    n=math.hypot(*p[3:7]);assert abs(n-1)<.001
    x,y,z,w=[v/n for v in p[3:7]]
    return ((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),(2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),(2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
def shape(v):
    levels=[sorted(set(axis)) for axis in zip(*v)]
    assert set(v)==set(itertools.product(*levels)) and all(len(a)==2 for a in levels)
    return tuple((a+b)/2 for a,b in levels),tuple((b-a)/2 for a,b in levels)
def world(p,ax,r):return tuple(x+dot(col,r) for x,col in zip(p,zip(*ax)))
def gap(A,B):
    # OBB support-radius formulation, complete 15-axis family.
    a,p,h=A;b,q,k=B
    delta=sub(p,q);best=-1
    for axis in (*a,*b,*(cross(x,y) for x in a for y in b)):
        length=math.hypot(*axis)
        if length<1e-12:continue
        d=abs(dot(delta,axis))-sum(r*abs(dot(u,axis)) for r,u in zip(h,a))-sum(r*abs(dot(u,axis)) for r,u in zip(k,b))
        best=max(best,d/length)
    return 1000*best
def state(st,shapes,m):
    boxes=[];kinetic=[];centres=[]
    for name in bodies:
        p=st[name];mass=m[name];u=axes(p)
        assert mass[7:]==(0.,0.,0.,1.)
        center=world(p,u,mass[4:7]);centres.append(center)
        boxes.append((u,world(p,u,shapes[name][0]),shapes[name][1]))
        kinetic.append(.5*(mass[0]*dot(p[7:10],p[7:10])+sum(i*dot(ax,p[10:])**2 for i,ax in zip(mass[1:4],u))))
    return kinetic,centres,[gap(boxes[0],x) for x in boxes[1:]]
def decode(path):
    data=path.read_text(errors='replace').splitlines()
    st=defaultdict(dict);m={};v=defaultdict(list);imp=defaultdict(list);iv=[];states=[];end=[]
    for line in data:
        if line.startswith('BITS '):
            _,step,body,key,*parts=line.split()
            if key=='pose':
                assert body not in st[int(step)]
                p=unpack(parts);assert len(p)==13 and all(math.isfinite(x) for x in p)
                st[int(step)][body]=p
            if key=='mass':m[body]=unpack(parts)
            if key=='vertex':v[body].append(unpack(parts[2:]))
            if key=='shape':
                assert parts[:2]==['0','5'] and unpack(parts[4:18])==(0.,0.,0.,0.,0.,0.,1.,1.,1.,1.,0.,0.,0.,1.)
        if line.startswith('INTERVAL '):iv.append(tuple(map(int,line.split()[1:])))
        if line.startswith('ENDSTEP '):end.append(int(line.split()[1]))
        if line.startswith('CONTACT '):
            n=int(line.split()[1].split('=')[1]);vec=[float(z) for z in line.split('impulse=(')[1][:-1].split(',')]
            imp[n].append((math.hypot(*vec),float(line.split('normal=(')[1].split(',')[0])))
        if line.startswith('STATE '):states.append(json.loads(line.split(' ',1)[1]))
    assert set(v)==set(m)==set(bodies)
    assert len(iv)==len(states)==500 and end==list(range(500))
    assert all(n==i==f['frame'] and t==(iv[i-1][1]+iv[i-1][2] if i else 0) and len(imp[i])==f['contacts'] and abs(f['t']*1e6-t-us)<.51 for i,((n,t,us),f) in enumerate(zip(iv,states)))
    sh={k:shape(v[k]) for k in bodies}
    return data,st,sh,m,iv,imp,states
def measure(path,mode,build='v5',full=True):
    data,st,sh,m,iv,imp,states=decode(path)
    if full:
        tag,=[x.split() for x in data if x.startswith('EXTRA ')]
        assert int(tag[1])==mode and float(tag[-1])==0
        clock=int(tag[-2]);assert clock=={2:1,3:2,4:1}.get(mode,0)
        expected=([5]*50+[250]*19 if clock==1 else [250]*19+[5]*50)+[200]*19+[100]*412 if clock else [100]*500
        assert [a[2] for a in iv]==expected and sum(expected)==50000
        assert set(st)==set(range(-1,500))
    detail=[]
    for n in sorted(st):
        s=st[n];p=s['plate'];k,c,g=state(s,sh,m)
        us=0 if n<0 else sum(iv[n][1:])
        if n<0:orig=c[0]
        jL=sum(J for J,nx in imp[n] if nx<0);jR=sum(J for J,nx in imp[n] if nx>=0)
        sz=math.hypot(*p[10:])
        if n>=0:assert math.dist(states[n]['position'],p[:3])<2e-7 and abs(states[n]['angularSpeed']-sz)<max(1e-6,sz*1e-5)
        detail.append(dict(build=build,mode=mode,n=n,end_us=us,L_mm=g[0],R_mm=g[1],depth_mm=max(0.,-min(g)),plate_J=k[0],total_J=sum(k),spin=sz,wy=p[11],wz=p[12],vx=p[7],vy=p[8],L_Ns=jL,R_Ns=jR,COM_mm=1000*math.dist(orig,c[0]),maxjaw=max(abs(s[j][7]) for j in bodies[1:]),mimic_um=abs(s['link7'][0]+s['link8'][0])*1e6))
    a=detail[0];b=detail[1];last=detail[-1];peak=max(detail,key=lambda x:x['total_J'])
    assert (mode in clear)==(min(a['L_mm'],a['R_mm'])>0)
    first=next((x for x in detail if x['L_Ns']+x['R_Ns']>1e-7),None)
    def earliest(t):return next((x['end_us'] for x in detail if x['depth_mm']<=t),'')
    def biggest(t):return max(x[t] for x in detail)
    vel=st[-1]['plate'];contact_range=sorted([vel[7]+vel[11]*z for z in (-.151,-.10997)])
    if mode==8:assert max(contact_range)<0 and vel[7]>0
    if mode==9:assert min(contact_range)>0 and vel[7]<0
    initial='\n'.join(x for x in data if x.startswith('BITS -1 '))
    row=dict(build=build,mode=mode,label=names[mode],initial_L_mm=a['L_mm'],initial_R_mm=a['R_mm'],initial_J=a['total_J'],first_J=b['total_J'],peak_J=peak['total_J'],excess_J=peak['total_J']-a['total_J'],peak_us=peak['end_us'],first_impulse_end_us=first['end_us'] if first else '',first_L_Ns=first['L_Ns'] if first else 0.,first_R_Ns=first['R_Ns'] if first else 0.,first_within_1um=earliest(.001),first_clear_us=earliest(0),max_depth_mm=biggest('depth_mm'),end_depth_mm=last['depth_mm'],end_J=last['total_J'],peak_spin=biggest('spin'),end_spin=last['spin'],peak_COM_mm=biggest('COM_mm'),max_jaw_speed=biggest('maxjaw'),max_mimic_um=biggest('mimic_um'),initial_sha256=hashlib.sha256(initial.encode()).hexdigest())
    return row,detail
def audit(path,mode,build,hashGPU):
    assert sha(path/'main.cpp')=='2da47e65b45886738d916a94424c303269e57cd7c482055ae1cc0ba17dda1d10'
    mod,=list(csv.DictReader((path/'loaded-modules.csv').read_text(encoding='utf-8-sig').splitlines()))
    assert mod['exit_code']=='0' and mod['verified']=='True' and mod['nvcuda_seen']=='True' and int(mod['observations'])>0
    assert mod['loaded_file_sha256']==mod['expected_sha256']==hashGPU
    assert mod['scene_sha256']==sha(path/'original_10.usda')=='edf175cd59bb7a0162f71a0a94acaa2545c2c7e63ef8c796183a73e0e2bb716d'
    assert mod['frame_count']=='500' and mod['gpu_enabled']==mod['solver']=='1'
    return measure(path/'original_10-1.log',mode,build)
if __name__=='__main__':
    build=sys.argv[1] if len(sys.argv)>1 else 'v5'
    h='6135865a199046f66eeff29dfe19cdec8ffe17685d03892eb572fcc2be997ea6' if build=='v5' else 'f37d026a34006c33c2f8e4849fb69de01be1d1362cefb90295372f30b8ed56da' if build=='stock' else sys.argv[2]
    summary=[];states=[];prefix='challenge-'+build+'-'
    for i in range(20):
        folder=here/'raw'/f'{prefix}{i}'
        if not (folder/'verified.txt').exists():continue
        a,b=audit(folder,i,build,h)
        summary.append(a);states.extend(b)
        print(i,names[i],*(round(a[k],7) for k in ('initial_J','first_J','peak_J','end_depth_mm','end_J','peak_spin')),a['first_impulse_end_us'],a['first_clear_us'])
    if summary:
        save(here/f'{build}.csv',summary);save(here/f'{build}-steps.csv',states)
        print(len(summary),'cases',len(states)-len(summary),'intervals')
