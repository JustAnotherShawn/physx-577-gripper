# The tested CPU solver transferred load to the wrong pad after travel stopped

[Experiment index](../README.md) · Historical simulation notes · Pointtime

In a driven simulation with the left pad already seated, the position passes accumulated 100.321 µN·s on the left and zero on the right. This closely matches the continuous model for the full interval. Then the eight velocity passes withdrew the entire left estimate and left 202.974 µN·s on the right. Neither body travelled any farther.

## A trace without a near tie

In ID 188 the jaws have equal half drives. The initial right clearance was 199.303031 nm. The continuous reference places the right strike beyond 62.5 µs. Its left support impulse is 100.343826 µN·s. A gap error of ±0.5 nm would leave the prediction unchanged.

| CPU stage | Left impulse (µN·s) | Right impulse (µN·s) |
|---|---:|---:|
| Last position visit, 63 | 100.321289 | 0 |
| First velocity visit, 64 | 105.944484 | 73.118354 |
| Final visit, 71 | 0 | 202.974363 |

At visit 64 the solver still saw positive right clearance of 0.487233 nm. The left impulse weighted by time remaining was 50.868506 µN·s against a physical reference of 50.284785. An exit report of zero on that face cannot account for its earlier contribution to motion with a nonnegative contact force. This is a failure of the combined timing and load calculation even though the end energy and plate momentum checks pass.

With the same total drive on the left only, CPU ID 187 ended with 188.300313 µN·s on the right. The unchanged RTX control for that case kept 100.29979 µN·s on the left and zero on the right. Splitting the RTX motor produced 203.10622 µN·s on the right instead. The internal RTX sequence is unobserved.

There are also genuine driven strikes. At n = 97 the passive case remains separated at the sample. The motor brings the real impact forward to 57.39961 µs. Omitting all right impulses in the driven test would be wrong.

## Five inputs became one

Each of 30 groups contains five distinct initial plate positions. Two predict a strike just before the boundary, one exactly on it, and two just after. In every group all 288 first-call CPU records were byte-identical across those five inputs once the scene ID was removed. Both devices returned one closing impulse and plate speed per group. All 60 future hits received premature impulses on each backend.

The binary32 difference of centres rounds before subtracting the diameter. The five inputs become one prepared pair of gaps. Widening that subtraction and rounding only the resulting clearance would retain three distinct gap values here. A solver reading only the collapsed input cannot recover the original order. This test stresses a rigid impact deadline at picosecond offsets. It does not claim physical resolution at that scale.

In 20 groups the first positive CPU estimate occurred during position updates. In 10 it began in the velocity passes. Eliminating new impulses in velocity passes would lose some genuine hits at the endpoint. The first-call gap-rate screen failed for 108 of 150 on each backend. By call two all CPU rates passed, but 132 individual second-call loads still missed by more than 0.1 µN·s. Fifty initial CPU trajectories had stored overlap after call one and 90 after call two.

## Scope

All 80 original manifest entries checked. The host reused a modified checked LOCALSTEP CPU build with PROTECT disabled and unchanged ROT V5 GPU. No new solver patch was applied. All 1,170 endpoints were validated. Independent replay reproduced 56,160 CPU contact updates, including both drive placements. No group failed the coarse energy or plate momentum screens.

## Included tables

[point-pairs.csv](point-pairs.csv) · [point-summary.csv](point-summary.csv) · [reference.csv](reference.csv) · [witness-groups.csv](witness-groups.csv) · [witness.csv](witness.csv)

Assisted by Codex
