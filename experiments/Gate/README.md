# Letting the geometry choose when to update contact

[Experiment index](../README.md) · Historical simulation notes · Gate

**One extra simulation call brought angular speed closer to the independent rigid model in all six tilted trials.** Mean absolute error at 96 ms fell from 0.003998 to 0.000575 rad/s, an 86% reduction. The improvement held through 100 ms. Two short calls temporarily gained energy, and all six tilted runs had slightly more overlap at 100 ms. This remains a diagnostic.

## What we changed

The seated 10 mm plate and linked jaws started under a 0.10 N upward load with gravity off. We used three new starting angles and their mirror images, plus an aligned control. All 14 runs used one host executable, the same cooked scene and the same V5 GPU library with the small-angle rotation change. The normal schedule made 25 calls of 4 ms each. Each call had 64 position passes and one velocity pass.

At the start of a call we checked the opposite edges using the current pose and velocity. If the plate was turning towards vertical with both gaps open, we estimated which edge would reach a jaw first by dividing clearance by closing speed. For an encounter in the next 4 ms, we split the call at the nearest 125 µs, leaving at least 125 µs on each side. The prediction reads no future state and uses no fixed crossing frame. It estimates contact geometry. Pressure may appear before the predicted encounter.

The split adds one contact refresh and one velocity pass. Each run retained 1,600 position passes of nominal duration 62.5 µs. The current pose also determines the new contact geometry, and shorter calls alter preparation of the drive and bias. The nominal planar estimate centres the plate faces on the centre of mass, which differs from the cooked face midpoint by about 0.58 nm.

## Forecasts and measurements

The pre-launch test required improvement on at least four of six tilted trials. Ties counted as misses. All six split once and crossed vertical by 96 ms. The aligned control did not split and its two recorded histories matched. That control still exhibited a small velocity and overlap.

| Starting angle | Selected boundary, ms | Position passes | Reference spin at 96 ms | Unsplit spin | Split spin | Loss during crossing, unsplit → split, µJ |
|---|---:|---|---:|---:|---:|---:|
| +0.238° | 84.250 | 4 + 60 | .07841 | .07716 | .07785 | 6.02 → 3.96 |
| −0.238° | 84.125 | 2 + 62 | .07841 | .07732 | .07775 | 5.21 → 3.93 |
| +0.256° | 87.500 | 56 + 8 | .08682 | .08083 | .08621 | 20.26 → 3.98 |
| −0.256° | 87.250 | 52 + 12 | .08682 | .07936 | .08600 | 21.58 → 3.76 |
| +0.268° | 89.500 | 24 + 40 | .09228 | .08818 | .09184 | 15.08 → 3.80 |
| −0.268° | 89.500 | 24 + 40 | .09228 | .08815 | .09191 | 15.41 → 4.13 |

Spin is the magnitude of the Y angular velocity in rad/s. Every sign agreed with the reference at 96 and 100 ms. The crossing window is the common 4 ms interval containing the predicted rigid crossing. The reference losses for the three angles were 3.47, 3.79 and 3.88 µJ. Energy includes the plate and finger motion, driven spring and work of the upward load. From 80 to 96 ms the mean absolute error in energy loss fell from 11.14 to 1.29 µJ.

## Regressions and unresolved questions

- **The two shortest calls gained energy.** At +0.238° the first 250 µs gained 2.152 µJ, including a spring energy increase of 1.002 µJ. At −0.238° the first 125 µs gained 1.746 µJ, including 0.969 µJ in the spring. Neither call reported a positive impulse from the opposite pair of edges. The 4 ms totals in both cases still showed a loss. Investigate the drive, existing overlap and old contact pressure during those short calls.
- **Overlap persisted.** At 100 ms the mean worst-side overlap rose from 0.717 to 0.729 µm. The individual increases ranged from 0.002 to 0.028 µm. The smallest changes are sensitive to rounding and contact geometry. At +0.256° the largest sampled overlap earlier in the run improved from 1.852 to 0.721 µm.
- **Better spin did not guarantee better placement.** At −0.238° the angle error at 96 ms increased from 0.000335° to 0.000629° and horizontal error increased from 1.49 to 2.16 µm. Both measures improved for the other five starting tilts. Vertical speed error improved in only two of six trials at 96 ms.

The rigid reference starts seated, integrates the constrained motion to vertical and resolves a simultaneous plastic impact at the opposite edges with Coulomb friction 0.5. Its predicted crossing times were 84.530, 87.667 and 89.696 ms. Halving the integration interval preserved the values. This idealisation excludes compliance, overlap and out-of-plane motion. The results say nothing yet about approaching the plate from fully open jaws.

## Included tables

[comparisons.csv](comparisons.csv) · [decisions.csv](decisions.csv) · [ideal.csv](ideal.csv) · [scores.csv](scores.csv) · [timing.csv](timing.csv) · [windows.csv](windows.csv)

Assisted by Codex
