"""Compare supplied checkpoints to original GPU logs, standard library only."""
from pathlib import Path
from math import acos, atan2, degrees, hypot, remainder
import csv
import hashlib
import json
import struct

HERE = Path(__file__).resolve().parent
params = json.loads((HERE / "inputs.json").read_text())
n, t, k = [params[s] for s in ("normal_nominal", "pitch_axis_nominal", "up")]
columns = ["pitch_deg", "pitch_unwrapped_deg", "pitch_rate_rad_s", "yaw_deg",
           "relative_angle_3d_deg", "normal_impulse_Ns"]


def records(name):
    return list(csv.DictReader((HERE / name).read_text().splitlines()))


def dot(x, y):
    return sum(i*j for i, j in zip(x, y))


def cross(x, y):
    a, b, c = x
    d, e, f = y
    return b*f-c*e, c*d-a*f, a*e-b*d


def quat(pose):
    q = pose[3:7]
    return tuple(x/hypot(*q) for x in q)


def rotate(q, v):
    w = tuple(a + q[3]*b for a, b in zip(cross(q[:3], v), v))
    return tuple(a + 2*b for a, b in zip(v, cross(q[:3], w)))


def decode(run):
    case, build = run["id"], run["build"]
    blob = (HERE / f"{case}-{build}.log").read_bytes()
    assert hashlib.sha256(blob).hexdigest() == run["trace_sha256"]
    assert run["loaded_file_sha256"] == run["expected_sha256"]
    assert run["verified"] == run["nvcuda_seen"] == "True" and int(run["observations"]) > 0
    assert run["frame_count"] == "500" and run["gpu_enabled"] == run["solver"] == "1"
    lines = blob.decode().splitlines()
    assert lines[0] == "GPU enabled=1 broadphase=4 dt=0.004 solver=1"
    initial = [s for s in lines if s.startswith(("SUPPORT ", "MAT ", "BITS -1 "))]
    assert initial == (HERE / f"{case}-start.txt").read_text().splitlines()
    assert initial[0].endswith(" start=12 end=36")
    poses, impulses, first = {}, {}, []
    for line in lines:
        p = line.split()
        if line.startswith("BITS ") and p[3] == "pose":
            key = int(p[1]), p[2]
            assert len(p) == 17 and key not in poses
            poses[key] = tuple(struct.unpack(">f", bytes.fromhex(v))[0] for v in p[4:])
        if line.startswith("REACTION "):
            f = int(p[1])
            normal, j = tuple(map(float, p[5:8])), tuple(map(float, p[8:11]))
            magnitude = hypot(*j)
            assert hypot(*cross(normal, j)) <= 1e-7 * magnitude
            if f == 12 and case == "A":
                first.append((float(p[4]), magnitude))
            impulses[f] = impulses.get(f, 0.) + magnitude
    assert len(poses) == 1002
    out, unwrapped = {}, 0.
    for f in range(-1, 500):
        tip, plate = poses[f, "tip"], poses[f, "plate"]
        qt, qp = quat(tip), quat(plate)
        u = rotate(qt, n)
        a, b, c = (rotate(qp, axis) for axis in (n, t, k))
        pitch = degrees(atan2(-dot(u, c), dot(u, a)))
        unwrapped += remainder(pitch - unwrapped, 360.)
        rate = dot(tip[10:], b) - dot(plate[10:], b)
        yaw = degrees(atan2(dot(u, b), dot(u, a)))
        total = degrees(2*acos(min(1., abs(dot(qt, qp)))))
        out[case, f] = [pitch, unwrapped, rate, yaw, total, impulses.get(f, 0.)]
    assert min(f for f, j in impulses.items() if j > 0) == 12
    if case == "A":
        # At the common pre-load pose the principal pitch axis is t.
        # Project the moment of the reported normal impulses using world z.
        info = params["cases"][0]
        thrust = info["applied_to_tip_about_com_world"]
        applied = dot(thrust["moment_Nm"], t) * params["step_s_binary32"]
        zcom = poses[11, "tip"][2] + info["tip"]["com_in_actor_m"][2]
        reaction = sum((z-zcom)*j for z, j in first)
        estimate = (applied + reaction) / info["tip"]["principal_inertia_kg_m2"][1]
        print(case, build, "frame 12 (z m, impulse N s)", first, "estimated rate", estimate,
              "measured", out[case, 12][2])
    later = [(f, round(j*1e6, 6)) for f, j in impulses.items() if f > 36 and j > 1e-9]
    print(case, build, "post-load impulses above 0.001 micro-N s (frame, micro-N s)", later)
    return out


def read_checkpoints(name):
    out = {}
    for row in records(name):
        case, f = row["case"], int(row["frame"])
        assert abs(float(row["end_s"]) - (f+1)*params["step_s_nominal"]) < 1e-12
        assert (case, f) not in out
        out[case, f] = [float(row[key]) for key in columns]
    return out


def main():
    assert params["load_frames_inclusive"] == [12, 36] and params["step_s_nominal"] == .004
    traces = {"event": read_checkpoints("checkpoints_reference.csv"),
              "discrete": read_checkpoints("checkpoints_discrete_4ms.csv"),
              "control": {}, "v5": {}}
    keys = traces["event"].keys()
    assert len(keys) == 32 and keys == traces["discrete"].keys()
    runs = records("runs.csv")
    assert len(runs) == 4 and len({r["scene_sha256"] for r in runs}) == 1
    for run in runs:
        traces[run["build"]].update(decode(run))
    with (HERE / "comparison.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["case", "frame", "end_ms", "source", *columns])
        for case, frame in sorted(keys):
            for source, data in traces.items():
                values = data[case, frame]
                writer.writerow([case, frame, (frame+1)*4, source, *[f"{x:.12g}" for x in values]])
                if frame in (12, 13, 36, 37, 499):
                    print(case, frame, source, *(round(x, 7) for x in (*values[:-1], values[-1]*1e6)))


if __name__ == "__main__":
    main()
