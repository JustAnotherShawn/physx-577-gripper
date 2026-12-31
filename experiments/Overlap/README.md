# Where the launch gets its energy

[Experiment index](../README.md) · Historical simulation notes · Overlap

We isolated the part of the normal contact calculation that treats an existing overlap as a request for outward speed. Removing just that input took the resting plate’s first push from **1.854 J to 25 pJ**. It also left essentially all 500 µm of the original overlap. The experiment identifies a source of the launch and shows why deleting the correction fails.

## A controlled change

It retained positive gaps, movement during the step, joint limits, friction preparation and all drive settings. No T3 or T3R changes were present.

We checked the source and GPU library hashes, executable, scene, all 500 calls per run, initial body bits where available and identical time intervals. We independently decoded the three moving bodies’ poses, velocities and inertias. The signed gaps below come from the boxes’ separating axes. The first seven tests use 100 µs steps, no gravity and no motor force.

| Starting condition | V5 first plate energy | Diagnostic first plate energy | What changed |
|---|---:|---:|---|
| At rest, one jaw, 500 µm overlap | 1.85393 J | 24.6 pJ | 499.995 µm overlap remained at 10.1 ms |
| At rest, both jaws, 500 µm overlap | 1.25471 J | 0.38 pJ | Both jaws stayed embedded |
| Moving away at 0.5 m/s | 1.93574 J | 0.15500 J | Initial X speed remained 0.5 m/s |
| Moving inward at 0.5 m/s | 1.96416 J | 0.09805 J | First normal impulse 0.26652 N·s, overlap grew to 643 µm by 10.1 ms |
| Sliding sideways at 0.4 m/s | 1.87848 J | 0.09340 J | Sideways momentum still fell by 15.06 mN·s in one call |
| Clear, moving inward at 0.5 m/s | 0.15500 J | 0.15500 J | First impact at 200 µs matched V5 |
| Clear, moving inward and sideways | 0.25420 J | 0.25420 J | First oblique impact at 200 µs matched V5 |

Both clear approaches produced the same first nonzero normal impulse of 12.52157 mN·s on both builds. The first three calls matched bit for bit. Later motion diverged on the fourth call. Preserving the initial impact does not establish that the rest of either trajectory is correct.

## What happened to the actual gripper?

In the driven 10 mm case the plate and reported contacts matched through frame 144. The first change occurred on frame 145, when the first negative gap was reported. Maximum reported depth grew from 0.63 to 28.56 µm. The final span inferred from the joints fell from 9.999008 to 9.942432 mm. Both runs stopped reporting contacts after frame 201. The joint span is a separate observation at frame 499.

## A second route through friction

The sideways run began with no motion toward either jaw. In the diagnostic the first reported normal impulse was just 0.02119 mN·s. The plate lost 15.06067 mN·s of Y momentum, inferred directly from its 1.24 kg mass and change in speed from 0.400000 to 0.387854 m/s.

In GPU TGS, `artiConstraintPrep2.cu` lines 775, 816 and 846–856 include the existing overlap divided by the call duration in an estimate of the minimum normal impulse used for friction. Here 500 µm over 100 µs contributes 5 m/s to that estimate. In `solver.cuh` lines 520–531 the solver takes the larger of this minimum and the accumulated normal impulse. This can let a tangential force survive when the measured normal push is tiny. A separate free-sphere test will isolate that prediction.

An articulation may need friction even when another link has resolved the normal motion. Any change must preserve that case and grip under load. A geometry correction also has to clear the overlap without converting it to launch speed or crossing the wrong side of a jaw.

[Baseline summary](v5-summary.csv) · [Diagnostic summary](unbias-summary.csv) · [Baseline gripper](v5-jaw.csv) · [Diagnostic gripper](unbias-jaw.csv)

The SLOW hosts recorded exact body poses through 10.1 ms and rounded state data through 50 ms. EXTRA recorded exact poses through 50 ms. In the summary CSV, `last_gap_um` is the last exact pose measurement. The peak and terminal upper bounds allow for rounded velocity data. The off-report column measures the magnitude of the plate momentum change left after subtracting reported normal impulses. It is an indirect measurement. This is a diagnostic.

## Included tables

[unbias-jaw.csv](unbias-jaw.csv) · [unbias-summary.csv](unbias-summary.csv) · [v5-jaw.csv](v5-jaw.csv) · [v5-summary.csv](v5-summary.csv)

Assisted by Codex
