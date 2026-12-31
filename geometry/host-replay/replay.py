"""Replay recorded gripper poses against four isolated contact generation paths."""
import csv,io

from pathlib import Path
import subprocess as sp
import sys,hashlib,tempfile,os,struct
REV='6dc53585d7db07346f53d0598a5fd3bfdce47d8d'

HERE=Path(__file__).resolve().parent
from verify import verify_manifest,validate
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('repository',type=Path,help='Local PhysX Git checkout containing the pinned revision')
parser.add_argument('output',type=Path,help='Fresh results directory')
args=parser.parse_args()
verify_manifest()
REPO=args.repository.resolve()
OUTPUT=args.output.resolve()
OUTPUT.mkdir()
REPLAY=HERE/'host'
PATCH=HERE/'comparators' 
if not __debug__: raise SystemExit('Run without -O')
NP='physx/source/gpunarrowphase/'
SRC=NP+'src/CUDA/'
GPU='physx/source/gpucommon/src/CUDA/'
MAIN=SRC+'cudaGJKEPA.cu'
FRAGMENTS={
 NP+'include/cudaNpCommon.h':[(1,4),(18,24),(256,266)],
 GPU+'utils.cuh':[(22,24),(28,28)],
 GPU+'shuffle.cuh':[(16,20)],
 GPU+'reduction.cuh':[(19,78),(164,201),(570,573)],
 SRC+'nputils.cuh':[(15,115)],
 MAIN:[(48,61),(64,191),(588,675)]
}
with tempfile.TemporaryDirectory() as t:
 tmp=Path(t)
 data=sp.check_output(['git','-C',str(REPO),'archive',REV,'physx/include',NP+'include/schlockShared.h',SRC+'gjk.cuh',SRC+'epa.cuh',*FRAGMENTS])
 sp.run(['tar','-xf','-'],cwd=tmp,input=data,check=True)
 sp.run(['git','init','-q'],cwd=tmp,check=True)
 versions=[]
 stock=(tmp/MAIN).read_bytes()
 hashes={'control':'efe48e450a0a98f1bcd034c7815d800dbfcab7ab5b63f9c9b96213a133dcfded',
         'abs':'f46affba642e9fea44714b15f4d2b1981e3b7399013f6ba850fa6fc040f9ce7e',
         'v5':'8162eb0a39504f8cea49d4e8d3bfe8787e6bcbea04166401f91bfe82ebd3da15'}
 hashes['planar']='512fb06257cb1926444c34432858d553eba4603223c2d9ffe03c93e6a3cd1f66'
 for version in ('control','abs','planar','v5'):
  (tmp/MAIN).write_bytes(stock)
  if version!='control':
   sp.run(['git','apply',str((HERE if version=='planar' else PATCH)/(version+'.patch'))],cwd=tmp,check=True)
  assert hashlib.sha256((tmp/MAIN).read_bytes()).hexdigest()==hashes[version]
  versions.append((tmp/MAIN).read_text())
  if version=='planar':
   sp.run(['git','apply','-R',str(HERE/'planar.patch')],cwd=tmp,check=True)
   assert (tmp/MAIN).read_bytes()==stock
 pieces=[]
 for path,spans in FRAGMENTS.items():
  lines=(tmp/path).read_text().splitlines()
  for lo,hi in spans: pieces.extend(lines[lo-1:hi])
  if path.endswith('nputils.cuh'): pieces.append('}')
 pieces.append('#include "schlockShared.h"')
 pieces.append((tmp/SRC/'gjk.cuh').read_text().replace('f>>((threadIdx.x&28)+4)&0xf','f>>(((threadIdx.x&28)+4)&31)&0xf'))
 epa=(tmp/SRC/'epa.cuh').read_text()
 # Zero-init unused lanes, make identical writes to the shared flag single-writer.
 epa=epa.replace('#include "nputils.cuh"','').replace('output.degenerate = !nondegenerate;', 'if (!threadIdx.x) output.degenerate = !nondegenerate;')
 epa=epa.replace('schlock::Vec3I8 a, v;', 'schlock::Vec3I8 a{}, v{};')
 pieces.append(epa)
 pieces.append((REPLAY/'adapter.h').read_text())
 pieces.extend(versions[1].splitlines()[528:579])
 pieces.append('\n'.join(versions[0].splitlines()[587:675]).replace("getPolygonIndexFromLocalWitness","getStockPlane"))
 for suffix,version in zip(['Stock','Abs','Planar','V5'],versions):
  start='// A separated pair bounds' if suffix=='V5' else '__device__ static\nbool generateConvexContacts'
  if suffix=='Planar': start='// PLANAR046'
  body=version[version.index(start):version.index('__device__ bool intersectRayPolyhedron')]
  if suffix=='Planar':
   pieces.append('thread_local bool accepted046=false;')
   body=body.replace('const PxVec3 q = p + ref.n * sep;', 'accepted046=true; const PxVec3 q = p + ref.n * sep;')
  if suffix in ('Stock','Planar'): body=body.replace('getPolygonIndexFromLocalWitness','getStockPlane')
  pieces.append(body.replace('generateConvexContacts','generate'+suffix))
 (tmp/'kernels.inl').write_text('\n'.join(pieces))
 with (HERE/'inputs/measurements.csv').open() as src:
  params={(r['case'],int(r['frame'])): [r['sat_mm'],r['live_pair_min_mm']] for r in csv.DictReader(src)}
 def run(name,mode):
  inputs=(HERE/'inputs'/(name+'.txt')).read_bytes()
  driver=REPLAY/(name+'.cpp')
  print('Replaying',name,mode,flush=True)
  sp.run([os.getenv('CXX','c++'),'-std=c++20','-pthread','-O2','-ftrivial-auto-var-init=zero','-fno-strict-aliasing','-fwrapv','-ffp-contract='+mode,'-I'+str(tmp),'-I'+str(tmp/'physx/include'),'-I'+str(tmp/NP/'include'),'-I'+str(REPLAY),str(driver),'-o',str(tmp/'edge')],check=True)
  s=sp.check_output([str(tmp/'edge')],input=inputs,timeout=240)
  return list(csv.reader(io.StringIO(s.decode())))
 direct=[]
 for mode in ['fast','off']:
  values=run('fixed',mode)
  with (OUTPUT/(mode+'.csv')).open('w',newline='') as dst:
   writer=csv.writer(dst,lineterminator='\n')
   writer.writerow('case,frame,order,degenerate,seed_mm,stock_n,stock_mm,v1_n,v1_mm,v5_n,v5_mm,planar_n,planar_mm,active,sameStock,sameV1,warm,sat_mm,live_pair_min_mm'.split(','))
   for row in values:
    writer.writerow(row+params.get((row[0],int(row[1])),['','']))
  direct.extend([[mode]+r for r in run('direct',mode)])
 with (OUTPUT/'witness.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('mode,faceA,faceB,marginA_mm,marginB_mm,case,frame,order,degenerate,seed_mm,stock_n,stock_mm,v1_n,v1_mm,v5_n,v5_mm,planar_n,planar_mm,active,sameStock,sameV1,warm'.split(','))
  w.writerows(direct)

equal=True
for name in ['off.csv','fast.csv','witness.csv']:
 same=(OUTPUT/name).read_bytes()==(HERE/'expected'/name).read_bytes()
 print(name,'exact match' if same else 'DIFFERS from archived host')
 equal &= same
validate(OUTPUT)
if not equal:
 raise SystemExit('Numerical output differs. Review the CSV comparison before drawing conclusions.')
