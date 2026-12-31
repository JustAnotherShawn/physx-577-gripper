"""Recompute the limit intervention from one-step logs. No PhysX installation needed."""
from pathlib import Path
import math,hashlib,struct,collections,csv,json
import evaluate as ev
here=Path(__file__).resolve().parent
def read(f):return list(csv.DictReader(f.read_text(encoding='utf-8-sig').splitlines()))
def channels(d):
 log=(d/'original_10-1.log').read_text().splitlines()
 def lines(k):return [s for s in log if s.startswith(k)]
 def bits(i):return lines('BITS '+str(i)+' ')
 m,=read(d/'loaded-modules.csv')
 assert m['verified']==m['nvcuda_seen']=='True' and m['exit_code']=='0' and int(m['observations'])>0
 assert m['loaded_file_sha256']==m['expected_sha256']=='6135865a199046f66eeff29dfe19cdec8ffe17685d03892eb572fcc2be997ea6'
 assert m['scene_sha256']=='edf175cd59bb7a0162f71a0a94acaa2545c2c7e63ef8c796183a73e0e2bb716d' and m['solver']==m['gpu_enabled']=='1' and m['broadphase']=='4'
 assert lines('INTERVAL ')[0]=='INTERVAL 0 0 100' and lines('ENDSTEP ')[0]=='ENDSTEP 0'
 return m,bits(-1),bits(0),lines('CONTACT frame=0 '),lines('T1577 ')
def check():
 pred=[r for r in read(here/'speed-predictions.csv') if r['model']=='V5']
 state={};out=[];exes=set()
 for i in range(8):
  d,=(here/'raw').glob('*Z-t1577-'+str(i))
  m,start,end,contacts,header=channels(d);exes.add(m['exe_sha256'])
  assert len(start)==51 and m['frame_count']=='1' and len(end)==3
  assert m['exe_sha256']=='59328bd6b70dcd71ab1515b9203d041467093291e3edbe85bdae300740995891'
  h,=header
  n,depth,x,q,l7,l8,drive=map(float,h.split()[1:]);assert n==i and depth==[2,5,10,500][i//2] and drive==0 and abs(l7-(.1,1000)[i%2])<1e-6 and l7==l8
  assert state.setdefault(i//2,start)==start
  if i==6:
   p=here/'reference'
   v,s0,e0,c0,_=channels(p)
   assert start==s0 and end==e0 and contacts==c0
   def first_state(folder):return next(l for l in (folder/'original_10-1.log').read_text().splitlines() if l.startswith('STATE '))
   assert first_state(d)==first_state(p)
  st=collections.defaultdict(dict);mass={};verts=collections.defaultdict(list)
  for z in start+end:
   _,step,b,k,*w=z.split()
   if k=='mass':mass[b]=ev.unpack(w)
   if k=='pose':st[int(step)][b]=ev.unpack(w)
   if k=='vertex':verts[b].append(ev.unpack(w[2:]))
  sh={b:ev.shape(w) for b,w in verts.items()}
  assert all(v==0 for b in st[-1].values() for v in b[7:]) and len(contacts)==4
  k0,c0,g0=ev.state(st[-1],sh,mass);k,c,g=ev.state(st[0],sh,mass)
  assert abs(g0[0]*1e3+depth)<.04 and g0[1]>0 and g[1]>0 and sum(k0)==0
  assert all(z.split('normal=(')[1].split(',')[0]=='-1.00000000' for z in contacts)
  j=sum(math.hypot(*map(float,z.split('impulse=(')[-1][:-1].split(','))) for z in contacts)
  row=dict(mode=i,nominal_um=depth,cap_mps=l7,start_left_um=g0[0]*1e3,end_left_um=g[0]*1e3,plate_mJ=k[0]*1000,system_mJ=sum(k)*1000,vx=st[0]['plate'][7],jaw7_vx=st[0]['link7'][7],jaw8_vx=st[0]['link8'][7],J_Ns=j,spin=math.hypot(*st[0]['plate'][10:]),model_plate_mJ=pred[i]['plate_mJ'],run=d.name,exe=m['exe_sha256'],gpu=m['loaded_file_sha256'])
  row.update(jaws_mJ=1000*sum(k[1:]),plate_dx_um=1e6*(c[0][0]-c0[0][0]),left_dx_um=1e6*(c[1][0]-c0[1][0]),plate_px_Ns=mass['plate'][0]*row['vx'],delta_Ns=j-mass['plate'][0]*row['vx'])
  assert abs(row['delta_Ns'])<2e-6 and int(pred[i]['mode'])==i
  if i in (1,3,5):assert j==0
  out.append(row)
  print(i,'%.1f µm %.1f m/s plate %.10g mJ total %.8g mJ gap %.6g µm jaw %.7g m/s normal %.8g N s'%(depth,l7,row['plate_mJ'],row['system_mJ'],row['end_left_um'],row['jaw7_vx'],j))
 assert len(exes)==1
 return out
if __name__=='__main__':
 assert __debug__
 if (here/'SHA256SUMS').is_file():
  for s in (here/'SHA256SUMS').read_text().splitlines():
   digest,p=s.split('  ',1);assert ev.sha(here/p)==digest,p
 data=check()
 if (here/'SHA256SUMS').is_file():
  for r,e in zip(data,read(here/'speed.csv'),strict=True):
   for k,v in r.items():assert math.isclose(float(e[k]),v,abs_tol=1e-10) if isinstance(v,float) else str(v)==e[k]
  print('All files and endpoints checked')
 else:ev.save(here/'speed.csv',data)
