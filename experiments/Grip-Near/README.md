# The plate crept at 90% of nominal friction capacity

[Experiment index](../README.md) · Historical simulation notes · Grip-Near

The 0.9 N load moved the plate upward by 108–136 µm in all nine distinct simulations. Every trajectory missed both the 100 µm movement forecast and the 10 µm precision check. Over 86 µm accumulated after the first ten loaded calls in each case. This is sustained movement during the load.

The combined squeeze was about 2 N. An aligned grip with friction coefficient 0.5 could in principle hold 1 N. Each trial had the exact same history as the corresponding 0.1 N control through 249. Both pads remained loaded through 309. Peak hold overlap was 0.630–0.664 µm. The total opposing contact impulse was 179.48–181.56 mN·s against 180 mN·s applied. All plates ended below 0.009 mm/s absolute vertical speed on 309. All free pulse checks passed.

## Work depends on how time is sampled

During the loaded 200 ms the vertical load did 97–123 µJ of work by measured displacement. Using mean endpoint velocities instead changes the estimate by 231–234 µJ. The friction impulses appear to supply 112–135 µJ when evaluated with mean endpoint velocities, yet oppose motion by 108–137 µJ with transported material displacements. These estimates even differ in sign. The recorded totals do not establish the sign of instantaneous friction work.

## Included tables

[gripnear_cases.csv](gripnear_cases.csv) · [gripnear_predictions.csv](gripnear_predictions.csv) · [gripnear_windows.csv](gripnear_windows.csv) · [work_signs.csv](work_signs.csv) · [work_windows.csv](work_windows.csv)

Assisted by Codex
