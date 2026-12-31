# Assigning the impact to the right call

[Experiment index](../README.md) · Historical simulation notes · Resolve034

**The reduced solver now puts the strike in the correct call in all 1,440 test trajectories.** This includes all 38 misses found in the previous model. The result holds in the local contact coordinate. Rounding positions for ordinary world-space consumers can still indicate penetration.

## What changed

The model tracks the geared jaw displacement relative to closure, the corresponding velocity, and which jaw supports the plate. During continuous one-sided contact the common mass is both jaws plus the plate. The spring and damper act on that mass. Each of the 64 time intervals now uses the two-stage Gauss–Legendre method. The same stage forces determine velocity, distance, support impulse, its first moment and damper loss. At a crossing the solver bisects the discrete displacement, applies the plastic momentum projection and completes the remainder of the interval on the opposite support.

An independent rational Taylor bound checks whether the strike has occurred by each deadline, using the initial binary32 values. An inconclusive sign or disagreement refuses the case. Disabling that check left the same 1,440 decisions. A separate conservative displacement bound rules out a second strike within the interval under test, even if the opening velocity reverses. This admits all 273 cases that the previous positive-speed test declined. Neither the displacement bound nor the event locator handles repeated strikes yet.

## Isolating the effects

All rows below use the same eligibility conditions. The 780 deliberately targeted inputs straddle the first call boundary. The 630 additional inputs straddle the second or third. Thirty original driven trajectories pass every row.

| Integrator and state between calls | Wrong first deadlines | Wrong later deadlines |
|---|---:|---:|
| Midpoint with binary64 state | 111 | 63 |
| Two-stage Gauss with binary64 state | 0 | 0 |
| Gauss with only displacement rounded to binary32 | 0 | 16 |
| Gauss with only velocity rounded to binary32 | 0 | 17 |
| Gauss with both rounded to binary32 | 0 | 21 |

The earlier total of 38 came from only 507 accepted cases. The broader midpoint comparison above admits all 780. The cases are concentrated near a rigid impact deadline, so these counts do not estimate real-world failure rates.

## Evidence and remaining problems

An independent continuous propagator checked all 3,825 calls, including the step after each targeted boundary. It found no mismatch in impact count or supporting face. Maximum per-face impulse error was below 10⁻¹² µN·s. The first moment, momentum, motor work and damping checks also passed. These are numerical comparisons under idealized equations. They do not imply corresponding physical accuracy.

The active surface still appears overlapped on 2,605 of 3,825 outputs when the joint and plate positions are rounded independently and the surface centre is reconstructed in binary32. The largest absolute active-gap discrepancy is about 0.70 nm. Rounding both bodies to a shared grid removes that apparent overlap but can shift the other gap by 1.86 nm. Consumers using the shifted poses alone can infer the wrong impulse history. The local solver still needs a consistent way to pass poses to other constraints.

Only the isolated axial, frictionless, geared driven model was tested. The full plate, rotation, friction, drive saturation, repeated impacts and GPU implementation remain outside this result. No live PhysX patch was applied.

## Included tables

[certificates.csv](certificates.csv) · [decisions.csv](decisions.csv) · [encoding.csv](encoding.csv) · [guards.csv](guards.csv) · [summary.csv](summary.csv)

Assisted by Codex
