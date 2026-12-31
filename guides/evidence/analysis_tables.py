"""Build the cross-stage and matched-control ledgers, using only the saved captures."""
from extract import *
def rfile(f):
 with f.open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def values(f):
 return [{k:float(v) if k not in ['body','side'] else v for k,v in x.items()} for x in rfile(out/f)]
jaw=collections.defaultdict(list)
for x in values('jaw-passes.csv'):jaw[(x['mode'],x['frame'],x['side'])].append(x)
def norm(body):
 return {'plate':'plate','link7':'left','link8':'right'}[body]
def rm(a,b):return abs(a-b)
dx=[];path=[]
for r in values('motion.csv'):
 m=r['mass_kg'];s=norm(r['body']);k=(r['mode'],r['frame']);v=r['start_vx_m_s']
 us=r['end_us']-r['start_us'];n=64
 left=jaw[k+('left',)];right=jaw[k+('right',)]
 assert len(left)==len(right)==65
 vec={};mix=[]
 if s=='plate':
  vec['incoming']=[v*m]+[0.]*64
  for label,rs in [('left',left),('right',right)]:
   for ch in ['normal','tangent']:vec[label+'_'+ch]=[-x[ch+'_Ns']for x in rs]
 else:
  side=jaw[k+(s,)]
  vec['incoming']=[v*m]+[0.]*64
  vec['entry']=[m*(side[0]['v_in_x']-v)]+[0.]*64
  for ch in ['normal','tangent','mimic','drive','speed_limit','travel_limit','joint_friction']:
   vec[ch]=[x[ch+'_Ns']for x in side]
 weight=[max(0,(64-i)/64)for i in range(65)]
 for ch,w in vec.items():
  dx.append(dict(mode=int(k[0]),frame=int(k[1]),body=r['body'],channel=ch,p_or_delta_Ns=sum(w),position_stage_Ns=sum(w[:64]),velocity_stage_Ns=w[-1],weighted_dx_um=sum(u*t for u,t in zip(w,weight))*us/m))
 d0=[w for w in dx[-len(vec):]]
 r['weighted_dx_um']=sum(w['weighted_dx_um']for w in d0)
 r['dx_error_um']=r['com_dx_um']-r['weighted_dx_um']
 r['p_error_Ns']=r['final_px_Ns']-sum(w['p_or_delta_Ns']for w in d0)
 start=r['start_px_Ns']
 running=0.
 for j in range(65):
  now=sum(w[j]for w in vec.values())
  running+=now
  if j==0:integrated=0
  if j<64:integrated+=running/m *us/n
  path.append(dict(mode=int(k[0]),frame=int(k[1]),body=r['body'],pass_index=j+1,weighted_pass_fraction=weight[j],net_change_Ns=now-(start if j==0 else 0),estimated_px_Ns=running,estimated_vx_m_s=running/m,cumulative_dx_um=integrated))
 assert abs(integrated-r['weighted_dx_um'])<1e-8
 if k[0]==0 and k[1] in [19,20]:
  print(int(k[1]),s,'dx and p',[(x['channel'],round(x['weighted_dx_um'],6),round(x['p_or_delta_Ns'],6))for x in d0],r['dx_error_um'],r['p_error_Ns'])
 mix.append(r)
 if 'allmot'not in globals():allmot=[]
 allmot.append(r)
save('positions.csv',allmot);save('weighted.csv',dx);save('path.csv',path)
print('max dx and p error by body')
for s in ['plate','link7','link8']:
 print(s,max(abs(r['dx_error_um']) for r in allmot if r['body']==s),max(abs(r['p_error_Ns']) for r in allmot if r['body']==s))
def loadarm(s):
 d,=root.glob('*Z-'+s)
 text=(d/'original_10-1.log').read_text(errors='replace').splitlines()
 pose={};mass={}
 for line in text:
  if line.startswith('BITS '):
   a=line.split()
   if a[3]=='pose':pose[int(a[1]),a[2]]=floats(a[4:])
   if a[3]=='mass':mass[a[2]]=floats(a[4:])
 return d,text,pose,mass
def lh(v):return hashlib.sha256(('\n'.join(v)+'\n').encode()).hexdigest()
allchecks=[]
for series,modes in [('passes',[0,1,2,4,8,16,32,64,128]),('stick',range(8)),('level',range(13)),('push',range(9))]:
 for j in modes:
  nm=series+'-'+str(j);d,txt,st,mass=loadarm(nm)
  rec=rfile(d/'loaded-modules.csv')[0];assert rec['verified']=='True' and rec['frame_count']=='500'
  assert rec['loaded_file_sha256']=='6135865a199046f66eeff29dfe19cdec8ffe17685d03892eb572fcc2be997ea6'
  for frame in [19,20,21]:
   entry=dict(test=series,mode=j,run=d.name,frame=frame,start_us=830+5*(frame-19))
   end=st[frame,'plate'];pre=st[frame-1,'plate'];ms=mass['plate']
   for label,id in [('input',frame-1),('output',frame)]:
    poses=[l for l in txt if l.startswith('BITS '+str(id)+' ')and ' pose 'in l]
    assert len(poses)==3
    entry[label+'_state_sha256']=lh(poses)
    entry[label+'_pose_sha256']=lh([' '.join(x.split()[2:11])for x in poses])
   a=next(l for l in txt if l.startswith('INTERVAL '+str(frame)+' ')).split()
   assert int(a[2])==entry['start_us'] and int(a[3])==5
   entry.update(plate_com_dx_um=1e6*(center(end,ms[4:7])-center(pre,ms[4:7])),plate_vx=end[7],plate_delta_px_Ns=(end[7]-pre[7])*ms[0],plate_spin=math.hypot(*end[10:13]),left_dx_um=(st[frame,'link7'][0]-st[frame-1,'link7'][0])*1e6,left_vx=st[frame,'link7'][7])
   for label,sg in [('left',-1),('right',1)]:
    pts=[row for row in txt if row.startswith('CONTACT frame='+str(frame)+' ') and sg*float(row.split('normal=(')[1].split(',')[0])>.5]
    entry[label+'_normal_Ns']=sum(math.hypot(*map(float,p.split('impulse=(')[1].split(')')[0].split(','))) for p in pts)
   entry['device_count']=''
   if series=='passes' and j in [1,8,64]:
    folder,=root.glob('*Z-passrow-'+str(j));record=next(r for r in rfile(folder/'device-passes.csv') if int(r['frame'])==frame)
    counts=record['right_velocity'];assert int(counts)==(j if frame==20 else 1)
    assert int(record['right_position'])==64
    entry['device_count']=counts
   allchecks.append(entry)
save('controls.csv',allchecks)
ps=[x for x in allchecks if x['test']=='passes' and x['frame']==20]
assert len({x['input_state_sha256']for x in ps})==1
print('pose groups',[(x['mode'],x['output_pose_sha256'][:8],round(x['plate_vx'],5),round(x['plate_delta_px_Ns'],5)) for x in ps])

