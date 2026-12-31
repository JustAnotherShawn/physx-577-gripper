"""Independent, local velocity and pose projections. Python 3.10+, standard library."""
import csv
from math import cos, hypot, isclose, sin
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
PUSH = HERE.parent
EX, EY, EZ = [(1., 0., 0.), (0., 1., 0.), (0., 0., 1.)]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def add(a, b, scale=1.):
    return tuple(x+scale*y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x*k for x in a)


def unit(a):
    return mul(a, 1/hypot(*a))


def cross(a, b):
    i, j, k = a
    x, y, z = b
    return j*z-k*y, k*x-i*z, i*y-j*x


def rotate(q, x):
    return add(x, cross(q[:3], add(cross(q[:3], x), x, q[3])), 2)


def vec(r, field):
    return tuple(r[field+"."+axis] for axis in "xyz")


def snapshot():
    """Only incoming state and contact preparation, with no final impulses."""
    text = (PUSH / "logs/push-0/original_10-1.log").read_text()
    lines = [line for line in text.splitlines()
             if (line.startswith("BITS -1 ") and " mass " in line)
             or (line.startswith("BITS 19 ") and " pose " in line)
             or line.startswith("INTERVAL 20 ")]
    return "\n".join(lines)+"\n"


def input_slice(key):
    with (PUSH / "data" / f"device_{key}.csv").open() as f:
        result = [r for r in csv.DictReader(f) if r["mode"]=="0" and r["frame"]=="20"]
    if key == "P":
        return result
    if key == "A":
        return result[:1]
    fields = ["mode","frame","seq"] + (["qB","gearRatio"] if key=="M" else ["maxJointVel"])
    return [{k:result[0][k] for k in fields}]


