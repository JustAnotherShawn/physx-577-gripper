# Moving sleep by 8 ms reversed the wake response

[Experiment index](../README.md) · Historical simulation notes · Sleep-Phase

The GRIPBIAS GPU run starting at −0.25° fell asleep two calls later. The plate stopped on the opposite side of the same rocking motion. With the same +0.1 N load, the direction of the normal angular impulse and the direction of rotation on waking both reversed.

**The first-call speed forecast missed.** We predicted below −500 µrad/s at 250. The measured rate was −465.55 µrad/s. The largest reverse speed arrived 4 ms later at −1916.03 µrad/s. That second call was outside the forecast.

| Negative start, GRIPBIAS GPU | Original sleep | Later sleep | Continuous wake |
|---|---:|---:|---:|
| First sleep call before load | 212 | 214 | None |
| Pitch before load, µrad | −19.050 | +13.824 | −0.169 |
| Normal Y angular impulse on 250, µN·m·s | +48.078 | −20.876 | +1.865 |
| Friction Y angular impulse on 250, µN·m·s | −19.785 | +16.484 | −1.967 |
| Rate after 250, µrad/s | +2998.76 | −465.55 | −8.61 |
| Rate after 251, µrad/s | +2448.79 | −1916.03 | +6.72 |

## Why the second push was larger

Between calls 250 and 251 the combined normal impulse magnitude barely changed. The mean squeeze was 2.000 then 1.998 N. The signed difference in the heights of the two normal impulse centres grew from −7.48 to −16.08 mm. That more than doubled their couple from −29.91 to −64.24 µN·m·s. The horizontal force imbalance countered that couple with +9.04 then +31.86. After accounting for friction and nominal damping the measured changes of Y angular momentum were −4.392 and −13.685 µN·m·s. The largest residual on those two calls was below 0.00024 µN·m·s.

The drive closed 7.45 then 86.15 nm. Nominal spring release was 14.90 then 172.26 nJ. Plate plus jaw kinetic energy increased by 4.36 then 62.89 nJ. The available drive energy can cover both increases. Some later calls show negative estimated losses, including −32.3 nJ at 255. Endpoint accounting cannot establish the physical validity of every internal impulse.

## Controls and remaining questions

All 12 histories matched through PRE 210, slept at 214 and retained the exact plate and jaw poses of the corresponding uninterrupted run at 214. All 36 histories including references passed the free pulse and the full two-sided hold. In the target case peak overlap over 250–309 fell from 0.880 to 0.656 µm. Across 210–309, peak plate kinetic energy rose from 234 to 816 nJ. All three ROT V5 GPU cases showed higher rate RMS during the hold. Flat CPU peak overlap increased from 0.645 to 0.677 µm.

The reversal links the response to when the grip stopped. The saved contact pattern, jaw displacement and solver history all change with the sleep instant. The static calculation in Phase Wedge admits balance at 214 with uniform strip pressure, while linear local pressure requires a restoring tendency. These dynamics alone cannot select a physical material law. Delaying sleep by two calls is an experiment. A settled pose followed by genuine sleep and wake is the next control.

## Included tables

[sleepphase_cases.csv](sleepphase_cases.csv) · [sleepphase_match.csv](sleepphase_match.csv) · [sleepphase_moment.csv](sleepphase_moment.csv) · [sleepphase_thresholds.csv](sleepphase_thresholds.csv) · [sleepphase_windows.csv](sleepphase_windows.csv)

Assisted by Codex
