# What reversed the plate before release?

[Experiment index](../README.md) · Historical simulation notes · Grip-Tangent

In the flat 10 mm SYNCPOSE run on the RTX 3090 with ROT V5, the plate changed pitch rate from −316.59 to +249.72 µrad/s in call 308. The opening command comes on 310. Both jaws still squeeze during 308 and 309. Each call lasts 4 ms.

| Call | Normal moment | Left friction | Right friction | Nominal damping | Measured change in angular momentum |
|---|---:|---:|---:|---:|---:|
| 308 | −6.831814 | +6.127124 | +6.047079 | +0.000597 | +5.342950 |
| 309 | −5.252198 | +2.487754 | +2.552894 | −0.000471 | −0.212020 |

All entries are Y angular impulses in µN·m·s about the plate centre of mass. On call 308 left and right tangential Z impulses are +1.225436 and −1.209401 mN·s. Together they give just +0.016036 mN·s along Z. Their opposite lever arms make their turning effects add. The normal impulses alone predict the wrong direction of the change. Call 309 ends at +227.25 µrad/s.

## Checks and limits

The anchor reports reproduce every original record in all twelve 500-call histories across both static cores, both backends and all three starting tilts. The sign follows from linear momentum during the loaded calls 260–289. The worst residual in 120 reserved loaded calls is below 0.8 nN·s. The 24 pre-opening checks close within 0.000204 µN·s in linear impulse and 0.000041 µN·m·s in pitch after nominal damping. Angular momentum was excluded from calibration.

In couple.csv side 1 is left and side 2 right. Compare net tangential impulse and sum of the two reported anchor magnitudes with 0.5 times the pad's total normal impulse. The largest ratios across 48 pad samples are 0.89517 and 1.00000030 respectively. The last column compares the largest individual anchor with half that allowance as a diagnostic. One right anchor reaches that scale on 308 even though the net pad uses only 61.35% of the full allowance.

The impulses explain the change in spin. They do not tell us whether the applied friction was physically justified. A total within the friction bound leaves the direction of slip, any stored tangential displacement and the sequence of work within each call unresolved. The plate is free to move in three dimensions.

## Included tables

[couple.csv](couple.csv) · [tangent_parity.csv](tangent_parity.csv) · [tangent_release.csv](tangent_release.csv) · [tangent_signs.csv](tangent_signs.csv)

Assisted by Codex
