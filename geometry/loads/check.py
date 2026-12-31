"""PLANAR046. Loaded grasp, tilt and free-pulse audit. Assisted by Codex"""
import argparse
import csv
import hashlib
import math
import re
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Run without Python optimization. The archive uses assertions.")
sys.dont_write_bytecode = True

def sha(data):
    return hashlib.sha256(data).hexdigest()

for source, digest in [
    ('fixtures/SHA256SUMS','6afb97d3b2b3ec7e36fffeac851d4104e535f674d4bcffb307db7ccadeb0dde5'),
    ('analyse.py','a670c53b0cc511ea3a4361cb4542d87091e3e3f2eacef3890bb703aec8bbbc96'),
    ('stress.py','52e80883a6285c7ec8e3848c2976138635f07d7396c443d7c37b753f32f7ba52'),
    ('geometry.py','19cd496a7cde25412c599d00a6a3a6efd827a3aebb03b84f1c329b4af7d9153f')]:
    assert sha((HOME/source).read_bytes()) == digest, source
sys.path.insert(0, str(HOME))
import analyse
import stress
from geometry import floats, points, spacing

STOCK = 'f37d026a34006c33c2f8e4849fb69de01be1d1362cefb90295372f30b8ed56da'
HOLD = range(250,300)
FREE = range(440,490)
J = .10*.004*len(HOLD)    # N s, intended +Z pulse
assert len(HOLD) == len(FREE)

class Log:
    """Pass archived and new logs through the identical text interface."""
    def __init__(self, data, name):
        self.raw_hash = sha(data)
        self.text = data.decode('utf-8-sig', errors='replace')
        self.name = name
    def read_text(self, **unused):
        return self.text
    def __repr__(self):
        return self.name

def tilt(q):
    # Principal world rotation vector relative to q0=(0,-sqrt(.5),0,sqrt(.5)).
    # Hamilton product q*conjugate(q0), cancelling a common sqrt(.5).
    x,y,z,w = q
    v = (x-z, y+w, z+x)
    c = w-y
    s = math.hypot(*v)
    if not s:
        return (0.,0.,0.)
    factor = math.copysign(2*math.degrees(math.atan2(s,abs(c)))/s, c)
    return tuple(a*factor for a in v)

def geometry(lines, states, loads):
    bits = [l.split() for l in lines if l.startswith('BITS ')]
    poses = {(b[2],int(b[1])):floats(b[4:]) for b in bits if b[3]=='pose'}
    mass, = [floats(b[4:]) for b in bits if b[2:4]==['plate','mass']]
    vs = {n:[floats(b[6:]) for b in bits if b[2:4]==[n,'vertex']] for n in ('plate','left','right')}
    assert len(poses)==132 and sum(b[3]=='pose' for b in bits)==132
    assert all(len(v)==8 for v in vs.values())
    assert all(len(p)==13 and all(map(math.isfinite,p)) for p in poses.values())
    def plate(i):
        return tuple(states[i]['position'])+loads[i][5:]
    def jaw(i,j,name):
        return (-states[i]['q'][j],)+poses[name,-1][1:7]
    def centre(i):
        return points(plate(i),[mass[4:7]])[0]
    # Check the prismatic jaw reconstruction wherever binary32 poses were saved.
    sides = list(enumerate(('left','right')))
    for i in range(99,142):
        assert math.dist(poses['plate',i][:7],plate(i)) < 1.e-8, i
        for j,name in sides:
            assert math.dist(poses[name,i][:7],jaw(i,j,name)) < 2.e-8, (i,name)
    def gap(i,j,name):
        return 1000*spacing(plate(i),jaw(i,j,name),vs['plate'],vs[name])[0]
    # Compare a reported deep overlap with the independent *entry* gap.
    first = next((s['frame'] for s in states if s['contacts'] and s['minSeparation']<-.005),None)
    deep_gap = deep_report = ''
    if first is not None:
        i = first-1
        if i==-1 or 99<=i<=141:
            deep_gap = min(1000*spacing(poses['plate',i],poses[n,i],vs['plate'],vs[n])[0] for _,n in sides)
        else:
            deep_gap = min(gap(i,j,n) for j,n in sides)
        deep_report = 1e6*states[first]['minSeparation']
    gaps = [[gap(i,j,n) for i in HOLD] for j,n in sides]
    start = centre(249)
    return mass[0], dict(
        deep_report_um=deep_report, deep_entry_min_gap_um=deep_gap,
        com_load_peak_um=1e6*max(math.dist(centre(i),start) for i in HOLD),
        com_load_dz_um=1e6*(centre(299)[2]-start[2]),
        min_left_um=min(gaps[0]), min_right_um=min(gaps[1]),
        max_left_um=max(gaps[0]), max_right_um=max(gaps[1]),
        any_clear_50nm=sum(max(pair)>.05 for pair in zip(*gaps)),
        both_clear_50nm=sum(min(pair)>.05 for pair in zip(*gaps)))

