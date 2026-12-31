# Which corners carry the load when both pads are solved together?

[Experiment index](../README.md) · Historical simulation notes · Coupled-Pads

**The normal loads move between corners even with friction switched off in the calculation.** In a recorded CPU closing step, the solver left four positive normal impulses. Holding the drive contribution, geometry, history and requested normal velocities fixed and solving both pads together leaves just two. This matters because the right jaw transfers most of its impulse to the opposite corner while its total changes by less than 1%.

The example uses MEMCURVE off, −0.30°, call 146, final velocity visit 64. These are accumulated normal impulses in µN·s. Each omitted site has zero impulse.

| Calculation | Left 0 | Left 1 | Right 2 | Right 3 | Plate Z spin, mrad/s |
|---|---:|---:|---:|---:|---:|
| Native after both pads | 2457.9 | 42.0 | 2336.2 | 1567.6 | −3.894 |
| Simultaneous, frictionless | 2484.0 | 0 | 0 | 3895.1 | +23.701 |
| Simultaneous, original friction targets and anchors | 2489.5 | 0 | 0 | 3881.9 | +23.185 |
| Same anchors without friction displacement correction | 2482.1 | 0 | 0 | 3893.5 | +20.980 |
| Local friction at loaded points without that correction | 2481.6 | 0 | 0 | 3895.4 | +21.773 |

A separate exact active-set calculation reproduced the frictionless result. The two supporting sites were R2 and L1 at visit 45 and R3 and L0 at visits 63 and 64. Visits are numerical updates within the same simulation call. The results do not measure the physical time at which load would change hands.

## Why friction alone cannot reconcile the four targets

At the final visit, the left contact pair asks for a difference in normal speed of −0.916 mm/s. The right pair asks for −1.982 mm/s in almost the same direction of plate rotation. Subtraction cancels all slider speeds and plate translation. The tiny difference in the rotational lever arms would require at least 93.28 mJ of plate rotation energy to meet all four targets together. The measured rotational energy was 0.446 µJ. The 93.28 mJ is a lower bound for a hypothetical state, not energy injected by the engine.

The solver can satisfy these frozen conditions at low speed by releasing some rows. In the recorded sweep, right row 2 remains at 2336 µN·s even though its relative speed is already 2.322 mm/s past its target. The alternative calculations release it. On the separate −0.25° off case at visit 64 both differences are zero. The same bound then gives no obstruction.

## What this changes

Holding the original normal weights while finding the most dissipative local shear gives X spin of −0.011 mrad/s. Releasing those weights gives −2.449 mrad/s. The earlier proportional transplant gave +2.641 mrad/s because it also held the total shear of each pad fixed. These are three different experiments.

This is evidence of a finite-iteration mismatch under a specified contact model. Accumulated TGS impulses can include support from an earlier part of the call. An end-of-visit complementarity test alone cannot decide whether that earlier impulse was physical. Further native tests should change only the final velocity iteration count at call 146 and check whether the joint drives, pressure and spin follow the frozen prediction. Geometry, real impacts, load retention and release remain separate acceptance tests.

## Included tables

[compatibility.csv](compatibility.csv) · [dry.csv](dry.csv) · [orders.csv](orders.csv)

Assisted by Codex
