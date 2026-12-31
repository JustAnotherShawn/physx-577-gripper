# Sleep interrupted a rocking grip

[Experiment index](../README.md) · Historical simulation notes · Keep-Grip

On the RTX 3090, all six GPU comparisons reproduced the **same plate and both jaw poses bit for bit on call 212**. The original runs went to sleep there. With just the two wake counters extended at 210, the grip kept moving. No material, drive, solver, geometry or load setting changed. The GRIPBIAS negative start shows why a wake impulse can appear well after the motion that set it up.

| Negative start, GRIPBIAS GPU | Original | Extended wake |
|---|---:|---:|
| Pitch rate at 211, µrad/s | +3452.52 | +3452.52 |
| Pitch at 212, µrad | −19.050 | −19.050 |
| Pitch rate at 212, µrad/s | 0 | +7446.04 |
| Plate Y angular momentum at 212, µN·m·s | 0 | +70.25 |
| Pitch at 214, µrad | −19.050 | +13.824 |
| Pitch at 239, µrad | −19.050 | −0.169 |
| Peak absolute rate on 240–259, µrad/s | 2998.76 | 8.61 |
| Maximum overlap on 250–309, µm | 0.880 | 0.599 |
| Peak plate kinetic energy on 210–309, nJ | 233.74 | 816.18 |

The uninterrupted trajectory crossed zero by 213, overshot, then stayed within 5 µrad from 216 to the load. Both advance predictions passed. Stopping the motion at 212 left a compressed, tilted grip. Waking the grip later starts it from rest in that pose. The wake event is a new response. It does not replay the missing velocity.

## What paid for the motion?

On uninterrupted call 212, the normal and friction angular impulses about Y were +56.961 and −19.277 µN·m·s. With nominal damping these account for the measured +37.678 to within 0.001 µN·m·s. Plate plus jaw kinetic energy rose about 665 nJ. With no vertical load, the driven coordinate closed 399 nm. The nominal 400 N/m spring released about 797 nJ. This leaves a positive estimated loss of 132 nJ on that call. A large rate here does not by itself require an unexplained energy source. Other calls have small negative estimated losses. The estimate cannot certify passivity within a solver call.

On the sleep path the jaw velocities already read zero at 211, even though the reported positions continue to move. At 212 sleeping actors lack the contact reports needed for the same impulse accounting. Matching poses do not prove matching hidden impulses or velocities immediately before sleep.

## Regression checks

All 12 histories matched their reference through PRE 210. All stayed awake on 210–309. All 24 original and comparison histories retained two-sided support for the full 60-call hold and passed the free pulse. CPU histories matched across module launches. CPU sleep boundaries in the original were 211 for flat and 214 for tilted starts.

Keeping the system awake is a diagnostic. In the target run the rate RMS over 210–309 rose from 676 to 1034 µrad/s. The largest overlap over the entire run stayed at 1.331 µm. On ROT V5 with a negative start the final absolute pitch increased from 0.000024° to 0.003521°. The positive CPU start also showed a higher peak rate during the hold. A quieter response to the load cannot establish a better overall solution.

Next test whether moving sleep two calls later freezes the opposite tilt and reverses the wake torque under the same load. The original 10 mm defect, transient magnitudes, impacts and wider regressions remain open.

## Included tables

[keepgrip_cases.csv](keepgrip_cases.csv) · [keepgrip_match.csv](keepgrip_match.csv) · [keepgrip_thresholds.csv](keepgrip_thresholds.csv) · [keepgrip_windows.csv](keepgrip_windows.csv)

Assisted by Codex
