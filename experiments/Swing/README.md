# What happens as the plate passes through vertical?

[Experiment index](../README.md) · Historical simulation notes · Swing

**Splitting just the 4 ms crossing reduced the measured energy loss by 80.3% and 79.4% for the two starting tilts.** Both schedules used 64 position passes of 62.5 µs each. The total normal impulse changed by less than 2%. Where it acted changed substantially.

## RTX 3090 measurements

The 10 mm plate started seated in the gripper. All runs for a given tilt shared the exact same recorded history through 84 ms. Only the schedule over 84–88 ms varied. Every run ended with the same ordinary 4 ms schedule to 92 ms. Each cell gives the +0.25° result followed by the −0.25° result.

| Calls × position passes per call | Loss over 84–88 ms, µJ | Original edges, mN·s | Opposite edges, mN·s | Loss over 84–92 ms, µJ |
|---|---:|---:|---:|---:|
| 1 × 64 | 22.57 / 23.63 | 0 / 0 | 7.86 / 7.71 | 29.87 / 30.38 |
| 1 × 16 | 21.65 / 26.59 | 4.18 / 3.86 | 2.88 / 3.19 | 14.51 / 16.09 |
| 4 × 64 | 4.13 / 2.94 | 5.58 / 5.60 | 2.27 / 2.24 | 9.32 / 9.86 |
| 4 × 16 | 4.45 / 4.87 | 5.57 / 5.56 | 2.28 / 2.28 | 8.85 / 9.20 |

In every split run the original edges carried all reported normal impulse for the first three 1 ms calls. The opposite pair carried it in the fourth. In the single 64-pass call the old edges ended with zero net impulse. Only a trace inside that call can tell us whether the solver applied a push and took it back.

The independent planar rigid model predicts a transition at 86.634 ms, 4.85 mN·s on the old edges, 3.16 mN·s on the new edges and a 3.72 µJ loss. It begins the crossing with a slightly different state. It gives us a comparison under explicit assumptions.

## What remains open

- Four calls also commit intermediate states, refresh contacts, apply the load four times over shorter intervals, run four velocity passes and change the bias factor. One normal kept its initial angular offset across the shorter calls. The test does not isolate a single cause.
- Each split run gained some energy in the first millisecond. All four met the predeclared 0–12 µJ loss range over 4 ms. Three met the angular speed range of 0.090–0.105 rad/s. The negative tilt at 4 × 64 reached 0.11052 rad/s.
- Both 1 × 16 runs gained energy during the following 4 ms as the spring stored more energy than the moving parts lost. All eight lost energy over the full 8 ms. The balance includes the plate, fingers, drive spring and external load work. It excludes any energy stored in implicit contact compliance.

This experiment identifies a sensitivity to the schedule. No patch has been verified.

## Included tables

[calls.csv](calls.csv) · [directions.csv](directions.csv) · [expected.csv](expected.csv) · [moment.csv](moment.csv) · [scores.csv](scores.csv) · [summary.csv](summary.csv)

Assisted by Codex
