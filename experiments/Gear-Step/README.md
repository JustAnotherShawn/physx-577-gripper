# The jaws can lose alignment without a collision

[Experiment index](../README.md) · Historical simulation notes · Gear-Step

In this one-position-pass experiment the motor acts **after** the mimic joint corrects 90% of the old error and **before** the new pose is recorded. A motor on one side therefore adds a displacement to the remaining 10%. Later velocity passes can match the speeds while leaving that offset in place. This mechanism exists in free motion. Contact timing can change its size.

## Testing the prediction

In 384 free-motion steps, starting with the specified inputs and never feeding back a measured endpoint, the independently computed mismatch matched CPU and RTX exactly after rounding each coordinate to binary32. Before that rounding the largest difference was 0.422 nm. No contact points were reported. * Across all 576 single-drive steps the signed formula with drive impulse inferred from momentum missed by at most 0.456 nm. The tests moved the motor to the opposite side, halved stiffness, removed damping and varied the step from 31.25 to 125 µs. The shared and unpowered cases had zero gear error across all 192 steps. * Given only the CPU position-pass contact impulses and the state entering each call, the drive calculation predicted each new jaw coordinate within 0.233 nm across 384 steps. The CPU replay also reproduced all 3,456 local contact updates. CPU and GPU results are separate observations. GPU internal order comes from source inspection. * The original controls matched 36 endpoints and 576 CPU packets after relabelling. All 76 files in the return manifest were verified. The experiment used the existing checked engine and one host launch.

## Why sharing the drive is insufficient

First 62.5 µs near call with default total gains. Negative gap means overlap. Force is the impulse divided by call duration. The reference is a frictionless, exactly geared, plastic impact with continuous drive.

| Case | Gear error nm | Left gap nm | Right gap nm | Left N | Right N |
|---|---:|---:|---:|---:|---:|
| Reference | 0 | 48.40 | 0 | 7.196 | 4.060 |
| CPU left | −204.89 | −291.55 | 12.15 | 5.143 | 4.651 |
| CPU shared | 0 | −197.48 | −98.68 | 5.066 | 4.928 |
| RTX left | −206.29 | −298.17 | 38.33 | 5.234 | 4.384 |
| RTX shared | 0 | −205.03 | −74.36 | 5.002 | 4.999 |

Sharing changed **both** reported impulses in all 48 paired near calls. Peak overlap with shared motors was 845 nm CPU and 861 nm RTX. Even in free motion the first 62.5 µs drive impulse changed from −84.11 to −91.36 µN s. The continuous reference gives −95.42 µN s. Changing the implicit denominator changes the mechanics. The plate momentum balance can still close while the left jaw fails to release.

This isolates an alignment mechanism in a reduced model. The tilted gripper, multiple position passes, friction, impact timing and load accuracy remain open. No engine fix is proposed. Next, separate how a geared drive distributes impulse from how the contacts determine the duration of support.

## Included tables

[far.csv](far.csv) · [predict.csv](predict.csv) · [trace-first.csv](trace-first.csv)

Assisted by Codex
