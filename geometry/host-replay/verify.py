"""Fail closed if the PLANAR046 fixed-pose results drift. Assisted by Codex."""
import csv,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
if not __debug__: raise SystemExit('Run without -O')
assert hashlib.sha256((HERE/'planar.patch').read_bytes()).hexdigest()=='f8063ddb1ac739b589be261e43045eeb794f0508cc3e0c21e0c1d329fae86d6f'
def verify_manifest():
 from audit import check_inputs
 for row in (HERE/'SHA256SUMS').read_text().splitlines():
  digest,name=row.split('  ',1)
  assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest, name
 check_inputs(HERE)

def validate(directory):
 def rows(name):
  with (directory/(name+'.csv')).open() as f:return list(csv.DictReader(f))
 for mode in ['off','fast']:
  data=rows(mode)
  activations=[r for r in data if int(r['active'])]
  passive=[r for r in data if not int(r['active'])]
  assert len(data)==220 and len({tuple(r[k] for k in ['case','frame','order','warm']) for r in data})==220
  assert len(activations)==({'off':17,'fast':2}[mode])
  assert sum(bool(r['sat_mm']) for r in data)==148
  assert all(r['planar_n']==r['stock_n'] and r['planar_mm']==r['stock_mm'] for r in passive)
  assert all(r['sat_mm'] and float(r['sat_mm'])>0 and float(r['planar_mm'])>0
             and abs(float(r['sat_mm'])-float(r['planar_mm']))<.00001
             and int(r['planar_n'])==int(r['v1_n'])==4
             and abs(float(r['v1_mm'])-float(r['planar_mm']))<.000001 for r in activations)
  if mode=='off':
   assert all(r['sameStock']=='1' for r in passive)
   assert all(r['sameV1']=='1' for r in activations)
  print(mode, len(data),'active',len(activations),'inactive bit matches',sum(int(r['sameStock']) for r in passive),
        'of',len(passive),'inactive positive seed negative minimum',sum(float(r['seed_mm'])>0>float(r['planar_mm']) for r in passive))
 expected={'10_link7':('135','1',.991424),'10_link8':('135','0',.991413),'9p999999_link7':('140','3',.419544)}
 direct=rows('witness')
 assert len(direct)==len(set((r['mode'],r['case']) for r in direct))==6
 for r in direct:
  frame,bidx,gap=expected[r['case']]
  assert (r['frame'],r['faceA'],r['faceB'])==(frame,'1',bidx)
  assert r['active']=='1' and r['planar_n']=='4' and abs(float(r['planar_mm'])-gap)<.000002
  assert min(float(r['marginA_mm']),float(r['marginB_mm']))>2.21
  if bidx=='0': assert r['stock_n']=='1'
  else: assert abs(float(r['stock_mm'])+10+gap)<.000005
 print('3 reconstructed archived witness pairs in both contraction modes passed')

if __name__=='__main__':
 verify_manifest()
 validate(HERE/'expected')
