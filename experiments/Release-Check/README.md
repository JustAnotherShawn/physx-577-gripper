# Residual spin and the angle after opening

[Experiment index](../README.md) · Historical simulation notes · Release-Check

The flat plate already carries enough spin to explain its final tilt when the jaws open. On the combined SYNCPOSE host with ROT V5 on the GPU, the pitch grows from +0.00006762° at the last contact impulse to +0.00437567° at sleep. **98.45% of the final angle accumulates after call 309.** The measured angular rates predict slightly more rotation than the stored orientation shows.

## The last two loaded contacts

The jaws still hold the plate at calls 308 and 309. The extra external 0.1 N pulse ended at 299. Call 310 opens the jaws. All reported normal impulses are zero after 309.

| GPU host | Call | Pitch-axis angular velocity, µrad/s | Left normal | Right normal | Sum of normals | Unresolved | Change in angular momentum |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stock | 308 | +9.02 → −5.85 | −440.128 | +441.055 | +0.927 | −1.068 | −0.140 |
| Stock | 309 | −5.85 → +5.79 | −440.788 | +440.342 | −0.447 | +0.556 | +0.110 |
| SYNCPOSE | 308 | −316.59 → +249.72 | −445.698 | +438.867 | −6.832 | +12.175 | +5.343 |
| SYNCPOSE | 309 | +249.72 → +227.25 | −445.008 | +439.756 | −5.252 | +5.040 | −0.212 |

The five rightmost columns are angular impulses about the world Y axis in µN·m·s. They use the plate centre of mass. The end states give the change in angular momentum from the rotating inertia tensor. The normal columns use the original point ledger with the lever arm taken at the start of each call. The unresolved column is the difference. It may include friction, damping, changes in the lever arm during a call and numerical effects. It is not a direct friction measurement.

On call 308 the unresolved contribution is larger than the normal imbalance and opposite in sign. This is where the spin crosses zero in this pair of calls. On 309 most of the imbalance cancels, leaving a positive spin of 227.247 µrad/s. The first open call ends at 227.118 µrad/s with no reported normal impulse. Resolving the reversal needs the actual friction impulses and their moment arms during the solve.

## Motion after release

Over 310 through 398 the plate rotates freely in the measured histories. Call 399 reports sleep and retains the orientation of 398. The later free pulse does not change the measured final pitch. The table shows the pitch change from the end of 309 to the end of 398.

| GPU host and starting tilt | Observed drift, ° | Integral of measured pitch rate, ° | Rotation from 3D endpoint rates, ° |
|---|---:|---:|---:|
| Stock flat | +0.00000966 | +0.00011568 | +0.00011566 |
| SYNCPOSE flat | +0.00430805 | +0.00459252 | +0.00459205 |
| Stock +0.25° | −0.00170961 | −0.00154850 | −0.00154835 |
| SYNCPOSE +0.25° | −0.000000015 | −0.00032889 | −0.00032886 |
| Stock −0.25° | +0.00000964 | +0.00018714 | +0.00018712 |
| SYNCPOSE −0.25° | +0.00000966 | −0.00000588 | −0.00000588 |

For flat SYNCPOSE on the GPU, the measured Y rate falls from 227.118 to 223.156 µrad/s from 310 to 398. The ratio is 0.98255588. Nominal damping of 0.05/s at 4 ms gives (1 − 0.05 × 0.004)⁸⁸ = 0.98255225. Stock gives 0.98255473. Both decay rates are consistent with the expected scale.

## Why the measured drift differs

Near this orientation the two largest quaternion components are close to −0.7071 and +0.7071. Neighbouring binary32 numbers are separated by 2⁻²⁴ for both components. One spacing on each component in the same direction represents about 0.000009659° in pitch. For almost pure Y rotation, the half-spacing threshold here is about 21.07 µrad/s at 4 ms. This estimate depends on orientation and step size.

For each call the script rotates the previous quaternion in double precision using the full measured world angular velocity at the end of the call, then predicts the nearest integer change in the Y and W components in units of that spacing. Across **all 1,056 updates from 311 through 398**, both predicted component increments match the logged values exactly. These cover 12 runs across both processors, both hosts and all three starting tilts.

- Flat SYNCPOSE on GPU requires 5.294 to 5.388 spacings per component and advances by exactly five each call. Its observed drift across the full release is 6.19% below the rate integral.
- Flat stock on GPU requires only 0.133 to 0.136 spacings. Both dominant components stay unchanged throughout 311–398. The other components still move.
- The GPU SYNCPOSE +0.25° case also stays below half a spacing. The apparently stable final pitch masks residual spin.

The first open call, 310, is a transition. Several cases differ from the endpoint prediction by one spacing per dominant component, including both flat GPU runs. The exact agreement above excludes that call. Rates are observations at call boundaries, not the individual solver passes. This evidence supports orientation rounding during coasting and does not identify which instruction rounded. The largest difference between hosts originates in the residual spin at release. Quantization can obscure the size and even the direction of small drifts.

The original script checks the two raw log hashes and the exact state and contact table hashes. It recalculates pitch as atan2 of the world X and Z components of the rotated local X axis, differentiates that projection using the full world angular velocity, and integrates with the trapezoid rule. A separate calculation multiplies quaternions using the end-of-call world rotation rates. It computes the angular momentum directly from the logged mass-space inertia and orientation. See summary.csv, rotation.csv and moments.csv. Tilt codes 0, 1 and 2 mean flat, +0.25° and −0.25°. GPU 0 indicates CPU.

## Included tables

The original analysis also used `rotation.csv`. That table is omitted from this selection.

[moments.csv](moments.csv) · [summary.csv](summary.csv)

Assisted by Codex
