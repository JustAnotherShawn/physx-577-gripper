# LASTVISIT577 · velocity after the final friction correction

[Experiment index](../README.md) · Historical simulation notes · Last-Visit

**The final friction correction caused almost all of the outgoing downward speed in the +0.30° wake example. Its effect on the next call was much smaller.** Removing it also increased some angular rates. This diagnostic is insufficient as a fix.

## Native intervention

Starting from GAINPATH, a diagnostic CPU switch suppressed only the tangential displacement term during velocity visit 64 of one chosen 4 ms call. Velocity matching, inherited friction impulses, the friction disk, normal rows, drives, 64 position visits, sleep and stored pose updates were retained. A single scene was run serially. Off and preclose reproduce both earlier control families. The latter changes normal gain while closing through 249. Each intervention has three tilts, each compared only with its own family. The central load is +0.9 N on 250–299. Call 300 is unloaded with both jaws still closed. The jaws open at 310.

All 18 interventions matched their controls through the first velocity PRE. The plate's integrated and stored translation on that call was unchanged. The frozen forecast predicted both jaw outputs for all 18 interventions, including 12 velocity words, four normal impulses, four tangent impulses and the break flag per jaw. All 36 packets matched exactly. All 36 unchanged controls failed those predictions as expected.

| Intervention | Lower absolute exit Z speed | Lower plate kinetic energy | Positive combined kinetic energy change during final solve, before → after |
|---|---:|---:|---:|
| First load, 250 | 4/6 | 6/6 | 4 → 0 |
| Last load, 299 | 6/6 | 6/6 | 6 → 0 |
| First unloaded, 300 | 6/6 | 5/6 | 5 → 0 |

The last column sums the kinetic energy changes of both sides over the observed contact updates. It excludes work elsewhere in the call. Positive work in an iteration can undo previous work. This does not establish energy creation over a complete physical event. The magnitudes here are in picojoules, far below the original launch.

For the ordinary +0.30° start at 250, the final solve changed from adding 482.713 pJ to removing 5.574 pJ. The plate exited at −0.169 instead of −28.977 µm/s. The magnitude of the pitch rate increased from 262.69 to 274.73 µrad/s. At 251, after restoring the original rule, vertical speeds were −10.854 and −10.879 µm/s respectively. By 299 they were −23.233 and −15.890 µm/s. A small next-call difference does not bound later divergence.

Both larger exit speed magnitudes occurred in the preclose family on 250, where the velocity flipped upward. Across all 18 interventions, absolute pitch rate increased in six on the changed call and in eight at 309. A sign change is not by itself evidence of a regression or of physical improvement.

The eight native invocations used a single checked host and an unchanged ROT V5 GPU. All 24 GPU histories matched. Both controls reproduced the previous stdout and three traces. The independent replay agreed on all 93,600 normal calculations, 46,800 tangent pairs and 23,400 jaw visits, including velocity and break state. World-position arithmetic matched the next preparation on 288 axis measurements. The independent endpoint energy comparison was within 0.039 nJ and reported Z impulse within 0.000079 µN·s. The largest impulse-work residual was below 0.00676 nJ per subupdate across all observed calls.

All 18 histories passed their paired impact, endpoint overlap, support, load, travel, release and free-pulse checks. The interventions all occur after initial capture. Initial impacts were unchanged by design, so these tests cannot establish safety during a moving collision. Earlier inherited peak overlap reached 2.1344 µm. The actor-pose estimate of centre motion can be misleading at nanometre scales. Use world.csv for the true stored coordinate from the next preparation, and visits.csv for the motion used by the solver. The separate ONEADD test changes only position writeback.

## Included tables

[energy-calls.csv](energy-calls.csv) · [events.csv](events.csv) · [friction-sites.csv](friction-sites.csv) · [handback-totals.csv](handback-totals.csv) · [lastvisit_cases.csv](lastvisit_cases.csv) · [lastvisit_rows.csv](lastvisit_rows.csv) · [post-predictions.csv](post-predictions.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv) · [world.csv](world.csv)

Assisted by Codex
