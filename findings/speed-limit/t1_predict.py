from pathlib import Path
import sys,csv
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'idea'))
import tgs_idea as model
import line_model as line
out=[]
for k,g in enumerate([2,5,10,500]):
 for a,cap in enumerate([.1,1000.]):
  for label,options in [('V5',{}),('total',dict(limit_total=True)),('total_and_withdraw',dict(limit_total=True,withdraw=True))]:
   s=model.State(p=(.006-g*1.e-6,0,.25),q7=.006)
   assert abs(s.gaps()[0]*1e6+g)<.01
   t=model.step(s,.0001,jaw_vmax=cap,**options)
   b,c,l=line.finger_plate(g*1e-6)
   line.step(b,c,.0001,limits={0:(cap,0.)},limit='increment' if label=='V5' else 'total',withdraw=bool(options.get('withdraw')))
   out.append(dict(mode=2*k+a,depth_um=g,limit=cap,model=label,plate_mJ=s.energy()*1000,link_mps=-s.qd7,gap_um=s.gaps()[0]*1e6,reported_Ns=t['L'],line_plate_mJ=.5*b[1]['m']*b[1]['v']**2*1e3))
   if label=='V5':print(2*k+a,g,cap,'energy gap jaw',s.energy()*1000,s.gaps()[0]*1e6,-s.qd7)
with (here/'speed-predictions.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
