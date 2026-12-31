# An accurate separating axis still leaves the gripper sensitive to the starting angle

[Experiment index](../README.md) · Historical simulation notes · Axis-Run

All 1,259 requested directions matched a winning separating axis, rounded to binary32, for the actual logged box poses. Limiting the change to the first side lowered the loaded pitch rate for all three tilts. It also increased rocking after the load was removed at both ±0.30° starts. Applying the choice more broadly helped −0.25° but increased total vertical impulse fluctuations at −0.30°. This remains a diagnostic. Correctly identifying the deepest pair does not establish that the entire contact patch should use its direction.

## CPU observations

Normal and total Z are RMS vertical impulses in µN·s after summing both pads on each call over 146–210. Total includes friction. Depth is the largest reconstructed overlap through 249 in µm. The last two columns give RMS pitch rate in µrad/s during the 0.9 N load on 250–299 and after its removal on 300–309.

| Start | Mode | Normal Z | Total Z | Depth | Loaded | After load |
|---|---|---:|---:|---:|---:|---:|
| −0.30° | Off | 21.43 | 165.78 | 0.857 | 50.48 | 29.07 |
| −0.30° | First | 1.89 | 179.02 | 0.860 | 43.69 | 42.97 |
| −0.30° | Both | 2.46 | 192.63 | 0.994 | 54.46 | 25.93 |
| +0.30° | Off | 21.52 | 223.84 | 1.613 | 66.09 | 3.69 |
| +0.30° | First | 1.77 | 229.47 | 1.396 | 29.77 | 19.95 |
| +0.30° | Both | 2.42 | 205.20 | 1.276 | 50.69 | 16.56 |
| −0.25° | Off | 17.90 | 152.30 | 1.236 | 50.10 | 28.28 |
| −0.25° | First | 1.43 | 148.40 | 1.091 | 28.09 | 8.95 |
| −0.25° | Both | 1.93 | 144.21 | 1.091 | 11.26 | 8.30 |

Compare each treatment to off. Both also removes the discrepancy threshold on the first side, so the difference between treatments cannot isolate the other jaw. Only the emitted directions on guarded cached patches change. The algorithm does not move points, refresh stored separations or choose individual directions within a patch. The control uses ANCHORSTART whole.

Every treatment met the declared capture, support, release, free pulse and normal Z forecasts. Pre-load peak plate kinetic energy differed by less than 0.004%. Opposition ranged from 180.019 to 180.029 mN·s rounded outward. Peak Z travel during support after load onset stayed below 0.010 µm. Sleep was delayed by 14 calls for first at −0.30° and both at +0.30°. At +0.30° the latter left about −0.000850° pitch on call 499, compared with −0.000005° off. Passing the broad forecasts leaves important angular regressions.

## Included tables

[axisrun_cases.csv](axisrun_cases.csv) · [axisrun_predictions.csv](axisrun_predictions.csv) · [direction-windows.csv](direction-windows.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
