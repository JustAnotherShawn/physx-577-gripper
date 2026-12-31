# Upward final slip does not restore the planar Coulomb bound

[Experiment index](../README.md) · Historical simulation notes · Third-Axis

All four reconstructed vertical slips end positive in GPU SYNCPOSE call 308. That fact alone cannot exclude passive 3D sliding. A sufficiently sideways slip can direct the friction largely along Y, allowing normal torque and the torque of sideways friction to raise the minimum vertical slip. This gives a necessary condition to test within a call and a counterexample to the proposed inference. It leaves the physical feasibility of the measured history open.

## A condition on the loaded path

Use the independent fixed-geometry reference extended to three dimensions. Assume constant diagonal world inertia, fixed anchors, finite nonnegative X-directed normal loads, a jaw with zero tangential velocity and no external tangent force, damping or gyroscopic term. Let m = 1.24 kg, (Ix,Iy,Iz) = (0.01411254,0.00943474,0.00469846) kg m², |x| ≤ b = 0.005 m, |y| ≤ a = 0.028 m, |z| ≤ h = 0.151 m and µ = 0.5. Coordinates refer to the plate centre of mass. These are nominal dimensions. The measured rows have tiny deviations from the ideal geometry.

For anchor i, vertical slip is sZi = Vz − xi ωy + yi ωx. Let g be its minimum over all anchors. Since g begins negative and finishes positive, there is a last zero followed by a positive interval. In that interval all anchors slide. Write q = (sY,sZ)/|s| at a loaded anchor j. Per unit normal force the applied force is (n,−µ qY,−µ qZ) with n = ±1. The contribution to the derivative of sZi is

−µ qZ/m − xi (zj n + xj µ qZ)/Iy + yi (−yj µ qZ + zj µ qY)/Ix
    ≤ B + C |qY| − A qZ
    A = µ(1/m − b²/Iy − a²/Ix) = 0.3741242
    B = bh/Iy = 0.0800234
    C = µah/Ix = 0.1497959

This holds for every i, hence also for the minimum almost everywhere. Summing over j and integrating from the last zero bounds the final g. The upper bound can be positive only where qZ < 0.548645, or equivalently |sY|/sZ above approximately 1.524. Even there, it is at most B+C. Therefore a positive final minimum requires **at least g(end)/(B+C) of normal impulse delivered during sufficiently sideways slip after the last zero**.

The four initial and final rows give g = −6.657 then +8.414 µm/s. Under the nominal reference this needs at least **36.61 µN·s** of such loading. All four final qZ values lie between 0.885 and 0.999. They exclude the required direction at that instant only. Passing the bound would still leave the full force history unresolved. A trace must distinguish physical force history from revisions to a solver's trial impulse. Multiplying an accumulated impulse by endpoint slip does not give physical work.

## Explicit counterexample with both pads loaded

The following is a different trajectory in the same reference class. It tests the logic of the endpoint criterion, without purporting to replay call 308. Use four points at x = ±b, y = ±a, z = −h. Distribute 30 µN·s of normal impulse uniformly over 4 ms, 90% on the right (−X) and 10% on the left (+X), splitting each equally between ±a. Both pads have positive load. Let J = 30 in µN·s. Use µm/s and µrad/s throughout.

Vy = 1000, Vz = 1, ωz = 0
    ωx = h µ J / Ix = 160.496
    ωy = −0.8 h J / Iy = −384.112

The left centre slip starts at −0.921 and the minimum at −5.414. Apply full sliding Coulomb friction opposing the instantaneous two-dimensional slip throughout. If the direction were exactly +Y, the normal torque would cancel the initial pitch and the Y friction torque would cancel the roll. The following bounds control the actual deviations without numerical integration.

Using |qY|, |qZ| ≤ 1, the changes of |Vy| and |Vz| are bounded by µJ/m. The changes in angular velocity are bounded componentwise by µJ(a+h)/Ix, J(h+bµ)/Iy and µbJ/Iz. The symmetric normals cancel about Z. Thus at every point sY ≥ 934.85 and |sZ| ≤ 27.28 throughout. The ODE remains smooth, |qZ| ≤ r = 0.02918 and 1−qY ≤ r². The final bounds follow directly from the torque integrals.

Vz ≥ 1 − µJr/m
    |ωx| ≤ µJ(ar + hr²)/Ix
    |ωy| ≤ µJbr/Iy

Consequently the final minimum is above **+0.617 µm/s**. Every friction force dissipates energy at its own contact. This counterexample allows prescribed normal loads as in the proposed bound. A jaw drive model and rigid gap compatibility are outside this force-only bound.

## Included tables

[anchor308.csv](anchor308.csv)

Assisted by Codex
