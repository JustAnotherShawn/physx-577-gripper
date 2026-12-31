# Should a gripped plate swing past centre?

[Experiment index](../README.md) · Historical simulation notes · Seated

**Yes, under the rigid contact assumptions in this test.** A 10 mm plate starting a quarter degree from vertical passed through centre in both the calculation and the RTX 3090 runs. The timing agreed to within a simulation step. The GPU then lost more motion than the calculation predicts.

## Start with both fingers touching

The five tests use the same cooked shapes, mass, friction, linkage, drive, 4 ms step, 64 position passes and V5 GPU build. The plate starts still. We adjusted its horizontal position and jaw opening for each angle so both pads touch from the outset. Reconstructing the sharp boxes from the binary poses put every initial gap or overlap within 2.10 nm of zero. Gravity is off. A 0.10 N force acts upward at the centre of mass for 200 ms, then the drive opens and the load stops.

This isolates the rotation of a seated plate from the earlier impact sequence. The original 3° approach did not begin seated.

| Start | First measured Y rate, rad/s | Calculated first rate, rad/s | Measured angle at 200 ms | Calculated angle at 200 ms |
|---|---:|---:|---:|---:|
| 0° | +0.000469 | 0 | 0° | 0° |
| +0.25° | −0.004496 | −0.004778 | −0.06034° | −0.09826° |
| −0.25° | +0.004971 | +0.004778 | +0.06043° | +0.09826° |
| +3° | −0.005602 | −0.005656 | +1.50555° | +1.49714° |
| −3° | +0.005572 | +0.005656 | −1.50594° | −1.49714° |

Only the four velocity comparisons per case for the first 4 ms were frozen before the run. The reference there uses one implicit step with the geometry fixed. **19 of 20 passed**. The aligned plate acquired a horizontal speed of 89.0 µm/s against a 50 µm/s tolerance around zero. Its reported Y angle remained effectively unchanged. The ideal aligned grip can support this load at rest with 0.05 N friction per side against a 0.5 N limit.

The longer trajectory is a separate analysis made after launch. It follows the moving contact points and resolves the switch at vertical. The two tilted starts of ±0.25° crossed vertical between 84 and 88 ms. Their largest measured overshoots were 0.15205° and 0.15199° at 148 ms. The planar calculation gives **0.17966° at 150.76 ms**. The larger ±3° starts had yet to cross by release. In every run the last positive normal impulse was on frame 49.

## Why the plate keeps turning

At +0.25° the left pad touches the lower plate corner and the right pad touches higher up, at its top edge. The two opposing pushes are 41 mm apart vertically. Keeping the plate static would require tangential-to-normal force ratios of about 3.98 and 4.16. The measured friction coefficient is 0.5. Both sides push, the left edge initially sticks just inside its limit and the plate slides upward past the right edge. Independent hand and numerical calculations agree on **−1.1992 rad/s²** initial angular acceleration.

At 86.63 ms the model reaches vertical at −0.09903 rad/s. The plate is moving. The load shifts to the other pair of edges. The fingers switch from closing at 2.03 mm/s to opening at 2.03 mm/s while the plate retains 99.84% of its angular speed. The two previously loaded edges separate. The plastic impact dissipates about 0.48 µJ. The drive slows the plate as it swings through, then brings it back.

This result can be checked without choosing a unique pressure profile. Let c be the distance from the plate centre to the middle of the common face height and t half the common height. At alignment, simultaneous contact on both sides gives horizontal plate speed cω and opening speed t|ω| after impact. The sum S of normal impulses equals the combined jaw mass times the change in opening speed. Angular and horizontal momentum require

(t − μa) S ≤ (I + M c²) Δω ≤ (t + μa) S

Here a is half the plate thickness, M its mass and I its inertia about Y. The allowed speed retention at the calculated crossing is 99.836–99.872%. The impact calculation checks nonnegative impulses, the full-face gap rates, sliding and sticking, both row orders and energy loss. Removing angular damping changes the calculated crossing by 0.02 ms and the overshoot by less than 0.0003°.

## Where the measured response differs

At +0.25°, between 84 and 88 ms the GPU Y rate changes from −0.09599 to −0.11250 rad/s while the centre slows horizontally. The measured kinetic and drive spring energy, including the work of the upward force, falls by 22.57 µJ in those 4 ms. Over that same interval the model loses 3.72 µJ, including impact, friction and damping. Reversing the starting angle gives 23.63 µJ on the GPU. The measured and modelled states already differ a little at 84 ms. The next check is to start from the same recorded state and isolate which part of the crossing accounts for that difference. An increase in spin alone does not establish energy creation.

The reference assumes sharp rigid edges, a perfect linkage, a planar section, no contact compliance and perfectly plastic impact with Coulomb friction. The native run is three-dimensional. Timing and magnitude can change with compliance, slip, motion out of the plane or a different impact law. This experiment identifies motion that a correction should preserve. It does not establish a verified engine fix.

The checks include 162 onset cases, separate scalar calculations for 24 tilted loaded cases, two integration resolutions, two angular damping values and eight face impact tests. The four coefficients in the impact sensitivity sweep change only the impact law. The trajectory uses 0.5 throughout. The continuation explicitly checks its assumed contact modes and stops at 200 ms. The reconstruction code checks poses, materials, source, GPU identity and forecast hashes against all five recorded runs.

## Included tables

[events.csv](events.csv) · [flat.csv](flat.csv) · [match.csv](match.csv) · [onset.csv](onset.csv) · [overshoot.csv](overshoot.csv) · [path.csv](path.csv) · [scores.csv](scores.csv)

Assisted by Codex