def measure(log, row, arm):
    lines = log.read_text().splitlines()
    info, states = analyse.read(log,row)
    legacy = stress.stats(log,row)
    loads = [tuple(map(float,l.split()[1:])) for l in lines if l.startswith('LOAD ')]
    for i,(s,l) in enumerate(zip(states,loads)):
        assert all(c>=0 and c==int(c) for c in (l[3],l[4],s['contacts'])), (log,i)
        assert (s['contacts'] or l[1]==l[2]==0), (log,i)
        assert l[1] <= s['contacts']*l[2]+1.e-6, (log,i)
        assert len(s['velocity'])==len(s['position'])==3 and len(s['q'])==2
    mass, geo = geometry(lines, states, loads)
    rotations = [tilt(l[5:]) for l in loads]
    target = (0,float(row['world_y_degrees']),float(row['world_z_degrees']))
    assert math.dist(rotations[0],target)<.0001, (log,rotations[0],target)
    def impulse(span):
        return mass*(states[span.stop-1]['velocity'][2]-states[span.start-1]['velocity'][2])
    signed = {f'{label}_{axis}_deg':rotations[i][k]
              for label,i in [('start',0),('pre',249),('loaded',299),('release',309),('end',499)]
              for k,axis in enumerate('xyz')}
    data = dict(
        raw_sha256=log.raw_hash, initial_sha256=analyse.digest([l for l in lines if l.startswith('BITS -1 ')]),
        setup_sha256=info['setup_sha256'], state_sha256=info['state_sha256'],
        contact_sha256=info['contact_sha256'], load_sha256=analyse.digest([l for l in lines if l.startswith('LOAD ')]),
        first_frame=info['first_frame'], first_below_minus5=info['first_below_minus5'],
        positive_sum_frames=sum(loads[i][1]>0 for i in HOLD),
        peak_load_deg=max(math.hypot(*rotations[i]) for i in HOLD),
        peak_load_spin_rad_s=max(states[i]['angularSpeed'] for i in HOLD),
        support_pct=100*(1-impulse(HOLD)/J), other_load_Jz_uNs=1e6*(impulse(HOLD)-J),
        free_residual_uNs=1e6*(impulse(FREE)-J), **signed, **geo)
    return dict(arm=arm,case=row['case'],**legacy,**data)

