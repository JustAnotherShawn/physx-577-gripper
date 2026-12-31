# One loaded corner and two friction anchors

[Experiment index](../README.md) · Historical simulation notes · Local-Pad

**The pressure mismatch is present in an earlier run with the stock CPU solver.** The case is particularly clear three calls after the first positive contact. At call 140 in the +0.25° history, only one of the eight reported normal points bears load. Both friction anchors on that jaw are at other corners. The plate receives a measurable twist about the loaded point.

The later instrumented CPU solver has a distinct example at call 146. There the combined friction demand exceeds the local limit well before the final velocity update. Moving shear to the loaded points after the solve would change the spin substantially. It would leave the normal solve inconsistent with the new velocities.

## The earlier contact

The native GRIPTANGENT host used the original static core. Its GPU module already contained V5 and ROT. Both backends had exactly one positive normal impulse on the left jaw at call 140, with a different loaded corner on each. The opposite jaw reported zero normal and friction impulses. The measured change in plate angular momentum, corrected for damping and the lever arm of the measured linear impulse, gives the following result along the plate-side contact normal.

| Quantity | Stock CPU | ROT V5 GPU |
|---|---:|---:|
| Y location of the loaded corner, mm | −28.000 | +28.000 |
| Normal impulse, µN·s | 546.324 | 546.185 |
| Net friction magnitude, µN·s | 55.227 | 56.540 |
| Twist from plate motion, µN·m·s | −3.390 | +1.397 |
| Twist from reported anchors, µN·m·s | −3.386 | +1.393 |
| Minimum radial reach at μ = 0.5, mm | 12.394 | 5.102 |

An impulse acting at one point cannot cause twist about that point. In the CPU case the two friction anchors are about 56 and 41 mm from the loaded corner. Their moments partly oppose each other. Their total shear is well below the friction limit for the entire jaw. That total alone misses the problem.

Could the surface actually be loaded somewhere else? We allowed an arbitrary nonnegative pressure distribution across the reported region. We retained the common normal direction, allowed out-of-plane variation and raised the coefficient to 0.505. The CPU motion still exceeded the bound even after extending the region by 1 mm. GPU motion exceeded it with 0.1 mm of additional reach, but the test becomes inconclusive at 0.25 mm. A larger or moving support, varying normal, stored elasticity or an independent torsional couple would require separate analysis. The result concerns a specified dry contact model.

## When the combined response crosses the bound

This comparison uses the later MEMCURVE off CPU history at −0.30°, call 146, with both pads carrying load. The normal forces and shared-point friction preparation differ from the earlier fixture. At every solver visit we reconstructed the accumulated impulses and applied the same linear and angular test used in Pad Moment. We increased the coefficient to 0.505 and allowed a 0.25 mm application point change for each contact.

| Visit | Projected friction demand | Expanded limit | Excess |
|---|---:|---:|---:|
| 44 | 4.009 | 5.193 | −1.184 |
| 45 | 5.091 | 4.005 | +1.086 |
| 49 | 8.405 | 2.447 | +5.958 |
| 63 | 11.798 | 8.039 | +3.759 |
| 64 | 11.763 | 8.355 | +3.408 |

All entries are projections in µN·m·s. Visit 45 is the first positive excess in this combined test. The final velocity update reduces the excess. The right pad already exceeded its own directional allowance at 44, while the left still had enough unused capacity for the *combined* inequality to pass. The preparation floor is inactive on both pads at 44 and 45. Its role earlier in the call remains open. The visits are successive numerical estimates. The test does not identify the instant of a physical impact.

## Why changing the two limits alone is insufficient

The two friction anchors form a line. Even choosing the best possible nonnegative split between them left their capacity centre at least 8.96 mm from the measured pressure centre in all 12 tested pad cases at call 146. This matters most when shear is near saturation.

A separate calculation kept the measured normal loads and each pad's total shear, but applied that shear in proportion to the local load. All six tested pads then respected their local limits. In the CPU −0.30° case the outgoing X rate changed from −0.060 to +2.641 mrad/s. At the same loads and shear totals, even the lower bound for an arbitrary admissible split was +2.522 mrad/s. A physically plausible correction can produce **more** rotation. This calculation holds the rest of the solution fixed. It cannot tell us the motion when normals, friction and joint reactions are solved together.

## Included tables

[corner.csv](corner.csv) · [mapping.csv](mapping.csv) · [proportional.csv](proportional.csv) · [sites.csv](sites.csv) · [spread.csv](spread.csv) · [stock.csv](stock.csv)

Assisted by Codex
