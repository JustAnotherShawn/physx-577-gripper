# A future strike can erase a load without changing the travel

[Experiment index](../README.md) · Historical simulation notes · Lastgap

In split-drive case 188 the right pad should touch during the second call. In the first call the control finished with **zero left impulse and 202.974 µN·s on the right**. With only the future right contact omitted for that call, the solver finished with **100.319 µN·s left and zero right**. The continuous solution gives 100.344 µN·s left. On restoration the right pad delivered 270.161 µN·s.

All 64 left position updates matched exactly. So did local travel, stored positions and the left impulse weighted by remaining travel time, 50.869 µN·s. The first difference appears at visit 64, the first velocity pass. This isolates a change in the exit momentum of this case even though the positions had finished moving. Other cases diverge earlier.

## The 80 strikes due in the second call

| CPU observation | Control | Omit future side once |
|---|---:|---:|
| Premature positive impulses | 66 | 0 |
| First-call speed misses | 66 | 0 |
| First-call impulse misses | 66 | 0 |
| Positive impulses on restored side | 80 | 80 |
| Second-call speed misses | 6 | 4 |
| Second-call impulse misses | 68 | 6 |
| Second-call net timing moment misses | 72 | 11 |
| Second-call overlaps | 42 | 42 |
| Deepest second-call overlap in nm | 0.594 | 0.654 |

The six remaining second-call impulse misses are all driven cases. Four of them also miss speed. Thirty second-call overlaps deepened and four improved. The maximum per-face impulse error on that call fell from 395.804 to 2.140 µN·s. No positive mechanical gain was observed in the 80 modified trajectories and the absolute plate momentum residual stayed below 0.00026 µN·s.

All 115 genuine first-call impacts remained loaded, including 30 exactly at the boundary. Their two-call CPU histories stayed unchanged, including the pre-existing loss of left support in 24 driven strikes. All GPU outputs stayed unchanged. The intervention is CPU only. These data support separating the timing of a future contact from the problem of retaining a real earlier impulse. This is a controlled experiment on a constrained model. It does not solve the gripper.

## Included tables

[last-changes.csv](last-changes.csv) · [last-pairs.csv](last-pairs.csv) · [last-summary.csv](last-summary.csv) · [packet-pairs.csv](packet-pairs.csv) · [reference.csv](reference.csv)

Assisted by Codex
