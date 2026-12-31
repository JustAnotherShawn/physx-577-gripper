"""Rebuild the device and plate ledgers in a temporary directory. Assisted by Codex"""
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
root = here.parent
if not __debug__:
    raise SystemExit("Run with Python assertions enabled")

def read(p):
    with p.open(encoding="utf-8-sig", newline="") as src:
        yield from csv.DictReader(src)

def compare(a, b):
    if a.read_bytes() == b.read_bytes():
        return
    for i, (x, y) in enumerate(zip(read(a), read(b), strict=True)):
        assert x.keys() == y.keys(), a.name
        for k in x:
            if x[k] != y[k]:
                assert math.isclose(float(x[k]), float(y[k]), rel_tol=1e-8, abs_tol=1e-12), (a.name, i, k)

def check():
    for line in (here/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        path = root / name
        assert path.resolve().is_relative_to(root)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
    idx = root/"indexes"
    files = {r["file_id"]:r for r in read(idx/"files.csv")}
    legacy = {r["solver_id"]:r["file_id"] for r in read(idx/"solver-files.csv")}
    assert len(files) == 2372 and len(legacy) == 2358
    for p in idx.glob("*guide-locations.csv"):
        for r in read(p):
            link = r.get("link") or r["guide_link"]
            key = link.split("#src/")[1].split("/")[0]
            if p.name.startswith("solver-"):
                key = legacy[key]
            assert files[key]["path"] == r["file"], (p, link)
    for name in ("calls", "functions", "control-flow", "writes"):
        assert all(not files[row["file_id"]]["path"].startswith("lab/") for row in read(idx/(name+".csv")))
    print("Checked published hashes and index joins.", flush=True)
    with tempfile.TemporaryDirectory() as folder:
        d = Path(folder)
        for name in ("runs", "independent"):
            shutil.copytree(here/name, d/name)
        (d/"plate").mkdir()
        for p in [*here.glob("*.py"), *(here/"plate").glob("*.py")]:
            shutil.copyfile(p, d/p.relative_to(here))
        for args in (["audit_j577.py","runs"], ["extract.py"], ["analysis_tables.py"], ["plate/ledger.py"], ["plate/check_mac.py"]):
            subprocess.run([sys.executable, "-B", *args], cwd=d, check=True)
        tables = [*here.glob("*.csv"), *(here/"ledger").glob("*.csv"), *(here/"plate").glob("*.csv")]
        for p in tables:
            compare(p,d/p.relative_to(here))
        x, y = [json.loads((p/"plate/validation.json").read_text()) for p in (here,d)]
        assert x.keys() == y.keys()
        for k in x:
            assert math.isclose(x[k], y[k], rel_tol=1e-8, abs_tol=1e-12), k
        print(f"Recomputed {len(tables)} tables and plate validation metrics. No GPU execution.")

if __name__ == "__main__":
    check()
