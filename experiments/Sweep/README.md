# One change in contact order survived the final velocity solve

[Experiment index](../README.md) · Historical simulation notes · Sweep

PhysX 577 simulation.

At +0.30°, moving one contact withdrawal forward by one place in the same solver visit increased the right jaw's vertical impulse on the plate by **234.53 µN·s**. The final velocity solve removed 130.57 µN·s of that difference. The plate finished the 4 ms call with 103.95 µN·s extra upward impulse. The following call removed another 100.24 µN·s. This is substantial recovery over two calls, with a different position and orientation history.

These measurements come from a native checked CPU build. Only the right pad's four normal updates on position visit 63 of one call changed order. There was no change to contact generation, prepared gains, timestep, velocity solve, friction order, accumulator indices or the summation order for the friction budget. The off build reproduced PUSHPATH. The GPU histories are unchanged controls.

## The individual withdrawal

Rows 0 and 1 are the two upper points on the right pad at +0.30° call 173. Row 3 is the lower point with positive Y. Tail uses 0132. Early uses 0312. The sole swap moves row 3 ahead of row 1. Before the swap, row 1 read an opening speed of 21.71 mm/s. Afterwards it read 2.56 mm/s because row 3 had already withdrawn nearly all its carried impulse. Its target remained 23.79 mm/s. The resulting update grew from 50.87 to 518.62 µN·s.

The normal updates on that jaw went from removing 0.282 µJ to adding 6.251 µJ to the joint kinetic energy of jaw and plate. Both tangent pairs hit their limits. The larger total normal impulse raised the friction limits. The additional vertical impulse was −0.073 µN·s from the normals themselves and +234.598 from friction. The plate alone ended the call with 0.722 µJ less kinetic energy than the control. A local rise in energy is insufficient evidence of a launch.

## How much reached the plate?

All values are changes in cumulative vertical impulse in µN·s relative to Off. Tail and Off matched through all 500 calls at every tilt. Lower uses 2301. At −0.30° all orders reproduced the entire control history.

| Tilt and order | Right update | Other jaw later in visit 63 | Velocity solve | At call end | Through next call |
|---|---:|---:|---:|---:|---:|
| +0.30° Early | +234.53 | 0.00 | −130.57 | +103.95 | +3.71 |
| +0.30° Lower | +236.48 | 0.00 | −162.51 | +73.96 | −4.52 |
| −0.25° Early | +195.30 | −46.78 | −77.70 | +70.82 | +2.60 |
| −0.25° Lower | +196.73 | −49.66 | −87.23 | +59.84 | +237.09 |

In the last case the difference grew on the next call. It fell to +5.49 µN·s over five calls. A test of single-call peaks would miss the reversal in the other histories. A test of long-window totals would miss the intervening motion.

## Accuracy and regressions

All 12 forecasts were frozen before the run and returned unchanged with the captures. The incoming packets, all 20 predicted outgoing float words per case and each break flag matched. Replay reproduced all 8,580 measured jaw visits, 34,320 normal rows and 17,160 tangent pairs. The peak measured vertical momentum residual inside the sampled calls was below 0.00047 µN·s. The endpoint kinetic energy discrepancy was below 0.029 nJ.

The contact timing, capture, pre-load energy, overlap, two-sided support, load resistance, release and free pulse screens all passed. Their limits did not exclude larger changes in rocking. At −0.25° Lower reduced crossing overlap from 1.237 to 0.683 µm, yet increased RMS pitch rate under the later 0.9 N load from 50.1 to 303.5 µrad/s. At +0.30° Early reduced crossing overlap from 1.613 to 0.994 µm and increased unloaded RMS pitch rate on calls 300–309 from 3.69 to 59.87 µrad/s.

The result isolates a sensitivity to when one point gives an impulse back. It does not identify a preferred ordering, prove the correct physical motion or establish that this mechanism causes the original launch. Reordering alone is unsuitable as a fix.

## Included tables

[energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [handback-totals.csv](handback-totals.csv) · [normal-sites.csv](normal-sites.csv) · [prediction-check.csv](prediction-check.csv) · [predictions.csv](predictions.csv) · [sweep_cases.csv](sweep_cases.csv) · [sweep_pair.csv](sweep_pair.csv) · [sweep_rows.csv](sweep_rows.csv) · [transfer.csv](transfer.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
