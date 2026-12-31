"""Offline evidence checks for the 10 mm gripper. No engine, SDK or network."""
from pathlib import Path
from hashlib import sha256
import argparse,csv,math,sys,struct,subprocess,tempfile,shutil
base=Path(__file__).resolve().parent
def require(ok,reason):
    if not ok:raise ValueError(reason)
def rows(f):
    with (base/f).open(encoding='utf-8-sig',newline='') as inp:return list(csv.DictReader(inp))
def sha(f):return sha256(f.read_bytes()).hexdigest()
def check_manifest(directory):
    lines=(directory/'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines()
    for line in lines:
        h,rel=line.split(None,1)
        require(sha(directory/rel)==h,rel)
    return len(lines)
def run(d,*args):
    res=subprocess.run([sys.executable,'-B',*args],cwd=d,capture_output=True)
    if res.returncode:raise RuntimeError((res.stdout+res.stderr)[-2600:].decode(errors='replace'))
    return res.stdout.decode('utf-8',errors='replace').replace('\r\n','\n')
def xyz_centre_x(p,m):
    norm=math.hypot(*p[3:7])
    x,y,z,w=[a/norm for a in p[3:7]]
    return p[0]+m[4]*(1-2*(y*y+z*z))+m[5]*2*(x*y-z*w)+m[6]*2*(x*z+y*w)
def decode(words):
    return struct.unpack('>'+str(len(words))+'f',bytes.fromhex(''.join(words)))
def pass_check():
    controls={int(r['mode']):r for r in rows('guides/evidence/ledger/controls.csv') if r['test']=='passes' and r['frame']=='20'}
    require(set(controls)=={0,1,2,4,8,16,32,64,128},'pass counts')
    before=set();after=set();deltas={}
    for n,r in sorted(controls.items()):
        entries=[i for i in rows('tests/pass-words.csv') if int(i['mode'])==n]
        words={(int(i['frame']),i['body']):i['hex'].split() for i in entries}
        require(len(words)==len(entries)==7,'mass and poses')
        before.add(tuple(i['hex'] for i in entries if i['frame'] in ('19','-1')))
        bodies=('plate','link7','link8')
        after.add(tuple(word for k in bodies for word in words[20,k][:7]))
        m=decode(words[-1,'plate'])
        a,b=(decode(words[i,'plate']) for i in (19,20))
        dx=1e6*(xyz_centre_x(b,m)-xyz_centre_x(a,m))
        dp=m[0]*(b[7]-a[7]);deltas[n]=dp
        require(abs(dx-float(r['plate_com_dx_um']))<2e-6 and abs(dp-float(r['plate_delta_px_Ns']))<1e-8,'mass-centre comparison')
        require(b[7]>0,'forward velocity')
    require(len(before)==len(after)==1 and len(next(iter(after)))==21,'unmatched controls')
    require(deltas[8]>0>deltas[16] and {i for i,r in controls.items() if r['device_count']==str(i)}=={1,8,64},'intervention')
    print(f'Nine matched runs, identical endpoint poses. Travel {dx:.6f} um, momentum change {deltas[1]:+.6f} vs {deltas[64]:+.6f} N s.')
def ledger():
    path='guides/evidence/'
    a=rows(path+'ledger/jaw-steps.csv')
    err=max(abs(sum(float(row[k+'_Ns']) for k in ('enter_change','normal','tangent','mimic','drive','travel_limit','joint_friction','speed_limit'))-float(row['measured_dp_Ns'])) for row in a)
    require(len(a)==184 and err<8.1e-9,'jaw accounting')
    plate=rows(path+'plate/steps.csv')
    require(len(plate)==92,'plate steps')
    r,=[x for x in plate if x['mode']=='0' and x['frame']=='20']
    n,t,dk,rot=(float(r[k+'_J']) for k in ('normal_dK','friction_dK','host_dK','host_dK_rot'))
    require(abs(n+t-dk)<5e-6 and abs(dk-2.398)<1e-5 and abs(rot-2.170757)<1e-5,'plate balance')
    print(f'184 jaw steps, maximum X residual {err:.3g} N s. Plate work {n:+.6f} and {t:+.6f} J, measured {dk:+.6f} J.')

def history():
    z=rows('labs/original/host-cpu/comparison/check.csv')
    require(len(z)==108 and all(r['predicted']==r['measured'] for r in z),'mass centre words')
    z=rows('labs/original/observations/swap.csv')
    keys=('case','plate_z','left_x','right_x','finger_z')
    a,b=({tuple(r[k] for k in keys):r['hash'] for r in z if r['ovphysx']==version and r['case'].startswith('P')} for version in ('0.5.11','0.6.3'))
    require(len(z)==46 and len(a)==20 and a==b,'centre-swap trajectories')
    z=rows('labs/original/observations/cuda.csv')
    original=[r for r in z if r['variant']=='original' and r['scale_length']=='1' and float(r['nominal_mm']).is_integer()]
    require({float(r['nominal_mm']) for r in original}.issuperset(range(1,101)),'integer selector sweep')
    require({float(r['nominal_mm']) for r in original if r['plate_face']=='far'}=={10},'integer boundary')
    z=rows('labs/support/measurements/jawtrace.csv')
    r,=[r for r in z if (r['requested_mm'],r['frame'],r['jaw'])==('10','135','left')]
    require(abs(float(r['sat_mm'])-float(r['seed_mm']))<5e-6 and float(r['sat_mm'])>0 and
            abs(float(r['clip_mm'])-float(r['closest_callback_value_mm']))<5e-6 and float(r['clip_mm'])< -10,'frame 135')
    z=rows('labs/setting/response/setter.csv')
    require(len(z)==32 and [(r['core'],r['gpu'],r['mode']) for r in z if r['matches_requested_motion']=='False']==[('control','1','1'),('control','1','5')],'setter switches')
    print('108 mass-centre words, 20 crossover pairs, integer sweep, opposite signs before and after clipping, 32 setter switches checked.')
def trajectories():
    def equal(a,b):return math.isclose(float(a),float(b),abs_tol=1e-14,rel_tol=1e-11)
    sums={}
    for arm in ('stock','v5'):
        file='labs/challenge/'+arm
        track=rows(file+'-steps.csv')
        summary=rows(file+'.csv')
        require(len(track)==10020 and len(summary)==20,'challenge lengths')
        for i,r in enumerate(summary):
            t=[z for z in track if z['mode']==str(i)]
            require(r['mode']==str(i) and [int(z['n']) for z in t]==list(range(-1,500)),'case numbers')
            require(all(int(a['end_us'])<int(b['end_us']) for a,b in zip(t,t[1:])) and t[-1]['end_us']=='50000','clock')
            for k,v in [('peak_J',max(float(z['total_J']) for z in t)),('end_J',t[-1]['total_J']),('initial_J',t[0]['total_J']),
                        ('max_depth_mm',max(float(z['depth_mm']) for z in t)),('end_depth_mm',t[-1]['depth_mm'])]:
                require(equal(r[k],v),(arm,i,k,r[k],v))
            sums[arm,i]=r
    require(all(sums['stock',i]['initial_sha256']==sums['v5',i]['initial_sha256'] for i in range(20)),'challenge starting hashes')
    require(sum(float(sums['v5',i]['peak_J'])<float(sums['stock',i]['peak_J']) for i in range(20))==17,'peak reductions')
    for r in rows('tests/coast/coast.csv'):
        arm=r['build']
        t=rows('tests/coast/raw/coast-stock-'+r['mode']+'/energy.csv')
        require(len(t)==501 and all(equal(sum(float(z[arm+'_'+who+'_J']) for who in ('plate','link7','link8')),z[arm+'_sum_J']) for z in t),'coast energy sum')
        require(equal(r['peak_J'],max(float(z[arm+'_sum_J']) for z in t)),'coast peak')
    print('20 paired challenges and 6 paired moving-jaw histories checked from endpoint tables.')
def main():
    require(__debug__,'Run with assertions enabled')
    print('Manifest verified',check_manifest(base),'files')
    history()
    pass_check()
    ledger()
    trajectories()
    run(base/'math/impact','reference.py')
    calc=run(base/'math/bounds','feasible.py')
    require(calc.strip()==(base/'math/bounds/results.csv').read_text().strip(),'bounds table')
    computed=run(base/'math/edge','code/hand_calc.py','inputs_unchanged/inputs.json')
    require(computed.strip()==(base/'math/edge/tables/hand_calc_output.txt').read_text().strip(),'edge arithmetic')
    with tempfile.TemporaryDirectory() as temp:
        entry=Path(temp)/'entry'
        shutil.copytree(base/'math/entry',entry,ignore=shutil.ignore_patterns('data'))
        run(entry,'crossing.py')
        for name in ('paths','snapshots','estimates'):
            filename=f'data/{name}.csv'
            a,b=rows(entry/filename),rows(base/'math/entry'/filename)
            require(len(a)==len(b) and all(x.keys()==y.keys() and all(x[k]==y[k] or math.isclose(float(x[k]),float(y[k]),rel_tol=1e-8,abs_tol=1e-8) for k in x) for x,y in zip(a,b)),filename)
        print('Crossing reconstructed from cooked boxes and four motion estimates.')
        copy=Path(temp)/'edge'
        shutil.copytree(base/'math/edge',copy)
        run(copy,'compare.py')
        require(rows(copy/'comparison.csv')==rows(base/'math/edge/comparison.csv'),'edge comparison')
    print('Edge arithmetic and checkpoints, 18 impact forecasts and feasibility bounds checked.')
    print('Offline checks complete. No new GPU simulation was run.')
if __name__=='__main__':main()
