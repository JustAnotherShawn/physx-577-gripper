# The kick follows waking, even without the external load

[Experiment index](../README.md) · Historical simulation notes · Prewake

The plate had been waking on the same call as the 0.1 N load. We woke just the plate 40 ms earlier and left the force command untouched. **The negative-tilt GRIPBIAS GPU run reproduced almost the entire kick on the first awake call with no external load.** The gripper was still squeezing. The subsequent force command produced a much smaller change.

| Measurement | Original schedule | Wake 40 ms earlier |
|---|---:|---:|
| First awake call after sleep | 250 | 240 |
| External vertical force at wake | 0.1 N | 0 N |
| Peak pitch speed on 240–249 | 0 | 3015.12 µrad/s |
| Peak pitch speed on 250–259 | 2998.76 µrad/s | 35.73 µrad/s |
| Peak plate kinetic energy over 240–309 | 233.74 nJ | 240.23 nJ |
| Peak overlap over 240–309 | 0.880 µm | 0.871 µm |

Both advance predictions passed. The earlier wake moved the transient. It did not eliminate it. At 240 the normal angular impulse was +46.950 µN·m·s, friction supplied −18.503 and the measured change was +28.447. The first wake under load had given +48.078, −19.785 and +28.292 respectively. The incoming body states, contact surfaces and anchor locations matched at the two wake events.

## Controls and limitations

All 12 comparisons matched through PRE 240. Both pads stayed loaded throughout 250–309 and all free pulses passed. On the original ROT V5 GPU, moving the wake earlier increased pitch rate RMS across 240–309 for all three starting tilts. A timing workaround could worsen another grip.

This establishes that the vertical pulse is unnecessary for the large transient in this run. The plate may already have been out of equilibrium when sleep stopped it. The squeeze drive, pre-existing overlap and solver correction remain active explanations. A continuous-awake comparison can show what happens if contact motion continues through the original sleep boundary.

## Included tables

[prewake_cases.csv](prewake_cases.csv) · [prewake_examples.csv](prewake_examples.csv) · [prewake_match.csv](prewake_match.csv) · [prewake_thresholds.csv](prewake_thresholds.csv) · [prewake_windows.csv](prewake_windows.csv)

Assisted by Codex
