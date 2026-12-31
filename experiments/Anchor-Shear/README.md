# A one-call change moves the kick to the next call

[Experiment index](../README.md) · Historical simulation notes · Anchor-Shear

The +0.30° CPU history entered the first unloaded call with two retained right-side friction anchors about 21 nm apart vertically from their corresponding plate points. **Halving only this input nearly halved the outgoing pitch rate. Omitting it suppressed the response for one call. It returned 4 ms later, slightly larger.** This test isolates an input responsible for the immediate response. It does not show that the measured motion should be erased or that the remaining response is physically correct.

## Same state, three responses

All runs used shared-point tracking on 250–309 with a central +0.9 N pulse ending after 299. Off is the unscaled ANCHORTRAVEL load history. Half and zero scale only the vertical component of the starting error for retained sites on CPU call 300. The stored sites are untouched. From 301 the original tracking calculation is used again. At +0.30° both left anchors were new and only two right-side values changed.

| Retained Z fraction on 300 | Normal Y impulse | Friction Y impulse | Y rate at 300 | Y rate at 301 | RMS 300–309 | Pitch at 499 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | +14.827 | −19.358 | −457.97 | +107.52 | 201.49 | −0.001724° |
| ½ | +8.596 | −10.950 | −227.19 | −147.15 | 170.40 | +0.003376° |
| 0 | −0.536 | +0.419 | +9.94 | −478.85 | 205.02 | +0.001724° |

Angular impulses on 300 are in µN·m·s and rates in µrad/s. The entering rate was +22.31 µrad/s. Both normal and friction impulses changed despite identical entering contact geometry. The zero case retained the original right-side sites from 250. They entered 301 with vertical differences of 21.259 and 20.890 nm. That call supplied +14.696 normal and −19.307 friction µN·m·s. Omitting this input once slightly increased the full ten-call RMS. Halving it gave the worst absolute final pitch.

On 300 the plate gained 3.292 and 0.700 nJ of kinetic energy at full and half scale. At zero it lost 0.161 nJ. The corresponding changes in plate and jaw kinetic energy plus the nominal drive spring energy were +24.709, +9.080 and −1.092 nJ. Over 300–309 total changes were −3.703, +24.612 and −0.883 nJ respectively. This budget omits contact storage and cannot certify passivity. A low first-call rate does not establish improved energy balance or release.

## Where the 21 nm came from

The independent reconstruction in separation.csv uses the jaw-side point at creation, the two normalized mass poses and the original world lever arms. For each body rotate the lever arm by its relative rotation from creation to the incoming frame. Resolve the change in its Z coordinate into contributions from the initial X, Y and Z components. Subtract the plate terms from the jaw terms and add the relative displacement of the two mass centres.

At +0.30° the recorded solver mass centres have no change in Z from 250 to 300. The plate entered 250 at −4.1304 µrad and 300 at +0.0843 µrad. Rotation acting on the roughly 5 mm X lever arm accounts for 21.076 nm at each right site. The Y components contribute about ±0.176 nm and the Z components about −0.001 nm, giving **21.251 and 20.898 nm**. This displacement exists in the stored motion. It is distinct from the initial mismatch between separately rounded local points on a newly created anchor. At this height binary32 plate centre Z has a 29.8 nm grid. Identical stored coordinates cannot rule out sub-grid movement.

The recorded preparation scale of nearly 16,000/s times the projected selected vector gives 340.01 and 334.37 µm/s on the second tangent before the iterative solve. These products are neither final slip velocities nor forces. The zero intervention retains other components of the vector and thus a tiny projection on that tangent.

## Controls and adverse results

At −0.30° the vertical separations were only ±0.047 nm. Scaling them changed outgoing rate by under 0.007 µrad/s on 300. At −0.25° the separations were 1.100 and 0.586 nm. Removing them changed the outgoing rate from +6.52 to −7.56 µrad/s. The ten-call RMS rose from 7.38 to 42.40 µrad/s.

All predeclared first-call forecasts and control checks passed. Original and control logs matched byte for byte. All nine GPU histories were unchanged. Identical prefixes through 299, incoming state and commands, geometry, operands and seed history were verified. Each intervention changed only the six intended vertical components across three starts on 300. All 60 held calls retained both pads. Peak overlap remained below 0.653 µm, peak per-call held Z momentum discrepancy below 0.00081 µN·s. Normal support ended after 309 and every free pulse passed. These are CPU diagnostic tests with the original GPU module as a control.

## Included tables

[anchorshear_cases.csv](anchorshear_cases.csv) · [anchorshear_predictions.csv](anchorshear_predictions.csv) · [anchorshear_windows.csv](anchorshear_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [separation.csv](separation.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
