# Predicting when the plate reverses

[Experiment index](../README.md) · Historical simulation notes · Threshold

**The solver equations predicted all 116 new GPU outcomes.** The predictions were saved before the run. They got the direction, signed velocity and impulse at each jaw right in the first 4 ms. The same direction changes occurred on the CPU. That makes a wall-clock delay unnecessary to explain these reversals.

Here is the central example. A 1.24 kg sphere is touching two linked 26.5 g fingers. It moves to the right. Both fingers start at rest with a 0.1 m/s opening speed limit. Gravity, motor, friction and restitution are off. A negative number means the sphere went backwards.

| Incoming speed | 32 passes | 64 passes | 128 passes | Ideal coupled impact |
|---|---:|---:|---:|---:|
| +0.25 m/s | +0.001555 | +0.007639 | +0.014047 | +0.100000 |
| +0.26 m/s | **−0.005103** | **+0.001392** | +0.008234 | +0.100000 |
| +0.27 m/s | −0.011761 | −0.004854 | +0.002421 | +0.100000 |

These are measured end velocities in m/s using the default order. The ideal column assumes a perfectly inelastic impact with an independent hard speed stop. When the mirror and speed limit act together, the opening rate is the lesser of 0.1 m/s and incoming momentum divided by the combined moving mass. The support takes the brake reaction. Under those assumptions the object cannot reverse here.

The algorithm instead applies contact, linkage and speed bounds separately. During a call the object can move into a retreating jaw before the reaction builds up. The extra correction can then continue as the gap opens. Changing the number of passes changes this sequence even at the same physical timestep. This accounts for the first response in the reduced experiment. The full 10 mm gripper also has many contact points, rotation, drive and friction.

## The second push

At 2.48 kg and +0.50 m/s with 32 passes, the default order gave the following sequence. Positive gaps are clear. The energy column includes the two fingers and the moving object.

| End of call | Object speed (m/s) | Left gap (µm) | Right gap (µm) | Impulse this call | Kinetic energy (mJ) |
|---|---:|---:|---:|---|---:|
| Start | +0.50000 | 0 | 0 | None | 310.000 |
| 1 | −0.04205 | +1,436 | −636 | 1.34429 N·s from right | 2.215 |
| 2 | −0.16684 | +815 | +123 | 0.30948 N·s from right | 34.782 |
| 3 | −0.16684 | −253 | +391 | None | 34.782 |
| 4 | +0.01940 | −34 | +972 | 0.46188 N·s from left | 0.510 |

The right gap was already opening at 0.0710 m/s before call 2. The extra impulse increased kinetic energy by **32.57 mJ in that call**. Energy stayed below the initial 310 mJ. Call 3 began outside the combined 600 µm contact offset on the left, crossed into overlap and logged no left contact. The left reaction came on call 4. The forecast covered call 1 only.

## Checks and scope

The offline audit verified all 31 manifest entries, source and forecast hashes, the observed GPU library and host, initial states, 1,200 records and all 40 original control records at printed precision. All 348 new GPU scalar predictions passed the declared 0.00001 tolerances in m/s or N·s. Peak errors were 0.000000129 m/s and 0.000000403 N·s. Four pre-existing controls passed separately. Of 120 first calls, 36 reversed on each backend. All 480 recorded CPU and GPU directions agreed over the four calls. Their precise speeds differed by up to 0.000370 m/s. The largest GPU object momentum residual was 0.000000160 N·s or less.

An independent reduced mechanical model solves the contact, jaw coupling, implicit motor, travel and speed constraints simultaneously. Three formulations agreed on 1,136 cases, including all 120 ideal references in this experiment. Another 288 checks covered side loads, loss of grip and energy relative to external work. For a force-limited motor we cap force per interval and integrate the clipped restoring force for stored energy. This model assumes valid starting gaps and fixed geometry. It omits friction and any recovery of existing overlap. It provides a mechanical reference for future engine changes.

## Included tables

[comparison.csv](comparison.csv) · [later.csv](later.csv) · [threshold-forecast.csv](threshold-forecast.csv)

Assisted by Codex
