"""Recompute geometric support bounds and verify trace provenance. Assisted by Codex."""
import csv, math
from itertools import product
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def unit(v):return tuple(x/math.hypot(*v) for x in v)
def cross(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
def axes(p):
    x,y,z,w=unit(p[3:7])
    return ((1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)),
            (2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)),
            (2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
def points(p,vs):
    ax=list(zip(*axes(p)))
    return [tuple(a+dot(row,v) for a,row in zip(p,ax)) for v in vs]
def gap(a,b,axis):
    u=[dot(v,axis) for v in a];v=[dot(w,axis) for w in b]
    return max(min(v)-max(u),min(u)-max(v))
def spacing(p,q,vs,ws):
    a=points(p,vs);b=points(q,ws)
    ax=axes(p);bx=axes(q)
    dirs=[*ax,*bx,*[cross(x,y) for x,y in product(ax,bx)]]
    # Complete family of separating axes for two boxes.
    sat=max(gap(a,b,unit(d)) for d in dirs if math.hypot(*d)>1e-12)
    if sat<=0:return (sat*1000,sat*1000)
    # The closest vertex pair may only give an upper bound. Its support planes bound from below.
    x,y=min(product(a,b),key=lambda xy:math.dist(*xy))
    lo=max(sat,gap(a,b,unit(sub(x,y))))
    hi=math.dist(x,y)
    assert hi>=lo-1e-11
    return (1000*lo,1000*hi)

def check_inputs(root):
    directory=root/'inputs'
    with (directory/'measurements.csv').open() as f:
        measured={(r['case'],r['frame']):float(r['sat_mm']) for r in csv.DictReader(f)}
    assert len(measured)==74
    def numbers(line):return tuple(map(float,line.split()))
    lines=iter((directory/'fixed.txt').read_text().splitlines())
    cases={}
    keys=[]
    for header in lines:
        scene,count=header.split()
        raw=[next(lines) for _ in range(28)]
        verts=[[numbers(line) for line in raw[j:j+8]] for j in (0,14)]
        for _ in range(int(count)):
            frame,a,b=[next(lines) for _ in range(3)]
            key=(scene,frame)
            cases[key]=raw+[frame,a,b]
            for order in ['jawA','plateA']:
                keys.append((*key,order,'0'))
                if scene.startswith('skew') and frame=='1':keys.append((*key,order,'1'))
            if '_link' in scene:
                assert abs(spacing(numbers(a),numbers(b),*verts)[0]-measured[key])<1.e-8,key
    assert len(cases)==107 and len(keys)==220 and set(measured).issubset(cases)
    for mode in ['fast','off']:
        with (root/'expected'/(mode+'.csv')).open() as f:
            rows=list(csv.DictReader(f))
        assert [(r['case'],r['frame'],r['order'],r['warm']) for r in rows]==keys
        assert all(float(r['sat_mm'])==measured[r['case'],r['frame']] for r in rows if r['sat_mm'])
    source={}
    for line in (directory/'traces.txt').read_text().splitlines():
        if line.startswith('original_'):scene=line
        else:
            no,tag,kind,*values=line.split()
            assert tag=='ROOT'
            source[scene,int(no)]=dict(v.split('=',1) for v in values)
    lines=iter((directory/'direct.txt').read_text().splitlines())
    for name,frame,rel,i,j in [('10_link7','135',2,4,10),('10_link8','135',1,3,8),('9p999999_link7','140',32,33,36)]:
        assert next(lines)==name+' 1'
        assert [next(lines) for _ in range(31)]==cases[name,frame]
        scene='original_'+name.split('_')[0]+'-root.log'
        for row,field in [(rel,'rel'),(i,'w'),(j,'w'),(j,'d')]:
            assert next(lines)==source[scene,row][field].replace(',',' ')
    assert not list(lines)
    print('Verified 107 fixed poses, 74 box support bounds and 3 recorded witness pairs')
