# Holding the load history fixed isolates a source of the spin

[Experiment index](../README.md) · Historical simulation notes · Late-Bias

The starting mismatch between the two friction anchor positions drives much of the CPU oscillation after the load ends. For ten calls we set only that term to zero in extended TGS contact preparation. The solver retained its current-call sliding correction, friction limits, contact selection, drive and opening command. The 0.9 N external load ended after call 299 in every case.

| CPU start | RMS pitch rate on 300–309, original → ten calls | Final pitch, original | Only 309 changed | All ten changed |
|---|---:|---:|---:|---:|
| −0.30° | 362.63 → 6.19 µrad/s | −0.002526° | −0.004274° | −0.000005° |
| +0.30° | 341.66 → 10.31 µrad/s | −0.008583° | −0.004255° | +0.000005° |
| −0.25° | 139.50 → 14.22 µrad/s | −0.001792° | +0.001686° | −0.000014° |

The ten-call diagnostic met both forecasts for +0.30°. Changing just the last clamped call lowered the magnitude of the rate from 421.83 to 205.86 µrad/s on that start, passing the 210.92 limit. On −0.30° the same one-call edit nearly doubled the release rate and left a larger tilt. Rounding during free rotation can also hide small residual rates.

## One push in detail

The +0.30° CPU plate entered call 300 at +44.72 µrad/s. With the original offset, normal and friction angular impulses were +4.964 and −6.422 µN·m·s and the rate ended at −109.82 µrad/s. Removing the offset changed them to −0.233 and −0.349 µN·m·s. The rate ended at −16.89 µrad/s. The altered friction term changed the normal reaction inside the same call.

All switched CPU cases matched the control until the selected call. The incoming state, commands, contact surfaces and reported friction anchor positions matched on that call. Its impulses and outgoing state differed. The three launches use one executable. All seven static libraries were rebuilt, so their binary hashes differ from the prior build. The source comparison isolates one additional CPU file, 463 normalized build commands matched and the disabled switch reproduced the entire NEARSPREAD ROT output byte for byte. All nine GPU histories also matched the corresponding original case.

## Checks and limitations

Both pads stayed loaded through 309. Every CPU vertical excursion was below 0.783 µm, peak hold overlap below 0.657 µm and the peak linear impulse residual below 0.00082 µN·s. The free pulses passed. At 310 a small tangential impulse persisted despite zero reported normal impulse. Over 300–309 the original CPU histories gained 3.94–21.85 nJ in the measured mechanical budget. The ten-call diagnostic instead lost 0.11–0.98 nJ. On +0.30° the single-call edit increased the apparent gain from 3.94 to 8.24 nJ despite improving the pitch.

The intervention erases any legitimate offset as well as numerical error. It starts after unloading and cannot establish correct static friction or slip under sustained load. The next measurement separates freshly created anchors from older ones and tests rounding in the position arithmetic. These are diagnostic experiments on a native reproduction.

## Included tables

[latebias_cases.csv](latebias_cases.csv) · [latebias_predictions.csv](latebias_predictions.csv) · [latebias_windows.csv](latebias_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
