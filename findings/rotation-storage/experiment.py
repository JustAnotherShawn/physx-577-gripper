"""Pure-rotation replay with two storage choices. No engine modification. Assisted by Codex"""
from math import hypot,sin,cos,atan2
from pathlib import Path
from collections import defaultdict
import csv,struct,hashlib
home=Path(__file__).resolve().parent
assert __debug__
def f(x):return struct.unpack('f',struct.pack('f',x))[0]
def unit(q):return tuple(x/hypot(*q)for x in q)
def dot(p,q):return sum(x*y for x,y in zip(p,q,strict=True))
def mul(p,q):
 a,b,c,d=p;x,y,z,w=q
 return (d*x+a*w+b*z-c*y,d*y+b*w+c*x-a*z,d*z+c*w+a*y-b*x,d*w-a*x-b*y-c*z)
def conj(q):return (-q[0],-q[1],-q[2],q[3])
def delta(v,h):
 n=hypot(*v)
 return tuple(x*sin(n*h/2)/n if n else 0. for x in v)+(cos(n*h/2),)
def miss(p,q):
 r=mul(p,conj(q));return 2e6*atan2(hypot(*r[:3]),abs(r[3]))
def turn(p,q):
 r=mul(p,conj(q));return 2e6*atan2(r[1],r[3])
zero=(0.,)*4
def advance(q,low,v,h,keep):
 if not any(v):return q,low
 total=unit(mul(delta(v,h),tuple(x+y for x,y in zip(q,low))))
 stored=tuple(map(f,total))
 rem=tuple(f(x-y)for x,y in zip(total,stored))if keep else zero
 return stored,rem
def simulate(q0,velocities,h):
 standard=q0;hi=q0;lo=zero;exact=unit(q0)
 peak=inner=plain=0
 for v in velocities:
  exact=unit(mul(delta(v,h),exact))
  standard,_=advance(standard,zero,v,h,False)
  hi,lo=advance(hi,lo,v,h,True)
  peak=max(peak,miss(hi,exact));plain=max(plain,miss(standard,exact))
  inner=max(inner,miss(tuple(a+b for a,b in zip(hi,lo)),exact))
 return dict(ideal=turn(exact,q0),round_each=turn(standard,q0),carry=turn(hi,q0),
             final_round_error=miss(standard,exact),final_carry_error=miss(hi,exact),
             peak_round_error=plain,peak_carry_error=peak,peak_internal_error=inner)
def save(n,t):
 with (home/n).open('w',newline='')as f0:
  w=csv.DictWriter(f0,fieldnames=list(t[0]));w.writeheader();w.writerows(t)
def run():
 path=home/'spin_steps.csv'
 assert hashlib.sha256(path.read_bytes()).hexdigest()=='ab4b8089843826765493e1e9d8c5f79f827fca00b4339381a486f22d52971079'
 cases=defaultdict(list)
 with path.open()as stream:
  for row in csv.DictReader(stream):
   if row['build']=='rot':cases[int(row['gpu']),int(row['ms']),int(row['lane'])].append(row)
 out=[]
 for (g,ms,i),s in cases.items():
  assert len(s)==1+256//ms
  q0=tuple(float(s[0]['q'+x])for x in 'xyzw')
  v=[tuple(float(r['w'+x])for x in 'xyz')for r in s[1:]]
  dt=f(ms*f(.001));a=simulate(q0,v,dt)
  assert abs(float(s[-1]['elapsed_s'])-dt*len(v))<1.e-9
  if i<2:assert a['carry']==a['round_each']==0
  if g:assert abs(a['ideal']-float(s[0]['rate'])*dt*len(v)*1e6)<1.e-6
  out.append(dict(gpu=g,ms=ms,lane=i,rate=float(s[0]['rate']),start=int(s[0]['start_deg']),observed=float(s[-1]['turn_urad']),**a))
 assert len(out)==72
 save('storage.csv',out)
 stress=[]
 for j,q in enumerate([(0,0,0,1),(0,-1,0,1),(1,2,-3,4),(-1,-2,3,-4)]):
  q0=tuple(map(f,unit(q)))
  for k,p in enumerate([1e-6,1e-4,1e-2,1.]):
   seq=[tuple(f(p*x)for x in (cos(i*.013),sin(i*.031),.5*sin(i*.117)))for i in range(500)]
   reverse=[tuple(-x for x in v)for v in reversed(seq)]
   vs=seq+[(0.,0.,0.)]*64+reverse
   r=simulate(q0,vs,.004)
   assert r['final_carry_error']<.2 and r['peak_internal_error']<1.e-5
   stress.append(dict(attitude=j,scale=p,**r))
 save('reversals.csv',stress)
 for obs in (out,stress):
  print(len(obs),[(k,max(r[k]for r in obs))for k in ['peak_round_error','peak_carry_error','peak_internal_error']])
if __name__=='__main__':run()
