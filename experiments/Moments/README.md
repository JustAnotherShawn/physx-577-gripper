# Can the reported contacts explain the motion?

[Experiment index](../README.md) · Historical simulation notes · Moments

**For the single 4 ms crossing with 64 position passes, the reported pushes alone cannot explain the recorded travel and rotation in the planar rigid model.** This holds for both starting tilts. On the +0.25° run we can also see two effects partly cancelling. The original edges moved the plate even though their final normal impulse was zero. The recorded plate turned less than its measured angular velocities predict.

## A check that allows contact at any time

Let T be the duration of a call. Subtract the motion the plate would have had at constant entry velocity. Multiply the remaining rotation in radians by the plate inertia. Add the remaining horizontal travel times the plate mass and a distance c below the centre. For a negative starting tilt reverse the overall sign. In equations for positive tilt,

S = I (Δθ − ω₀ T) + c m (ΔX − v₀ T)
      = ∫ (T − t) [(z + c) dJx − x dJz]

Here x and z are contact offsets from the mass centre. The upward load through the centre has zero contribution. The second line follows by integrating the linear and angular equations of motion twice. A push early in the interval has more time to move the plate. An impulse exactly at the end changes velocity without adding travel.

For c = 130.5 mm the upper left point is 20.5 mm above the reference height and pushes right. The lower right is 20.5 mm below it and pushes left. Both make S positive or zero. Even at friction coefficient 0.5, a normal tilted by up to 0.3° and offsets varied by 0.2 mm leave a minimum positive lever of 17.619 mm per unit normal impulse. Neither point can make S negative at any time. The two original edges have the opposite sign.

| 84–88 ms · 1 × 64 | +0.25° start | −0.25° start |
|---|---:|---:|
| Measured S at 130.5 mm | −3.259 | −16.582 |
| Measured S at 113 mm | −7.743 | −16.915 |
| Allowed minimum for the reported pair | 0 | 0 |
| Shortfall at 113 mm after the sensitivity test | 1.193 | 10.365 |

All entries are in nN·m·s². At 113 mm the positive lever still exceeds 0.165 mm. The sensitivity test allows 0.5 µrad in the angle difference, 5 nm in travel and a full interval of angular drag at 0.05/s and 0.15 rad/s, all in the most favourable direction. These are chosen perturbations, not certified error bounds. The smaller discrepancy at the midpoint for the positive tilt alone would be inconclusive under this test.

## Two effects that partly cancel

For the positive 4 ms case we reconstructed motion from both jaw contacts after every position pass. The direct contributions to S at 130.5 mm were −238.70 from the original normals, +74.88 from the opposite normals, +31.20 from the remaining velocity changes including damping and friction, and −0.12 from the small horizontal travel residual. This gives **−132.74** with smooth rotation at the recorded velocities.

The recorded orientation turned 387.835 µrad. Composing rotations from the 64 measured angular velocities predicts 401.559 µrad. The difference of 13.724 µrad adds **+129.48** to S, leaving only **−3.26**. A previous RTX 3090 probe of the GPU sine and cosine function predicts 387.847 to 388.221 µrad of turn using neighbouring samples. The nearest prediction differs by 0.011 µrad, below the 0.084 µrad sensitivity of the final quaternion to a half-unit change in its last stored bits. The probe comparison assumes the effective angle stays between neighbouring measured values.

With four 1 ms calls at 16 passes each, the measured and smooth turns differ by 10.408 µrad in total. The four individual smooth replays all meet the midpoint timing bounds. Replaying recorded velocities holds all later contact decisions fixed. A changed engine would recompute those contacts.

## What changed at 1 ms with 64 passes

The three follow-up traces matched all 1,368 host records in their controls. In the mirrored 4 ms case the original edges reached 5.917 mN·s and returned to zero. Replaying its angular velocities with smooth rotation moved S from −16.58 to −150.86.

In both 1 ms runs with 64 passes, the opposite edges carried zero impulse throughout the first three calls, including inside each call. The recorded turns over four calls fell short of the smooth replay by 55.88 and 62.70 µrad. All eight individual calls failed the midpoint travel check using recorded poses. **All eight met that same necessary condition using smooth rotation at the recorded velocities.** This isolates an integration effect on fixed traces. The two 4 ms runs still failed under the same substitution.

## Limits and methods

This is a necessary check on the idealised pressure history. It assumes compressive contact with local Coulomb friction and no independent contact couples. A three-dimensional solver can place friction anchors separately and revise impulses during an iteration. The check distinguishes the callback totals from a physical force history. It cannot by itself show which engine change would preserve correct impacts, energy and overlap.

No repair has been verified.

## Included tables

[balance.csv](balance.csv) · [spincheck.csv](spincheck.csv) · [timemoment.csv](timemoment.csv)

Assisted by Codex
