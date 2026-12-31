"""Run only offline measurements and analytical controls. Assisted by Codex"""
import csv
import hashlib
import math
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def table(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def check_files():
    names = set()
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        p = ROOT / name
        assert name not in names and p.resolve().is_relative_to(ROOT)
        assert sha(p) == digest, name
        names.add(name)
    print(f"Verified {len(names)} files", flush=True)

def compare_summaries():
    recovery = table("recovery.csv")
    assert len(recovery) == 20
    for arm in ("stock", "V5"):
        rows = table("yaw-controls/reference/" + arm.lower() + ".csv")
        for i, (p, q) in enumerate(zip(recovery, rows, strict=True)):
            assert p["test"] == q["mode"] == str(i)
            assert p["case"] == q["label"] and p["initial_sha256"] == q["initial_sha256"]
            for field, value in p.items():
                if field.startswith(arm + "_"):
                    assert float(value) == float(q[field[len(arm)+1:]])
    grip = {(r["variant"], r["case"]): r for r in table("corner-refresh/grips.csv")}
    originals = table("original-scenes/originals.csv")
    assert len(originals) == 6
    for x in originals:
        name = x["scene"].removeprefix("plate_").removesuffix("mm.usda").replace("10p00", "10")
        y = grip[x["variant"], "original_" + name]
        for field in ("first_frame", "first_sep_mm", "peak_drift_mm", "state_sha256", "contact_sha256"):
            assert x[field] == y[field], (field, name)
        records = table("corner-refresh/prior/pc/" + x["variant"] + "/gripper/loaded-modules.csv")
        module, = [m for m in records if m["case"] == y["case"]]
        for field, source in [("gpu_sha256", "loaded_file_sha256"), ("host_sha256", "exe_sha256"), ("scene_sha256", "scene_sha256")]:
            assert x[field] == module[source], (field, name)
    print("Six original records and twenty paired recovery rows cross-checked", flush=True)

def check_packets():
    root = "studies/Trace044/"
    groups = defaultdict(list)
    for r in table(root + "packet-visits.csv"):
        assert r["row_exact"] == "1"
        if int(r["toward"]):
            groups[r["mode"], r["id"]].append(r)
    totals = table(root + "packet-calls.csv")
    assert len(groups) == len(totals) == 20
    for total in totals:
        rows = groups.pop((total["mode"], total["id"]))
        assert [int(r["visit"]) for r in rows] == list(range(80))
        values = [float(r["post_uNs"]) for r in rows]
        deltas = [float(r["delta_uNs"]) for r in rows]
        assert all(abs(v - old - delta) < 1e-8 for v, old, delta in zip(values, [0]+values, deltas))
        weighted = math.fsum(d*(1-i/64) for i,d in enumerate(deltas[:64]))
        assert abs(weighted - math.fsum(values[:64])/64) < 1e-8
        for field, observed in [("peak_uNs", max(values)), ("J_uNs", values[-1]), ("W_uNs", weighted)]:
            assert abs(float(total[field])-observed) < 1e-8, field
    assert not groups
    print("Twenty CPU traces checked for net impulse and the time-weighted impulse", flush=True)

def check_replays():
    jobs = {
        "stock": ["check.py"],
        "corner-baseline": ["audit.py"],
        "corner-refresh": ["replay.py"],
        "yaw-controls": ["test.py"],
        "speed-limit": ["verify_t1.py", "momentum.py", "t1_predict.py"],
        "rotation-storage": ["experiment.py"],
        "sleep-motion": ["test_motion.py", "motion.py"],
    }
    for name, scripts in jobs.items():
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)/name
            shutil.copytree(ROOT/name, work)
            for script in scripts:
                print(f"Checking {name}/{script}", flush=True)
                subprocess.run([sys.executable, "-B", script], cwd=work, check=True)
            if name in ("speed-limit", "corner-baseline"):
                outputs = ["speed-predictions.csv"] if name=="speed-limit" else ["summary.csv", "events.csv", "frames.csv"]
                for path in outputs:
                    for x, y in zip(table(work/path), table(ROOT/name/path), strict=True):
                        assert x.keys() == y.keys()
                        for k in x:
                            if x[k] != y[k]:
                                assert math.isclose(float(x[k]), float(y[k]), rel_tol=1e-8, abs_tol=1e-9), (k,x[k],y[k])

if __name__ == "__main__":
    if not __debug__ or sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or later, without -O.")
    check_files()
    compare_summaries()
    check_packets()
    check_replays()
    print("Offline replay complete. No live PhysX run.")
