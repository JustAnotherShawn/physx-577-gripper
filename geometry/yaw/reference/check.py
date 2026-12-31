"""Cross-check phase ordering and translate the recorded energy tests into screen flags."""
from evaluate import *
def readcsv(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def sequence(lines,groups):
    bystep=defaultdict(list)
    for s in lines:
        typ=s.split(' ',1)[0]
        if typ not in groups:continue
        n=int(s.split()[1]) if typ=='BITS' else int(s.split()[1][6:]) if typ=='CONTACT' else json.loads(s[6:])['frame']
        bystep[n].append(s)
    return bystep
def folder(build,i):return here/'raw'/f'challenge-{build}-{i}'
def raw(build,i):return (folder(build,i)/'original_10-1.log').read_text().splitlines()
def compare(build,i):
    before=raw('v5',i);after=raw(build,i)
    if build=='v5':
        before=(here/'original-slow-2.log').read_text().splitlines()
    assert [p for p in before if p.startswith('INTERVAL ')]==[p for p in after if p.startswith('INTERVAL ')]
    assert [p for p in before if p.startswith('BITS -1 ')]==[p for p in after if p.startswith('BITS -1 ')]
    result={}
    for typ in ['BITS','STATE','CONTACT']:
        a=sequence(before,[typ]);b=sequence(after,[typ])
        keys=sorted(set(a)|set(b)) if build!='v5' or typ!='BITS' else list(range(-1,101))
        result[typ]=next((n for n in keys if a.get(n)!=b.get(n)),'')
    return result
def screen(build):
    rows=readcsv(here/(build+'.csv'));assert [int(r['mode']) for r in rows]==list(range(20))
    frames=readcsv(here/(build+'-steps.csv'))
    assert len(frames)==10020
    assert rows[0]['initial_sha256']==rows[2]['initial_sha256']==rows[3]['initial_sha256']
    assert len({readcsv(folder(build,k)/'loaded-modules.csv')[0]['exe_sha256'] for k in range(20)})==1
    table=[]
    for r in rows:
        i=int(r['mode']);s=frames[i*501:(i+1)*501]
        assert all([int(row['mode'])==i and int(row['n'])==j-1 for j,row in enumerate(s)])
        limit=max(1e-6,float(r['initial_J'])*.001)
        excess=float(r['excess_J'])
        j0=next((j for j,row in enumerate(s) if float(row['depth_mm'])>.001),None)
        j1=next((j for j,row in enumerate(s) if j0 is not None and j>j0 and float(row['depth_mm'])<=.001),None)
        j2=next((j for j,row in enumerate(s) if j1 is not None and j>j1 and float(row['depth_mm'])>.001),None)
        stamp=lambda j:'' if j is None else s[j]['end_us']
        mn=0
        worst=(0.,0,0)
        for j,row in enumerate(s):
            e=float(row['total_J'])
            if e<float(s[mn]['total_J']):mn=j
            d=e-float(s[mn]['total_J'])
            if d>worst[0]:worst=(d,mn,j)
        pos=next((j for j,row in enumerate(s) if float(row['depth_mm'])<=.001),None)
        peakAfter=max((float(row['depth_mm']) for row in s[pos+1:]),default=0) if pos is not None else ''
        work=[float(v['total_J'])-float(u['total_J']) for u,v in zip(s,s[1:])]
        gain=max(work)
        where=work.index(gain)
        T=dict(mode=i,name=names[i],energy_gain_review=int(excess>limit),remaining_depth_review=int(float(r['end_depth_mm'])>.001),review_J=limit,peak_above_start_J=excess,largest_step_gain_J=gain,step_start_us=s[where]['end_us'],step_end_us=s[where+1]['end_us'],worst_after_within_1um_mm=peakAfter,max_jaw_mps=r['max_jaw_speed'])
        T.update(first_over_1um_us=stamp(j0),first_return_to_1um_us=stamp(j1),next_over_1um_us=stamp(j2),
                 rebound_J=worst[0],from_min_us=stamp(worst[1]),rebound_peak_us=stamp(worst[2]))
        if build!='v5':
            assert readcsv(folder(build,i)/'loaded-modules.csv')[0]['exe_sha256']==readcsv(folder('v5',i)/'loaded-modules.csv')[0]['exe_sha256']
            c=compare(build,i)
            T.update({'first_changed_'+k:v for k,v in c.items()})
        table.append(T)
    if build=='v5':
        print('Repeat vs SLOW 2',compare('v5',0))
    save(here/(build+'-screen.csv'),table)
    for col in ['energy_gain_review','remaining_depth_review']:
        print(col,[r['mode'] for r in table if r[col]])
    return table
if __name__=='__main__':screen(sys.argv[1] if len(sys.argv)>1 else 'v5')
