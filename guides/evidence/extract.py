"""Raw ROW observations, normal-impulse comparisons and axial joint budget. Standard library only."""
from pathlib import Path
import sys,math,struct,csv,json,hashlib,collections,itertools,os
D=Path(__file__).resolve().parent
root=D/'runs';sys.path.insert(0,str(D))
from audit_j577 import recover,f32
out=D/'ledger';out.mkdir(exist_ok=True)
def floats(a):return list(struct.unpack('>'+str(len(a))+'f',bytes.fromhex(''.join(a))))
def save(name,items):
 with (out/name).open('w',newline='',encoding='utf8')as f:
  q=csv.DictWriter(f,fieldnames=list(items[0]));q.writeheader();q.writerows(items)
def center(v,off):
 x,y,z,w=v[3:7];norm=sum(x*x for x in v[3:7])
 return v[0]+off[0]*(1-2*(y*y+z*z)/norm)+off[1]*2*(x*y-w*z)/norm+off[2]*2*(x*z+w*y)/norm
def obs(folder,mode):
 defs=json.loads((folder/'push.json').read_text())['fields']
 text=recover((folder/'original_10-1.log').read_text(errors='replace'),mode)
 raw=[];states={};mass={};tm={}
 for l in text:
  if not l:continue
  a=l.split()
  if a[0]=='INTERVAL':tm[int(a[1])]=tuple(map(int,a[2:4]))
  if a[0]=='J577':
   lab=a[1];assert a[-1]=='ZJ'
   raw.append((lab,dict(zip(defs[lab],floats(a[2:-1]),strict=True))))
  if a[0]=='BITS':
   if a[3]=='pose':states[int(a[1]),a[2]]=floats(a[4:])
   if a[3]=='mass':mass[a[2]]=floats(a[4:])
 ix=[i for i,(c,x) in enumerate(raw)if c=='P' and raw[i-1][0]!='P']+[len(raw)]
 assert len(ix)==24 and ix[0]==1170
 for frame,(a,b) in enumerate(zip(ix,ix[1:])):
  records=raw[a:b];unit='ANRNRNRNRFFVMJJ' if frame<3 else 'ANRNRFFVANRNRFFVMJJ'
  assert ''.join(ch for ch,row in records)=='PPPP'+65*unit
  groups=[]
  for p in range(65):
   off=4+len(unit)*p;rows=records[off:off+len(unit)]
   q=collections.defaultdict(list)
   for key,data in rows:q[key].append(data)
   assert all(bool(j['isVelIter'])==(p==64)for j in q['J'])
   groups.append(q)
  yield frame,tm[frame],groups,states,mass
def row_balance(r):
 b=r['biased'];v=r['normalVel'];t=r['targetVel'];u=r['appliedForce'];cap=r['maxImpulse']
 weight=r['recipResponse'];factor=r['velMultiplier']
 def calc(b,v,t):
  trial=f32(b*weight-f32(f32(v-t)*factor))
  total=f32(min(cap,f32(u+max(-u,trial))))
  return trial,total,f32(total-u)
 trial,total,delta=calc(b,v,t)
 assert (trial,total,delta)==(r['tempDeltaF'],r['newForce'],r['deltaF'])
 alone=calc(0,v,t)
 return dict(gap_term_Ns=b*weight,speed_term_Ns=-v*factor,target_term_Ns=t*factor,
    no_bias_trial_Ns=alone[0],no_bias_total_Ns=alone[1],no_bias_change_Ns=alone[2],
    no_speed_change_Ns=calc(b,0,t)[2],bias_difference_Ns=delta-alone[2])
