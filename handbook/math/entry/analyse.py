"""Small CSV helpers for the crossing reconstruction."""
from pathlib import Path
import csv
here=Path(__file__).resolve().parent
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def dump(p,r):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]))
        w.writeheader()
        w.writerows(r)
