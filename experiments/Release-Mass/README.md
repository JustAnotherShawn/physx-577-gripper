# When the impact is already happening

[Experiment index](../README.md) · Historical simulation notes · Release-Mass

**Even with both surfaces initially touching, zero friction, zero restitution and the motor disabled, CPU and RTX give different answers.** With a 26.5 g plate the geared jaws and plate should stop. After one position pass and 64 velocity passes, the CPU instead leaves the plate travelling backward at 0.999 mm/s. RTX stops it. Both leave the right jaw inside the plate. No lookahead across an initial gap is required for this error.

## The mass boundary

The two 26.5 g jaws are geared so they must open or close together. They approach at 10 mm/s. The plate initially travels with the left jaw toward the right. Without a drive the plastic impact is the whole problem. At or below 53 g the plate and both jaws stop. Above 53 g the plate carries the right jaw outward and the left jaw releases.

All results below are from independent, undriven 62.5 µs calls with 64 velocity passes. Plate speed is signed in mm/s. Positive gaps are clearances, negative ones overlap. The exact right gap is zero in every case.

| Plate, g | Ideal speed | CPU speed | RTX speed | Ideal left, nm | CPU left / right, nm | RTX left / right, nm |
|---:|---:|---:|---:|---:|---:|---:|
| 26.5 | 0 | −0.99864 | 0 | 0 | 156 / −469 | −313 / −313 |
| 52 | 0 | −0.09524 | 0 | 0 | 275 / −416 | −7 / −414 |
| 53 | 0 | 0 | 0 | 0 | 278 / −416 | 0 / −417 |
| 54 | 0.09346 | 0.09346 | 0.09346 | 11.7 | 282 / −416 | 8 / −419 |
| 106 | 3.33333 | 3.33333 | 3.33333 | 416.7 | 400 / −450 | 250 / −500 |
| 1240 | 9.18020 | 9.18020 | 9.18020 | 1147.5 | 599 / −599 | 586 / −612 |

For all 24 combinations of device, drive state and mass, the measured jaw coordinates, jaw positions and plate position are identical across one, eight and 64 velocity passes. The plate momentum residual stays below 0.0021 µN·s. Without the motor the two slider impulses balance their generalized change in momentum to within 0.00018 µN·s. Every history loses energy, even allowing the minimum damping loss for its travel. Passing those checks still permits an incorrect direction or penetration.

## How a small opening lets the plate reverse

The CPU trace shows the right row solved first, then the left, in all 912 paired visits. The first row slows the plate before the left row sees it. The fingers still respond individually during these updates. Their velocities are reconciled afterward. At 26.5 g that first pass leaves the plate moving at +5 mm/s and the jaws closing at 2.5 mm/s. It writes a left gap of 156.038 nm. At the next visit the left row permits closing at 0.8 times that gap divided by 62.5 µs, or 1.99728 mm/s. The right row sees overlap, so the velocity pass clips its gap term to zero. Matching the right jaw speed and using the entire left allowance gives −0.99864 mm/s on the plate. This explains why iterating longer converges to the wrong speed.

It predicts all 18 undriven RTX plate displacements within 0.00006 nm and speeds within 0.000002 mm/s. The opposite order misses displacement by up to 312.5 nm. For the CPU, right first predicts the displacement within 0.00002 nm, both gaps within 0.675 nm and speeds within 0.00290 mm/s. The small speed differences include rounding when jaw travel is represented by a difference of positions. RTX order is an inference from endpoint data. The separate SIBLING577 control reverses only the creation of the two sibling links to challenge that inference.

## Drive, load and time resolution

The motor creates a second discrepancy. With the drive disabled, the two signed joint coordinates sum to zero. With the drive on their sum misses zero by 198–248 nm. At 54 g the exact opening lasts about 10 µs with a peak below 0.47 nm. At 62.5 µs both jaws should be shut and motionless. CPU leaves 43.5 nm of left clearance and a plate speed of −0.27837 mm/s. RTX leaves 207.4 nm of left overlap and the plate nearly stationary. Both are far from the true peak scale.

It recovers every undriven case exactly. With the drive enabled a single implicit step shifts the inferred release threshold to 65.5 g. The 54 g plate appears to stick throughout. A finite motor force cannot supply an instantaneous impact impulse. The difference matters for candidate design even when the final state looks right. This reference has no native solver changes and requires separate tests for tilted contacts, sustained loads and release.

In compare.csv H is the inferred drive impulse. Errors subtract the named reference. L and R denote impulses or gaps as indicated by units. Speeds u and v are the plate velocity and the projected jaw opening rate. The RL and LR columns apply to undriven cases only. In passes.csv visit zero integrates position and later visits revise velocities. Target denotes the row bias velocity. The observer obtains physical side from normal X. The native endpoints do not include GPU contact visits.

## Included tables

The original analysis also used `passes.csv`. That table is omitted from this selection.

[block.csv](block.csv) · [compare.csv](compare.csv) · [massref.csv](massref.csv) · [order.csv](order.csv) · [undriven.csv](undriven.csv)

Assisted by Codex
