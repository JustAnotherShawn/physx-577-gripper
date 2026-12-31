# 021 | Can the right pad deliver this impulse and twist?

[Experiment index](../README.md) · Historical simulation notes · Pad-Certificate

For the MEMSWAP preclose CPU case starting at −0.25°, right jaw, call 184, **the measured impulse and twist require a friction coefficient above 0.5** even with pressure free to move anywhere inside the projected quadrilateral. Both tests preserve total normal impulse and centre of pressure. Both permit any tangential direction consistent with each local friction limit.

| Pressure model | Certified lower bound | Feasible upper bound | Rounded minimum |
|---|---:|---:|---:|
| Four measured normal impulses | 0.534662250718 | 0.534662250719 | 0.5347 |
| Any pressure on the four sites or their hull | 0.526391600487 | 0.526391600488 | 0.5264 |

These intervals apply to the recorded numbers and the specified planar model. Their width reflects arithmetic precision. Measurement and model uncertainty could be much larger. The benchmark does not justify increasing a physical friction coefficient or identifying an engine fix.

## Independent checks

- The friction-to-normal ratio is approximately 0.4999984054, slightly below 0.5. Perfect alignment at equality alone cannot decide this case.
- The six-decimal figure 0.526392 rounds upward. It exceeds an explicitly feasible coefficient, so it cannot serve as a strict lower bound.
- The projected corners miss the parallelogram identity by about 3.725 nm in Y and 14.901 nm in Z. Equal alternating pressure changes would shift the centre. Exact signed triangle areas give the admissible changes. The hull witness has normal impulses of approximately 0, 0.61667353, 1.37939334 and 1.53086537 mN·s in capture order.
- A couple of 10.49053 µN·m·s would supply the entire twist about the pressure centre. This is sufficient. The exact minimum extra couple was not calculated. At μ = 0.5 a small amount of twist can still come from traction. A weighted Cauchy–Schwarz check limits it to 0.14012 µN·m·s, so the extra couple would need to supply at least 10.3504 µN·m·s. This does not establish that an independent couple exists.

## How to verify the bounds

The calculation projects positions and friction vectors orthogonally using the same recorded normal n. Positions use the unweighted centre as origin. To keep the entire certificate rational, the in-plane coordinates are projected world Y and Z in mm and mN·s. With r = (nᵧ,n_z)/nₓ, the missing X component of a vector f is −r·f. Hence its squared length is fᵀGf with G = I + rrᵀ. The torsion constraint uses the X component of the cross product, proportional to normal-axis torsion by a fixed factor. Table coordinates therefore differ slightly from the independent orthonormal basis.

For each point q = (Y,Z), write k = (−Z,Y). Let F and T be the projected total friction and X torsion. A dual pair (a,b) in bounds.csv satisfies a·F + bT = 1. Each unit of pressure at q contributes at most μ times the dual norm of a + bk, computed with G inverse. The weighted sum of these norms gives a denominator whose reciprocal bounds μ from below. Upper square-root enclosures use exact integer square roots. The pressure constraints leave one free direction, the signed triangle-area cofactors. Testing both nonnegative endpoints bounds the denominator everywhere on that segment. Any hull pressure can be split among corners at identical first moment. Convexity of the norm ensures its denominator cannot exceed the corner maximum.

The primal search starts from the dual maximizing traction directions. It corrects the force residual at one loaded corner, then corrects torque with an equal and opposite pair on two loaded corners. The exact columns in tractions.csv reproduce the required force, twist, normal total and normal first moments. At every site the squared traction norm is at most the squared upper coefficient times squared local pressure, including zero-pressure corners. All these checks use rational arithmetic. The damped Newton search only locates witnesses. Their validity is independent of convergence claims.

For the extra-couple check let c be the pressure centre and A half the total pressure impulse. The pressure-weighted squared radius is at most max |q|² − |c|². Subtracting the mean traction per unit pressure leaves the centred moment unchanged. Cauchy–Schwarz then bounds absolute normal-axis twist by that radius times √(A² − |F|²).

The model fixes the plane, normal, support region and integrated normal moments over the call. Pressure and traction may vary within those constraints because their integrated contributions obey the same cone inequalities. Changing geometry, extra contact couples, actual slip directions or three-dimensional shifts of the normal wrench require separate tests. This test concerns the projected contact wrench. Whole-body dynamics require separate evidence.

## Included tables

[bounds.csv](bounds.csv) · [tractions.csv](tractions.csv)

Assisted by Codex