def controls():
    baseline = {}
    folder = HOME/'fixtures'
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        h,path=line.split('  ',1)
        assert h==sha((folder/path).read_bytes()),path
    def raw(name):
        return (folder/name).read_bytes()
    def table(name):
        return list(csv.DictReader(raw(name+'.csv').decode().splitlines()))
    rows = {r['case']:r for r in table('matrix')}
    expected = {(r['variant'],r['case']):r for r in table('expected')}
    targets = {r['case']:r for r in table('targets')}
    assert len(rows)==len(targets)==5 and set(rows)==set(targets)
    for r in table('manifest'):
        k = r['variant'],r['case']
        log = Log(raw('/'.join((k[0],k[1]+'-1.log'))),r['source'])
        assert log.raw_hash==r['sha256'] and k not in baseline
        if k[0]=='control':
            assert log.raw_hash==targets[k[1]]['stock_log']
        b = baseline[k] = measure(log,rows[k[1]],k[0])
        m = verify_module(table(k[0]+'/loaded-modules'),r['source'],targets[k[1]],r['module'])
        assert m['host_sha256']==r['host'] and r['scene']==targets[k[1]]['scene_sha256']
        b.update(m)
        b['proof']='archive'
        for field,value in expected[k].items():
            if field in ('variant','series','case','rep'):
                continue
            if value=='':
                assert b[field]==''
            else:
                assert abs(float(value)-b[field])<=1.e-8,(k,field,value,b[field])
    assert len(baseline)==10
    for name in rows:
        for f in ('initial_sha256','setup_sha256'):
            assert baseline['control',name][f]==baseline['v5',name][f]
    return rows,baseline,targets

def discover(root,names,stock=None):
    if not root.is_dir() or (stock and not stock.is_dir()):
        raise ValueError('Expected a regression log directory')
    files = {}
    lookup = {n+s:n for n in names for s in ('-1.log','.log')}
    for folder,as_stock in [(root,False),(stock,True)]:
        if folder is None:
            continue
        for p in folder.rglob('*.log'):
            if p.name not in lookup:
                continue
            parts = p.relative_to(folder).parts[:-1]
            local_stock = any(part.lower()=='stock' for part in parts)
            if stock and not as_stock and (local_stock or stock.resolve() in p.resolve().parents):
                continue
            k = ('paired_stock' if as_stock or local_stock else 'candidate',lookup[p.name])
            if k in files:
                raise ValueError(f'Duplicate {k} in {files[k]} and {p}')
            files[k] = p
    return files

def observation(path, target, expected):
    # Operational checks only. The package owner must also verify build/source provenance.
    table = path.parent/'loaded-modules.csv'
    if not table.exists():
        assert not expected, f'Missing {table}'
        return dict(proof='unverified',host_sha256='',gpu_sha256='')
    return verify_module(analyse.rows(table),path,target,expected)

def verify_module(data,path,target,expected):
    m, = [r for r in data if r['case']==target['case']]
    actual = m['loaded_file_sha256'].lower()
    assert re.fullmatch('[0-9a-f]{64}',actual) and actual==m['expected_sha256'].lower()
    assert not expected or actual==expected.lower(), (path,actual,expected)
    assert m['exe_sha256'].lower() in (target['stock_host'],target['alternate_host']),path
    assert m['scene_sha256'].lower()==target['scene_sha256'],path
    assert m['verified']=='True' and m['exit_code']=='0' and not m['problem']
    assert int(m['observations'])>0 and m['nvcuda_seen']=='True'
    assert m['launch_utc']<=m['first_seen_utc']<=m['last_seen_utc']<=m['exit_utc']
    assert (m['frame_count'],m['gpu_enabled'],m['broadphase'],m['solver'])==('500','1','4','1')
    assert all(m[b+'_convex']=='True' for b in ('plate','left','right'))
    assert m['module'].lower().endswith('physxgpu_64.dll')
    return dict(proof='gpu_checked' if expected else 'record_only',
                host_sha256=m['exe_sha256'].lower(),gpu_sha256=actual)

