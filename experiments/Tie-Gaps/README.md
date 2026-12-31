# When an offset disappears before the solver

[Experiment index](../README.md) · Historical simulation notes · Tie-Gaps

**The CPU solver received exactly equal gaps for both signs of a 0.125 nm clearance difference.** The initial plate positions retained the shift. The distinction disappeared between the geometric input and the prepared contact rows. At a 1 nm difference the solver received 1.863 nm. This is consistent with binary32 rounding at the 10 mm distance between sphere centres.

| Right minus left clearance, nm | Prepared CPU difference, nm | Local calculation, nm |
|---:|---:|---:|
| 0 | 0 | 0 |
| 0.125 | 0 | 0.124999 |
| 1 | 1.862645 | 0.999989 |
| 10 | 9.313226 | 10.000008 |
| 100 | 100.582838 | 99.999994 |

The reversed offsets give the opposite signed differences. In all 36 CPU histories the prepared pair matches the sphere contact arithmetic in GuPCMContactSphereSphere.cpp. It subtracts centre coordinates before calculating the distance and removing the radii. One binary32 spacing near 10 mm is 0.931323 nm. Subtracting the diameter from the jaw coordinate first preserves the small difference in this axial example. That rearrangement is a diagnostic only. Arbitrary directions, rotated pads, translations and grazing contacts need separate treatment.

## An order effect survives measurable geometry

With eight velocity passes and nominal differences of −0.125, 0 and +0.125 nm, the RTX plate exited step 0 at −0.020897 mm/s for the original creation order and +0.020897 mm/s for the reversed order. At 10 nm the sign still followed creation order, even though reflecting the geometry changed the magnitude. At 100 nm the sign followed the physical offset in both orders. The CPU kept the same order response under link reversal. We have no GPU row trace establishing whether its prepared gaps match the CPU values.

At the tie 64 velocity passes reduced the RTX speed magnitude to about 0.00000032 mm/s. All 36 matched changes from 8 to 64 passes left both gaps and plate position at the end of step 0 identical. Peak penetration then reached 81.61 nm across the matrix. First-step absolute impulse residuals stayed below 0.000022 µN·s for the plate and 0.000094 µN·s for the geared sliders.

A rigid plastic model predicts zero plate speed at a tie and ±1.25 mm/s for unequal gaps in this fixture. The separate Contact-Duration calculations show how finite normal forces can smooth the transition. No material model makes the order of creating two otherwise identical objects physical. Restoring the missing geometry alone cannot fix the observed order dependence.

## Included tables

[pairs.csv](pairs.csv) · [separation.csv](separation.csv) · [trace-calls.csv](trace-calls.csv) · [trace-first.csv](trace-first.csv) · [trace-pairs.csv](trace-pairs.csv)

Assisted by Codex