def logic():
 normals=[];joints=[];totals=[];errors=collections.defaultdict(list);position=[]
 for mode in [0,4,6,3]:
  fold,=root.glob('*Z-row-'+str(mode))
  for frame,(start,us),groups,st,mass in obs(fold,mode):
   ix=dict(mode=mode,frame=frame,start_us=start,end_us=start+us)
   for body in ['plate','link7','link8']:
    v,w=st[frame-1,body],st[frame,body];m=mass[body][0];off=mass[body][4:7]
    dx=center(w,off)-center(v,off)
    position.append(dict(**ix,body=body,mass_kg=m,actor_dx_um=(w[0]-v[0])*1e6,com_dx_um=dx*1e6,
        start_vx_m_s=v[7],mean_vx_m_s=dx*1e6/us,final_vx_m_s=w[7],start_px_Ns=m*v[7],final_px_Ns=m*w[7],delta_px_Ns=m*(w[7]-v[7]),dx_minus_start_v_times_dt_um=dx*1e6-us*v[7]))
   for n,q in enumerate(groups,1):
    for x in q['N']:
     side='left'if x['normal.x']<0 else 'right'
     a={**ix,'pass_index':n,'side':side,'point':int(x['i'])}
     fields=['normal.x','elapsedTime','minPen','separation','deltaBias','sep','biasCoefficient','maxPenBias','biased','targetVel','v0','v1','normalVel','resp0','resp1','recipResponse','velMultiplier','appliedForce','tempDeltaF','maxImpulse','newForce','deltaF','deltaV','delta0.top.dot(raXn)','delta1.top.dot(rbXn)']
     normals.append({**a,**{k:x[k]for k in fields},**row_balance(x)})
   for link,name,side in [(1,'link7','left'),(2,'link8','right')]:
    m=mass[name][0];vpre=st[frame-1,name][7];vend=st[frame,name][7]
    arr=[]
    for pn,q in enumerate(groups,1):
     a=next((r for r in q['A'] if (r['normal.x']<0)==(link==1)),None)
     t=next((r for r in q['V'] if (r['normal.x']<0)==(link==1)),None)
     j=next(r for r in q['J'] if r['linkID']==link);mim=q['M'][0]
     mimic=-mim['jointImpDofA'if mim['linkA']==link else 'jointImpDofB']
     q0=-mim['qADot'if mim['linkA']==link else 'qBDot']
     vin=a['linVel0.x']if a else q0
     outx=t['linVel0.x']if t else q0
     normal=sum(r['deltaF']*r['normal.x'] for r in q['N'] if (r['normal.x']<0)==(link==1))
     contact=-t['imp0.top.x']if t else 0.
     friction=contact-normal
     drive=-j['driveDeltaF'];lim=-j['velLimitDeltaF'];speed=-j['j577pre']
     tr=-j['posLimitDeltaF'];jf=-j['frictionDeltaF']
     expected=speed-j['response']*j['deltaF']
     residual=m*(expected-vin)-(contact+drive+mimic+tr+jf+lim)
     a1=dict(**ix,side=side,pass_index=pn,v_in_x=vin,v_contact_x=outx,v_before_mimic_x=q0,v_after_mimic_x=speed,
       v_limit_target_x=-j['jointV'],v_after_j_x=expected,normal_Ns=normal,tangent_Ns=friction,contact_Ns=contact,mimic_Ns=mimic,drive_Ns=drive,travel_limit_Ns=tr,joint_friction_Ns=jf,speed_limit_Ns=lim,
       local_residual_Ns=residual)
     arr.append(a1)
     for k,v in [('response',1/m-j['response']),('contact',m*(outx-vin)-contact),('mimic',m*(speed-q0)-mimic),('pass',residual),('toM',outx-q0)]:
      errors[k].append(abs(v))
     if pn>1:errors['next'].append(abs(vin-arr[-2]['v_after_j_x']))
    joints+=arr
    startvx=arr[0]['v_in_x'];pre=m*(startvx-vpre);dp=m*(vend-vpre)
    r={**ix,'side':side,'start_vx':vpre,'solver_entry_vx':startvx,'end_vx':vend,'enter_change_Ns':pre}
    for k in ['normal_Ns','tangent_Ns','contact_Ns','mimic_Ns','drive_Ns','travel_limit_Ns','joint_friction_Ns','speed_limit_Ns']:
     r[k]=sum(a[k]for a in arr)
    r['measured_dp_Ns']=dp;r['residual_Ns']=dp-sum(r[x]for x in ['enter_change_Ns','contact_Ns','mimic_Ns','drive_Ns','travel_limit_Ns','joint_friction_Ns','speed_limit_Ns'])
    totals.append(r)
    errors['closure'].append(abs(r['residual_Ns']))
    errors['final'].append(abs(vend-arr[-1]['v_after_j_x']))
 print('checks',[(k,max(v))for k,v in errors.items()])
 save('jaw-steps.csv',totals);save('jaw-passes.csv',joints);save('motion.csv',position);save('normal-rows.csv',normals)
 print('rows',len(normals),len(joints),len(position))
 for r in totals:
  if r['mode']==0 and r['frame']in(19,20):print(r['side'],r['frame'],' '.join(k+'='+str(round(v,7))for k,v in r.items()if type(v)==float))
if __name__=='__main__':logic()
