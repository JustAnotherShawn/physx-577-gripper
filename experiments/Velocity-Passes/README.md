# A single change to the velocity solve reverses the spin

[Experiment index](../README.md) · Historical simulation notes · Velocity-Passes

**The linkage explains why our pressure forecast missed.** With the fingers free to respond independently, an ordered replay predicted 1165.02 µN·s at right corner 2. Enforcing the gripper linkage between contact passes predicted 1515.015 µN·s. The measured CPU result was 1515.015 µN·s. The solver keeps adjusting the normal loads even though physical time has stopped advancing for this call.

We changed the number of velocity passes at call 146 only. All six one-pass histories matched the earlier control. For each tilt and backend the initial history, contact geometry and pose at 146 were unchanged. Both bodies returned to one velocity pass on 147. CPU contact traces show the shorter runs were exact prefixes of the longer ones. The GPU supplies endpoint observations only.

## What moved

For −0.30° the original prediction that the CPU right corner would lose more than half its impulse at 32 passes failed. It retained 64.85%. The second prediction succeeded. The plate's Z spin changed sign by 16 passes on both backends.

| Velocity passes | CPU right 2, µN·s | CPU right 3, µN·s | CPU Z spin, mrad/s | RTX Z spin, mrad/s |
|---:|---:|---:|---:|---:|
| 1 | 2336.24 | 1567.64 | −3.894 | −19.001 |
| 4 | 2301.19 | 1719.74 | −1.163 | −13.222 |
| 16 | 1980.71 | 2227.06 | +7.369 | +2.977 |
| 32 | 1515.01 | 2730.56 | +14.650 | +6.705 |

The plate's Z angular impulse from normal contact in this CPU case changed from −89.17 to −1.94 µN·m·s. The friction contribution changed only from −0.98 to −1.09. The plate was already rotating at entry. Removing most of the opposing normal moment allows it to keep rotating in the original direction. The GPU has its own incoming state and pressure history. Its normal moment goes from −96.48 to +24.57 µN·m·s. The same change of spin sign does not imply the same loaded corners.

## Why it takes so many passes

The two finger velocities are constrained to be equal and opposite. After each contact pair the intervening change to each jaw's X speed matched subtraction of their shared mean within 0.00030 µm/s. Plate velocity was continuous through all 147 observed transitions. Applying that one projection between ordered contact sweeps from the original one-pass inputs predicted the 32-pass CPU histories at all three tilts to within 0.00024 µN·s per normal row and 0.000005 mrad/s per angular component. This tests the net linkage response. The observer cannot exclude cancelling internal impulses.

At −0.30° opposing corners can exchange load while their effects on plate motion nearly cancel. A calculation freezing shear at pass 1 predicted the four normal loads through pass 32 within 0.577 µN·s. One component moves approximately 12.56 µN·s per pass and barely decays. The right row 2 speed still exceeds its normal target by 1.140 mm/s at pass 32. The inferred slow response follows from the coupled equations. No real-time lag is required to reproduce it.

## Why more passes are insufficient

At 32 passes the old friction test no longer detected a violation. A stronger direction still excludes local dry shear at the reported sites for both backends. At μ = 0.505 both also fail with 150 µm of moment arm uncertainty. With 250 µm neither can be excluded by that relaxed test at 0.505. At the configured μ = 0.500 the GPU still fails at 250 µm. The largest relative motion of the tracked material points in the CPU position solve was 55.91 µm. Pressure could migrate independently of those material points.

All 24 histories passed the existing impact, energy, overlap, load, release and free-pulse screens. Changing the iteration count still affected the eventual alignment. In the −0.30° RTX case, the 32-pass plate ended the last loaded call at +0.000024° pitch with Y angular speed −387 µrad/s. It then rotated freely until sleep at −0.007713°. The one-pass result was +0.000077°. The difference mostly developed after release. The loaded pitch alone would miss it.

The tests distinguish a normal redistribution mechanism, an independent shear representability problem and residual free rotation. They do not establish which physical alignment is correct. A candidate should be tested for all three.

## Included tables

[dual.csv](dual.csv) · [metrics.csv](metrics.csv) · [metrics_146.csv](metrics_146.csv) · [metrics_windows.csv](metrics_windows.csv) · [mimic.csv](mimic.csv) · [mimic_errors.csv](mimic_errors.csv) · [prediction.csv](prediction.csv) · [pressure.csv](pressure.csv) · [rates.csv](rates.csv) · [relaxed.csv](relaxed.csv) · [release.csv](release.csv) · [sites.csv](sites.csv) · [sliders.csv](sliders.csv) · [transfer.csv](transfer.csv) · [travel.csv](travel.csv) · [visits.csv](visits.csv)

Assisted by Codex
