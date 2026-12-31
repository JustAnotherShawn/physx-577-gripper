# A fixed extension helped seven grips and caught the eighth mid-swing

[Experiment index](../README.md) · Historical simulation notes · Gap-Delay

Two new starting angles tested whether recent jaw-relative motion could identify grips that needed longer to settle. We compared the normal sleep schedule against a single extension granted only when a measured gap varied by more than 2 µm. The test used the original SYNCPOSE host libraries with ROT V5 and GRIPBIAS GPU modules. The −0.25° start repeated our earlier experiment.

Of nine distinct comparisons, eight triggered. Seven of those had lower peak angular speed on waking. **The positive CPU start got 15 times worse.** A fixed delay can still interrupt real motion. All forecasts for the two targeted negative GRIPBIAS starts passed, including the repeat below 100 µrad/s.

| Backend | Start | Largest gap range, µm | First sleep, base → trial | Peak absolute Y speed on 250–259, µrad/s |
|---|---:|---:|---:|---:|
| CPU | −0.30° | 15.370 | 202 → 216 | 14093 → 2126 |
| CPU | +0.30° | 13.435 | 202 → 216 | 1243 → 18725 |
| CPU | −0.25° | 3.604 | 214 → 228 | 1323 → 475 |
| GPU ROT | −0.30° | 9.870 | 214 → 228 | 14090 → 535 |
| GPU ROT | +0.30° | 12.828 | 214 → 228 | 9406 → 4251 |
| GPU ROT | −0.25° | 1.931 | 212 → 212 | 809 → 809 |
| GPU GRIPBIAS | −0.30° | 7.963 | 214 → 228 | 14078 → 1954 |
| GPU GRIPBIAS | +0.30° | 8.284 | 214 → 228 | 14052 → 1396 |
| GPU GRIPBIAS | −0.25° | 4.654 | 212 → 226 | 2999 → 33 |

## The CPU counterexample

On the original schedule the positive CPU start stopped close to level at −6.66 µrad. With extra time it passed through that same angle on 202 at +29193 µrad/s, reached +327 µrad on 207, swung back and fell asleep on 216 at −204.33 µrad. It was still rocking. Waking under the load accelerated it toward level over four calls. Peak plate kinetic energy during 250–309 rose from 28 nJ to 5353 nJ. Vertical movement over those calls rose from 1.36 to 3.47 µm.

The rule correctly detected the initial motion. Its one opportunity to intervene was already spent when the counters expired again. At 215 the same eight-sample measurement was still 13.33 µm. The next experiment repeats exactly the same test on subsequent expirations. Remaining awake through the load would change the comparison and must be recorded.

## Other controls

The untriggered ROT GPU repeat was identical throughout. Every triggered pair matched through the PRE record immediately before the command, including the initial impact. All 24 histories including repeated CPU controls slept before load, held both pads throughout 250–309 and passed the free pulse. The largest measured hold residuals were below 0.011 µN·s in linear momentum and 0.0021 µN·m·s about Y after nominal damping.

In the positive ROT GPU run, peak hold overlap rose from 0.822 to 0.941 µm and vertical drift reversed direction, from +0.72 to −1.41 µm. Its final absolute pitch rose from below 0.00002° to about 0.0036°. The unchanged ROT repeat still has a negative estimated hold loss of −0.054 µJ. Lower wake speed does not settle these issues. A separate rigid-contact comparison examines which accelerations are expected from the geometry.

## Included tables

[gapbase_predictions.csv](gapbase_predictions.csv) · [gapdelay_cases.csv](gapdelay_cases.csv) · [gapdelay_match.csv](gapdelay_match.csv) · [gapdelay_predictions.csv](gapdelay_predictions.csv) · [gapdelay_windows.csv](gapdelay_windows.csv)

Assisted by Codex
