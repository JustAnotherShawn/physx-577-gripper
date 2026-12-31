# Timing the step to the nominal hit

[Experiment index](../README.md) · Historical simulation notes · Time-Landing

Moving one boundary to 328.125 µs moved the first right push into the nominal impact step. It improved the final plate position in only 2 of 16 paired cases. Both schedules already gave small final position errors, below 1.5 nm. The experiment changed the two adjacent step lengths while preserving eight calls, one position and eight velocity passes per call, and the nominal final time of 500 µs. All 64 histories match their original BIRTHORDER controls through step 3. The 16 regular histories match throughout, including CPU packets after removing the changed scene id.

| Step 4 end relative to nominal hit | First CPU right push | Peak overlap over all calls, nm | Worst final plate position error, nm |
|---|---|---:|---:|
| −15.625 µs | Velocity visit 1 | 1.745 | 1.337 |
| −1 µs | Velocity visit 1 | 1.864 | 0.997 |
| 0 | Velocity visit 1 | 1.726 | 1.463 |
| +1 µs | Position visit | 9.341 | 2.287 |

One microsecond before nominal impact the first right impulse was already 392–999 µN·s across CPU and RTX. On the nominal boundary the measured step-entry state extrapolates to about 1.33 nm clearance. Rounding matters at that scale. One microsecond later the CPU position visit supplied only 3.15–6.17 µN·s. Velocity visits contributed the rest after the pose was written. The step of first right impulse was 4 in every run.

Compared with the regular schedule, landing at the nominal hit reduced peak overlap over the common final three samples in 11 of 16 pairs, over all calls in 4, and reduced absolute final speed error in 9. Every final opening classification agreed with the ideal model at the 10 nm threshold. Reversing sibling creation still changed motion in all 16 RTX pairs and none on CPU. No GPU visit sequence was measured.

## Included tables

[control.csv](control.csv) · [endpoint_pairs.csv](endpoint_pairs.csv) · [trace-calls.csv](trace-calls.csv) · [trace-first.csv](trace-first.csv) · [trace-pairs.csv](trace-pairs.csv)

Assisted by Codex
