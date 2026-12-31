# The plate still slides and brakes under a 1.2 N load

[Experiment index](../README.md) · Historical simulation notes · Anchor-Slide

All nine CPU histories met the predeclared sliding, braking, impulse and support limits. The biggest change in loaded travel was **0.148 µm over about 3.23 mm**. The +0.30° case showed a rotational regression worth following. Switching the friction calculation on during loading raised its braking pitch-rate RMS from 18.85 to 36.08 µrad/s.

## What changed

This is the same shared-point diagnostic as ANCHORTRAVEL, with only the held pulse raised from +0.9 to +1.2 N. Off uses the previous friction starting error. Late replaces it only on 300–309, and load replaces it on 250–309. The plate is free to slide throughout. A new site has zero displacement at creation. For a uniquely retained pair, the correction uses actual displacement from a common world point attached to both bodies at creation. The solver remains responsible for velocity, friction limits and all motion during each call.

For a plate of 1.24 kg starting at rest under a constant +1.2 N load opposed by 1 N for 200 ms, uniform acceleration gives 3.226 mm and +32.258 mm/s. If the same friction then brakes the plate for 40 ms with no applied load, it should travel a further 645.16 µm and stop. The idealization assumes constant normal load and fixed friction direction. The measured impulse and speed account for the small departure from these values.

| Start | Mode | Loaded travel µm | End speed mm/s | Opposition mN·s | Braking travel µm | Residual speed mm/s | Braking RMS pitch rate µrad/s |
|---|---|---:|---:|---:|---:|---:|---:|
| −0.30° | off | 3230.407 | 32.2948 | 199.9544 | 645.757 | 0.0430 | 2.15 |
| | late | 3230.407 | 32.2948 | 199.9544 | 645.757 | 0.0430 | 2.15 |
| | load | 3230.466 | 32.2935 | 199.9559 | 645.697 | 0.0426 | 2.08 |
| +0.30° | off | 3230.780 | 32.2950 | 199.9540 | 645.727 | 0.0439 | 18.85 |
| | late | 3230.780 | 32.2950 | 199.9540 | 645.727 | 0.0439 | 18.85 |
| | load | 3230.632 | 32.2936 | 199.9557 | 645.726 | 0.0425 | 36.08 |
| −0.25° | off | 3230.260 | 32.2922 | 199.9574 | 645.667 | 0.0419 | 2.08 |
| | late | 3230.260 | 32.2922 | 199.9574 | 645.667 | 0.0422 | 2.04 |
| | load | 3230.349 | 32.2923 | 199.9576 | 645.667 | 0.0419 | 2.10 |

## What the contacts did

In each run **all 720** CPU anchor records during loading and braking were newly selected and at the nominal friction limit. No retained pair was available in this interval. Both jaws remained loaded, and relative material motion reached about 128 µm in a single call. Every new pair starts from zero in the selected windows, yet the moving surfaces remain free to slide. This checks dynamic slip and braking. It does not test whether a persistent pair retains its history under a lighter load.

The largest absolute Z momentum discrepancy over a full loading interval was 0.251 µN·s or less. Peak reported overlap stayed below 0.650 µm. Mechanical loss over the loading interval was 3.2298–3.2305 mJ and over braking 0.6465–0.6467 mJ, close to the independently estimated magnitude of friction work. The comparison uses endpoints and excludes unresolved contact storage. It cannot establish passivity.

Normal support ended after 309. A small tangential impulse remained on 310. Every free pulse passed. For +0.30° the full load-window change shifted the pitch at call 499 from about +0.000005° to −0.000845°. The absolute difference is small but survives release. These tests alone cannot determine which tilt is physically correct. The intervention began after initial impact in every case.

## Evidence

One host with the same seven ANCHORREAD CPU libraries and retained ROT V5 GPU module produced the three runs. Off exactly matched GRIPSPREAD ROT. All nine GPU histories were identical to their controls. CPU prefixes, switch inputs, contact geometry and preparation operands matched. All 1,970 preparation records in each trace passed independent arithmetic checks. There were no unresolved sites. Twelve records per mode lacked a callback outside the hold during sleep. Of 720 active sites in load, 715 vectors changed. All 120 in late changed.

## Included tables

[anchorslide_cases.csv](anchorslide_cases.csv) · [anchorslide_predictions.csv](anchorslide_predictions.csv) · [anchorslide_windows.csv](anchorslide_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