def evaluate(root=None,stock=None,partial=False,gpu=None):
    if root is None and (stock or partial or gpu is not None):
        raise ValueError('Specify the candidate directory')
    if gpu is not None and not re.fullmatch('[0-9a-fA-F]{64}',gpu):
        raise ValueError('Expected a 64-digit hexadecimal GPU hash')
    rows,baseline,targets = controls()
    allrows = dict(baseline)
    if root is not None:
        files = discover(Path(root),rows,Path(stock) if stock else None)
        have = {name for arm,name in files if arm=='candidate'}
        peers = {name for arm,name in files if arm=='paired_stock'}
        if not have or (not partial and have!=set(rows)) or (peers and have!=peers) or (stock and not peers):
            raise ValueError(f'Incomplete or unmatched arms, candidate={sorted(have)}, stock={sorted(peers)}')
        for (arm,name),p in files.items():
            r = measure(Log(p.read_bytes(),str(p)),rows[name],arm)
            for f in ('initial_sha256','setup_sha256'):
                assert r[f]==baseline['control',name][f], (p,f)
            expected = STOCK if arm=='paired_stock' and gpu else gpu
            r.update(observation(p,targets[name],expected))
            if arm=='paired_stock' and r['gpu_sha256']:
                assert r['gpu_sha256']==STOCK,(p,'expected checked stock')
            allrows[arm,name] = r
        for arm in ('candidate','paired_stock'):
            observed = {v['gpu_sha256'] for (a,_),v in allrows.items() if a==arm and v['gpu_sha256']}
            assert len(observed)<=1,(arm,'inconsistent module hashes')
        for name in have:
            c = allrows['candidate',name]
            if gpu and c['host_sha256']==targets[name]['alternate_host']:
                assert name in peers, (name,'alternate host requires paired stock')
            if name in peers:
                h = allrows['paired_stock',name]['host_sha256']
                if c['host_sha256'] and h:
                    assert c['host_sha256']==h,(name,'different hosts for paired runs')
    def same(r,b):
        return int(all(r[f+'_sha256']==b[f+'_sha256'] for f in ('state','load','contact')))
    result = []
    for name in rows:
        for arm in ('control','v5','paired_stock','candidate'):
            if (arm,name) not in allrows:
                continue
            r = allrows[arm,name]
            stock_ref = allrows.get(('paired_stock',name),baseline['control',name])
            v = baseline['v5',name]
            result.append(dict(**r, same_archived_stock=same(r,baseline['control',name]),same_v5=same(r,v),
                               stock_ref=stock_ref['arm'],same_stock_ref=same(r,stock_ref),
                               minus_v5_peak_com_um=r['com_load_peak_um']-v['com_load_peak_um'],
                               minus_v5_loaded_deg=r['loaded_deg']-v['loaded_deg'],
                               minus_v5_support_pct=r['support_pct']-v['support_pct']))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('logs',type=Path,nargs='?',help='Regression suite only. May contain stock/ as a separate arm.')
    parser.add_argument('--stock',type=Path,help='Explicit paired stock folder')
    parser.add_argument('--partial',action='store_true',help='Allow fewer than five complete cases')
    parser.add_argument('--gpu-sha256',help='Require matching live module records and host pairing')
    parser.add_argument('--csv',type=Path,help='Write full measurements to a new file')
    args = parser.parse_args()
    if not args.logs and (args.stock or args.partial or args.gpu_sha256):
        parser.error('Specify the candidate directory')
    results = evaluate(args.logs,args.stock,args.partial,args.gpu_sha256)
    print('case               arm          proof         deep#  both  support%   COM um   preDeg  loadDeg  free dvz   equal')
    for r in results:
        tag = ('stock ' if r['same_archived_stock'] else '')+('V5' if r['same_v5'] else '')
        print(f"{r['case']:<18} {r['arm']:<13} {r['proof']:<13} {str(r['first_below_minus5']).strip() or '-':>4} "
              f"{r['load_two_sided']:>5} {r['support_pct']:>9.4f} {r['com_load_peak_um']:>9.2f} "
              f"{r['before_load_deg']:>8.5f} {r['loaded_deg']:>8.5f} {r['free_dvz_mm_s']:>10.5f}  {tag}")
    if args.csv:
        with args.csv.open('x',newline='',encoding='utf-8') as f:
            w = csv.DictWriter(f,results[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(results)
    print('Offline measurements. Verify source, build and return manifests before attributing a change.')

if __name__=='__main__':
    main()
