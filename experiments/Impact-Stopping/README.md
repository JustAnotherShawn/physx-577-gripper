# How many sweeps before advancing a closed pair?

[Experiment index](../README.md) · Historical simulation notes · Impact-Stopping

**Two independent stopping tests gave a checkable error bound before writing the position.** In 2,120 simulated impact solves, taking the first certificate available took 6–11 sweeps. The largest resulting gap error from free flight was 0.919 nm. This covers the three-row, exact-touch, undriven control at 62.5 µs. It does not impose a fixed iteration count on PhysX.

The calculation holds positions fixed during the instantaneous collision. Let y = (l,r,u) denote the two outward jaw speeds and the plate speed along +X. The mass matrix H is diagonal with entries b,b,M. Each jaw has mass b = 0.0265 kg. Initially y₀ = (−0.010,−0.010,+0.010) m/s. The row map is

J y = (l+u, r−u, l−r).

The first two rows are gap speeds constrained to be nonnegative. The third enforces exact gearing. The plastic solution y* is the nearest feasible point to y₀ in the mass metric. The free-flight tolerance translates to a strict gap-speed error below 16 µm/s. The stopping tests use the current velocities and impulse estimates. Neither requires the exact answer.

## A direct test from the momentum and row errors

Write j = (L,R,G) for accumulated impulses with L,R nonnegative. Include a momentum discrepancy e = y − y₀ − H⁻¹ Jᵀ j. It accounts for rounded updates even when the stored impulse sum differs from the velocity actually applied. Form three residuals a,z,g. For each contact take its row speed if its impulse is positive, otherwise take the smaller of its speed and zero. For the gear take g = l−r. The vector

d = ((a+z+g)/2, (a+z−g)/2, (a−z−g)/2)

satisfies Jd = (a,z,g). Then y−d is feasible and its gap speeds are complementary to j. This construction does not enumerate contact sets.

For exact impulses j*, the two complementarity relations imply (j−j*)ᵀJ(y−d−y*) ≤ 0. Each cross term has the favorable sign and both gear speeds vanish. With q = y−y*, momentum gives

(q−e)ᵀ H (q−d) ≤ 0.

Completing the square confines q to a mass-metric ball centered at (e+d)/2 with radius ‖e−d‖H/2. Each of the first two row functionals has dual norm sqrt(1/b + 1/M). Thus an upper bound on either gap-speed error is

[max(|a+e₁+e₃|, |z+e₂−e₃|) + sqrt((1/b + 1/M) (e−d)ᵀ H (e−d))] / 2.

The binary64 shortcut is checked at every tested iterate by repeating the inequality exactly with rational representations of the measured velocities and impulses, and nominal decimal masses and starting speeds. Use an outward error allowance or exact verification at the decision boundary. The raw shortcut alone is not an outward-rounded implementation.

## Comparison with an independent feasible-state test

| Plate, g | Direct LR | Direct RL | Feasible LR | Feasible RL |
|---|---:|---:|---:|---:|
| 26.5 | 7 | 7 | 7 | 7 |
| 52 | 7 | 9 | 7 | 9 |
| 53 | 7 | 9 | 7 | 9 |
| 54 | 7 | 7 | 7 | 7 |
| 106 | 8 | 9 | 9 | 9 |
| 1240 | 12 | 12 | 11 | 11 |

The grid includes 530 masses spanning 26.5–1240 g with extra samples near 53 g, both orders and binary32 or binary64 updates. The direct bound required 6–12 sweeps. The feasible-state bound required 6–11. The change between consecutive row speeds also stayed within the requested error when it first dropped below the threshold in this sample. That observation supplies no independent guarantee. Neither a fixed sweep count nor a small rate change can independently detect a discrepancy in the accumulated momentum.

## Included tables

[details.csv](details.csv)

Assisted by Codex
