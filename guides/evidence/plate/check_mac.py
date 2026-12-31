from decode import extract,fields,here,work
import csv,collections
base=work/'independent'
modes={n:extract(n) for n in (0,4,6,3)}
counts=collections.Counter()
for code in 'APNRFVJM':
    f=base/f'device_{code}.csv'
    with f.open(newline='') as inp:rows=list(csv.DictReader(inp))
    for mode,t in modes.items():
        for frame in (19,20):
            start=t['groups'][frame]['firstOrdinal']-1
            end=t['groups'][frame+1]['firstOrdinal']-1
            rec=[t['rows'][i]for i in range(start,end) if t['markers'][i]==code]
            ref=[r for r in rows if int(r['mode'])==mode and int(r['frame'])==frame]
            assert len(ref)==len(rec),(code,mode,frame,len(ref),len(rec))
            for r,x in zip(rec,ref):
                assert all(r[f]==float(x[f])for f in fields[code]),(code,mode,frame,r,x)
            counts[code]+=len(rec)
print('Matched all fields:',counts,sum(counts.values()))
