"""Offline check of the separated-pair part of the proposed contact test. Assisted by Codex"""
import csv,io,hashlib,sys
from decimal import Decimal as D
from pathlib import Path
assert __debug__
here=Path(__file__).resolve().parent
root=here.parent
def digest(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def pick(f,h):
 data=(root/'host-replay'/f).read_bytes()
 assert digest(data)==h
 return data
def table(name,data):
 text=io.StringIO()
 w=csv.DictWriter(text,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
 p=here/name
 if sys.argv[1:]==['--export']:p.write_bytes(text.getvalue().encode())
 else:assert p.read_bytes()==text.getvalue().encode()
onset=(root/'onset/witness.csv').read_bytes()
assert digest(onset)=='8753430da05b634b1ab2412023a0de73e8daabb9a05eb094fbbb125aefee6969'
item,=[r for r in rows(onset)if r['frame']=='250' and r['arm']=='candidate']
assert D(item['left_other_min_um'])<D(item['reported_um'])<D(item['left_other_max_um'])
assert all(-1<D(item['in_'+s+'_gap_um'])<0 for s in ['left','right'])
table_load=rows((root/'loaded.csv').read_bytes())
for arm in ['candidate','control']:
   tilt=[r for r in table_load if r['arm']==arm and r['case'].startswith('tilt')]
   assert len(tilt)==4 and all(int(r['first_below_minus5'])==(140 if 'Y' in r['case']else 137)for r in tilt)
trace=pick('inputs/traces.txt','fbcad4173ac60bf668a51dbda6e8104b49abe58c2004b996dc0f25ddd32672b4')
clips=[]
for line in trace.decode().splitlines():
   if line.endswith('.log'):case=line
   if ' ROOT CLIP ' not in line:continue
   r=dict(t.split('=',1)for t in line.split()if '=' in t)
   assert D(r['seed'])>0>D(r['min'])
   row=dict(trace=case,record=line.split()[0],prior=r['prior'],points=r['count'],seed_mm=D(r['seed'])*1000,clip_min_mm=D(r['min'])*1000,miss_mm=(D(r['seed'])-D(r['min']))*1000)
   clips.append(row)
assert [r['miss_mm']for r in clips]==[D('11.9828506092'),D('10.8390888743')]
table('trace-misses.csv',clips)
detail=[]
for mode,pin in [('off','10e6f4bcfb079be7f79a5a176b4366c2a4b94c9266aabc2d651963994ad57155'),('fast','e18a63ea243191b7e385ba75960a4e0f237a4c6554c5fae905067f44f7aea418')]:
   fixed=rows(pick('expected/'+mode+'.csv',pin))
   assert len(fixed)==220
   misses=[]
   for i,r in enumerate(fixed):
       d=D(r['seed_mm']);s=D(r['stock_mm'])
       if r['degenerate']!='0' or d<=0 or int(r['stock_n'])<1:continue
       miss=1000*(d-s);misses.append(miss)
       detail.append(dict(contraction=mode,row=i+2,case=r['case'],step=r['frame'],order=r['order'],seed_mm=d,min_mm=s,seed_minus_min_um=miss))
   small=[x for x in misses if 0<x<1];large=[x for x in misses if x>1000]
   assert len(misses)==97 and not any(1<=x<=1000 for x in misses)
   assert len(large)==(11 if mode=='off' else 3)
   print(mode,len(misses),'retained, max small miss (um)',max(small),'min large miss (um)',min(large),'large count',len(large))
table('fixed-poses.csv',detail)
print('Two captured clips, 194 filtered host evaluations and the loaded geometric interval checked. No frame-250 query trace is available.')
