# Rechecking for motion kept the grip from freezing mid-swing a second time

[Experiment index](../README.md) · Historical simulation notes · Gap-Repeat

Five distinct grips were still moving enough to qualify for another extension. Repeating the same measurement lowered the peak wake rate in all five. The other four histories matched the single-extension trial exactly. All nine slept before the external load, including the CPU case that had previously worsened.

| Backend and initial tilt | Original | One extension allowed | Repeat checks | First sleep with checks |
|---|---:|---:|---:|---:|
| CPU −0.30° | 14093 | 2126 | 632 | 230 |
| CPU +0.30° | 1243 | 18725 | 806 | 244 |
| CPU −0.25° | 1323 | 475 | 475 | 228 |
| ROT GPU −0.30° | 14090 | 535 | 535 | 228 |
| ROT GPU +0.30° | 9406 | 4251 | 464 | 242 |
| ROT GPU −0.25° | 809 | 809 | 809 | 212 |
| GRIPBIAS GPU −0.30° | 14078 | 1954 | 42 | 242 |
| GRIPBIAS GPU +0.30° | 14052 | 1396 | 31 | 242 |
| GRIPBIAS GPU −0.25° | 2999 | 33 | 33 | 226 |

The three rate columns give peak absolute plate Y angular speed in µrad/s during the first ten calls under load. Duplicate CPU histories are counted once. All advance predictions passed.

## Why the CPU result changed

In the +0.30° CPU run the largest gap variation over eight observations was 13.435 µm on 201, 13.326 on 215, 5.413 on 229 and 1.526 on 243. The first three exceeded 2 µm. The plate slept on 244 at −4.13 µrad and spent six calls asleep before the load. With just one extension it had stopped on 216 at −204.33 µrad. The peak plate kinetic energy over the hold fell from 5.353 to 0.0139 µJ. The earlier peak on 200–309 stayed at 15.60 µJ in both trials. The extra checks allowed the grip to continue moving.

## Why the experiment remains open

The repeat test used a driver observer on this specific geometry, eight fixed sample sites and a 4 ms clock. All four unmodified histories and the unchanged prefixes through the commands include the original impact. The protocol never needed an edit during the load. All 36 histories including controls retained both pads over 250–309 and passed the independent free pulse. In the repeat group the largest linear impulse discrepancy during the hold was below 0.00048 µN·s. The pitch discrepancy including nominal damping was below 0.00015 µN·m·s.

Several regressions remain. Final pitch after release on the negative CPU 0.30° case went from effectively zero with one extension to −0.00335° with repeated checks. The positive ROT GPU case drifted −1.694 µm in Z during the hold versus −1.407 µm. Its estimated hold loss changed from +0.480 to −0.167 µJ. The original impacts still produced up to 1.437 µm overlap in these trials. Opening reports a small tangential impulse even with zero reported normal impulse. The tests do not establish a universal sleep threshold, passivity or correct friction above the holding limit.

## Included tables

[gaprepeat_cases.csv](gaprepeat_cases.csv) · [gaprepeat_events.csv](gaprepeat_events.csv) · [gaprepeat_predictions.csv](gaprepeat_predictions.csv) · [gaprepeat_windows.csv](gaprepeat_windows.csv)

Assisted by Codex