def write_csv(path, data):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=data[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def device(key):
    file = HERE / f"input_{key}.csv"
    if (PUSH / "data" / f"device_{key}.csv").is_file():
        data = input_slice(key)
        if "--write" in sys.argv:
            write_csv(file,data)
        assert list(csv.DictReader(file.read_text().splitlines())) == data
    return [{k:float(v) for k,v in r.items()}
            for r in csv.DictReader(file.read_text().splitlines())]


def host():
    file = HERE / "start.txt"
    if (PUSH / "logs/push-0/original_10-1.log").is_file():
        data = snapshot()
        if "--write" in sys.argv:
            file.write_text(data)
        assert file.read_text() == data
    text = file.read_text()
    assert "INTERVAL 20 835 5" in text
    states = {}
    for line in text.splitlines():
        w = line.split()
        if line.startswith("BITS ") and w[3] in ("mass", "pose"):
            states[int(w[1]), w[2], w[3]] = tuple(struct.unpack(">f", bytes.fromhex(h))[0] for h in w[4:])
    return states


poses = host()
pm = poses[-1, "plate", "mass"]
plate = poses[19, "plate", "pose"]
mass = pm[0]
jaw_mass = poses[-1, "link7", "mass"][0]
assert jaw_mass == poses[-1, "link8", "mass"][0]
q = unit(plate[3:7])
com = add(plate[:3], rotate(q, pm[4:7]))
axes = [rotate(q, rotate(unit(pm[7:11]), x)) for x in (EX,EY,EZ)]


def inertia(v, power=1):
    out = (0., 0., 0.)
    for axis, moment in zip(axes, pm[1:4]):
        out = add(out, axis, dot(v, axis)*moment**power)
    return out


def kinetic(u):
    return .5 * (mass*dot(u[:3], u[:3]) + dot(inertia(u[3:6]), u[3:6]))


def total(u):
    return kinetic(u) + jaw_mass * u[6]**2


def contact_id(r):
    return ("L" if r["normal.x"] < 0 else "R") + str(int(r["j"]))


points = {contact_id(row): row for row in device("P")}
names = ["L0", "L1", "R0", "R1"]
assert set(points) == set(names)
p = [points[name] for name in names]
dt = p[0]["totalDt"]
gaps = [r["totalError"] for r in p]
arms = [add(vec(r, "point"), com, -1) for r in p]
sigma = (1, 1, -1, -1)
a0 = device("A")[0]
smax = device("J")[0]["maxJointVel"]
q7 = -poses[19, "link7", "pose"][0]
mu0 = a0["staticFrictionCof"]
# Incoming solver state before the first row. Rigid angular speeds in the
# captured row are scaled by I^(1/2), so convert to ordinary world rad/s.
start = vec(a0,"linVel1") + inertia(vec(a0,"angVel1"), -.5) + (a0["linVel0.x"],)
assert abs(start[6]-smax) < 1e-7 and abs(smax-.1)<1e-7 and abs(mu0-.25)<1e-7
assert abs(q7 - device("M")[0]["qB"]) < 2e-9
assert abs(dt-5e-6)<1e-12
assert hypot(*add(plate[7:13],start[:6],-1)) < 2e-4

# Generalized coordinates are plate COM v, world omega, jaw closing speed s.
# Jaw velocities along X are (+s, -s), exactly satisfying the mimic relation.
basis, rows = [], []
for i, r in enumerate(p):
    n = mul(unit(vec(r,"normal")), -1)  # points towards the plate
    t = unit(cross(EZ,n))
    axes_i = (n,t,cross(n,t))
    basis.append(axes_i)
    rows.append([d + cross(arms[i],d) + (-sigma[i]*d[0],) for d in axes_i])
    assert abs(dot(rows[i][0],start) - r["vrel"]) < 3e-6
    assert r["targetVelocity"] == r["restitution"] == r["restDistance"] == 0
    h = rows[i][0]
    assert abs(h[6]**2/jaw_mass - r["resp0"]) < 2e-5
    assert abs(1/mass + dot(h[3:6],inertia(h[3:6],-1)) - r["resp1"]) < 1e-5


def rates(u):
    return [dot(triad[0],u) for triad in rows]


def project(u, bound, mu, limit, drive_h=0., opening=q7, reverse=False):
    """Plastic normal complementarity and a circular Coulomb disk at each point.

    Sequential projections solve a fixed set of simultaneous equations. The
    order is reversed in an independent check. No delta is integrated in time.
    """
    k, c = 400., 80.
    ms = 2*jaw_mass + drive_h*(c + drive_h*k)  # backward Euler in s only
    v = u[:6] + ((2*jaw_mass*u[6]+drive_h*k*opening)/ms,)
    def response(j):
        return mul(j[:3],1/mass) + inertia(j[3:6],-1) + (j[6]/ms,)
    d = [[response(h) for h in triad] for triad in rows]
    tn = [1/dot(h[0],w[0]) for h,w in zip(rows,d)]
    tt = [1/(dot(h[1],w[1])+dot(h[2],w[2])) for h,w in zip(rows,d)]
    impulse = [[0.,0.,0.] for _ in p]
    stop = 0.
    order = tuple(reversed(range(4))) if reverse else tuple(range(4))
    for sweep in range(20000):
        largest = 0.
        for i in order:
            n,a,b = rows[i]
            ln,la,lb = impulse[i]
            new = max(0.,ln+tn[i]*(bound[i]-dot(n,v)))
            largest = max(largest, abs(new-ln)/tn[i])
            v = add(v,d[i][0],new-ln)
            x,y = la-tt[i]*dot(a,v), lb-tt[i]*dot(b,v)
            length = hypot(x,y)
            if length > mu*new:
                x,y = mul((x,y),mu*new/length)
            v = add(add(v,d[i][1],x-la),d[i][2],y-lb)
            largest = max(largest,hypot(x-la,y-lb)/tt[i])
            impulse[i] = [new,x,y]
        unclipped = v[6]-stop/ms
        clipped = min(limit,max(-limit,unclipped))
        largest = max(largest,abs(v[6]-clipped))
        v = v[:6]+(clipped,)
        stop = ms*(clipped-unclipped)
        if largest < 1e-12:
            break
    else:
        raise ArithmeticError(("no convergence",bound,mu,limit,largest))
    drive = drive_h*(k*opening-(c+drive_h*k)*v[6])
    assert abs(drive) <= 100*drive_h + 1e-14
    assert stop*v[6] <= 1e-13
    assert abs(stop)*(limit-abs(v[6])) < 1e-11
    assert abs(v[6]) <= limit+1e-11
    err = 0.
    for i, (j,x,y) in enumerate(impulse):
        n,a,b = rows[i]
        margin = dot(n,v)-bound[i]
        err = max(err, abs(margin) if j>1e-10 else max(0.,-margin))
        # First-order optimality of the post-impact Coulomb disk.
        slip = dot(a,v), dot(b,v)
        assert hypot(x,y) <= mu*j + 1e-12
        assert abs(dot((x,y),slip)+mu*j*hypot(*slip)) < 1e-10
    assert err < 1e-9
    return v, impulse, drive, stop, sweep+1, err


def world_impulse(i, local):
    out = (0., 0., 0.)
    for d, value in zip(basis[i],local):
        out = add(out,d,value)
    return out


def balance(v,impulse,drive,stop):
    dp = mul(add(v[:3],start[:3],-1),mass)
    dl = inertia(add(v[3:6],start[3:6],-1))
    jaw_target = 2*jaw_mass*(v[6]-start[6])
    force = torque = (0.,0.,0.)
    jaw = drive+stop
    for i,j in enumerate(impulse):
        x = world_impulse(i,j)
        force = add(force,x)
        torque = add(torque,cross(arms[i],x))
        jaw -= sigma[i]*x[0]
    errs = (hypot(*add(dp,force,-1)),hypot(*add(dl,torque,-1)),abs(jaw_target-jaw))
    assert max(errs)<1e-10, errs
    return dict(**{"dP"+a+"_Ns":x for a,x in zip("xyz",dp)},
                **{"dL"+a+"_Nms":x for a,x in zip("xyz",dl)},
                error_P_Ns=errs[0],error_L_Nms=errs[1],error_jaw_Ns=errs[2])


def targets(g,h,cap=0.):
    return [min(cap,-gap/h) for gap in g]


def impact(mu,limit,motor,reverse):
    """Free approach to the first new touch, perfectly inelastic hit, remaining step."""
    def free(h):
        s = ((2*jaw_mass*start[6]+h*400*q7)/(2*jaw_mass+h*(80+400*h))
             if motor else start[6])
        assert abs(s) <= limit
        return start[:6]+(s,)
    def approach(h):
        return mul(add(start,free(h)),.5*h)
    def future(h):
        return add(gaps,rates(approach(h)))
    assert gaps[3] > 0 > future(dt)[3]
    assert rates(start)[0] > 0 and rates(start)[1] > 0 and future(dt)[2] > 0
    lo, hi = 0.,dt
    for _ in range(60):
        mid = .5*(lo+hi)
        if future(mid)[3] > 0:
            lo = mid
        else:
            hi = mid
    tau = .5*(lo+hi)
    u = free(tau)
    disp = approach(tau)
    h = dt-tau
    g = future(tau)
    assert abs(g[3])<1e-15
    hit = project(u,targets(g,h),mu,limit,reverse=reverse)
    end = project(hit[0],targets(g,h),mu,limit,h if motor else 0.,q7-disp[6],reverse)
    v = end[0]
    moved = add(disp,v,h)
    drive = 2*jaw_mass*(u[6]-start[6])+end[2]
    impulses = [add(x,y) for x,y in zip(hit[1],end[1])]
    return (v,impulses,drive,hit[3]+end[3],max(hit[4],end[4]),max(hit[5],end[5])),mul(moved,1/dt),tau


def solve(method,mu,limit,motor,cap,reverse):
    if method == "impact":
        return impact(mu,limit,motor,reverse)
    bound = targets(gaps,dt,cap if method=="coupled" else 0.)
    res = project(start,bound,mu,limit,dt if motor else 0.,q7,reverse)
    return res,res[0],0.


def finite_pose_check(v,pose):
    """Sensitivity to the frozen inertia and first-order lever motion assumptions."""
    theta = mul(pose[3:6],dt)
    a = hypot(*theta)
    delta = mul(theta,sin(.5*a)/a)+(cos(.5*a),)
    back = mul(delta[:3],-1)+(delta[3],)
    L = inertia(v[3:6])
    # Preserve angular momentum through the pose update, recompute omega.
    omega = rotate(delta,inertia(rotate(back,L),-1))
    dE = .5*dot(L,add(omega,v[3:6],-1))
    gap_error = max(abs(dot(base[0],add(add(rotate(delta,r),r,-1),cross(theta,r),-1)))
                    for r,base in zip(arms,basis))
    return dict(rotated_inertia_dKE_J=dE,max_fixed_normal_gap_error_m=gap_error)


def forecast(method="impact",mu=mu0,limit=smax,motor=True,cap=3.):
    res,motion,tau = solve(method,mu,limit,motor,cap,False)
    v,impulse,drive,stop,it,err = res
    other = solve(method,mu,limit,motor,cap,True)[0]
    assert hypot(*add(other[0],v,-1))<1e-9
    for x,y in zip(other[1],impulse):
        assert hypot(*add(x,y,-1)) < 1e-9
    # Geometry-only projection. Its motion is measured in m/s and rad/s.
    # No part of this additional correction is stored in v or the impulses.
    if method == "coupled":
        pose = motion
    else:
        pose,_,_,_,_,pose_err = project(motion,targets(gaps,dt,cap),0.,limit)
        assert pose_err < 1e-9 and kinetic(v)<kinetic(start)
    uncorrected = add(gaps,rates(motion),dt)
    corrected = add(gaps,rates(pose),dt)
    assert min(g1-g0-min(-g0,cap*dt) for g0,g1 in zip(gaps,corrected))>-1e-12
    details = {}
    for i,name in enumerate(names):
        j,x,y = impulse[i]
        details.update({name+"_normal_Ns":j,name+"_tangent_Ns":hypot(x,y),
                        name+"_rate_m_s":rates(v)[i],
                        name+"_raw_um":1e6*uncorrected[i],
                        name+"_corrected_um":1e6*corrected[i]})
    return dict(method=method,mu=mu,limit_m_s=limit,motor=int(motor),cap_m_s=cap,
                touch_us=tau*1e6 if tau else "",left_Ns=sum(x[0] for x in impulse[:2]),
                right_Ns=sum(x[0] for x in impulse[2:]),KE_J=kinetic(v),
                delta_KE_J=kinetic(v)-kinetic(start),delta_total_J=total(v)-total(start),
                spin_rad_s=hypot(*v[3:6]),wz_rad_s=v[5],closing_m_s=v[6],
                drive_Ns=drive,limit_Ns=stop,pose_closing_m_s=pose[6],
                pose_extra_rotation_rad=hypot(*add(pose[3:6],motion[3:6],-1))*dt,
                pose_extra_translation_m=hypot(*add(pose[:3],motion[:3],-1))*dt,
                **details,**balance(v,impulse,drive,stop),**finite_pose_check(v,pose),
                sweeps=it,max_normal_error_m_s=err)


def cases():
    for mu in (mu0,0.,.5):
        yield forecast(mu=mu)
    yield forecast(motor=False)
    yield forecast(limit=100.)
    yield forecast(cap=.1)
    for mu in (mu0,0.):
        yield forecast("end_gap",mu)
        for cap in (.1,1.5,2.,2.5,3.):
            yield forecast("coupled",mu,cap=cap)


def verify():
    results = list(cases())
    assert len(results)==18 and device("M")[0]["gearRatio"]==1.
    # Exact one-contact check, given the independently verified active set.
    frless = next(r for r in results if r["method"]=="end_gap" and r["mu"]==0)
    row = rows[3][0]
    assert frless["closing_m_s"] == -smax and frless["left_Ns"] == 0.
    response = 1/mass + dot(row[3:6],inertia(row[3:6],-1))
    closed = (-gaps[3]/dt-dot(row,start)-row[6]*(-smax-start[6]))/response
    assert abs(closed-frless["right_Ns"])<1e-10
    # Pose-only cap changes do not alter any physical impulses or velocities.
    for key in ("KE_J","wz_rad_s","left_Ns","right_Ns","drive_Ns","limit_Ns","closing_m_s"):
        assert results[0][key] == results[5][key]
    assert results[0]["L0_corrected_um"]>results[5]["L0_corrected_um"]
    out = HERE / "predictions.csv"
    if "--write" in sys.argv:
        write_csv(out,results)
    saved = list(csv.DictReader(out.read_text().splitlines()))
    assert len(saved)==len(results)
    for expected,actual in zip(saved,results):
        assert expected.keys() == actual.keys()
        for key,value in actual.items():
            if key=="sweeps":  # floating point convergence counts may vary
                continue
            if isinstance(value,str):
                assert expected[key]==value
            else:
                assert isclose(float(expected[key]),value,rel_tol=1e-8,abs_tol=1e-9),key
    print("Matched",len(results),"one-step forecasts. Incoming plate KE",kinetic(start),"J")
    for row in results:
        print(*(round(x,7) if isinstance(x,float) else x for x in list(row.values())[:12]))


if __name__ == "__main__":
    verify()
