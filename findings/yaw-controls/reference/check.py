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
