# The same force setting also prevents most creep below the slip limit

[Experiment index](../README.md) · Historical simulation notes · Near-Spread

At 0.9 N the largest vertical excursion fell from 108–136 µm to **under 0.924 µm in each of nine distinct trajectories**. The 4 ms call, external force, friction, contact geometry, sleep observer and drive stayed the same. The original and changed histories matched through call 249 after removing only the flag bit. The first difference occurred on the first loaded call. The three CPU trajectories repeated exactly across the two launches.

## Hold checks

Every case passed the five advance tests and the separate 10 µm diagnostic. Opposing impulse was 179.997–180.029 mN·s against 180 mN·s of applied load. The vertical momentum residual was below 0.006 µN·s. Both pads supported the plate through all 60 calls and maximum overlap during the hold was 0.660 µm or less. Absolute vertical speed was below 0.024 mm/s at 299 and 0.011 mm/s at 309. Travel from 259 to 299 ranged from −0.476 to +0.701 µm. The free pulse preserved the expected change in speed and shortened excess travel by 31.77–31.80 µm.

The companion GRIPSPREAD trial at 1.2 N retained substantial sliding. This distinction matters because suppressing all movement would also appear to fix a lightly loaded grip.

## The alignment regression

On CPU with +0.30° starting tilt, the final angle worsened from −0.00081° to **−0.00858°**. After the 0.9 N load ended on 299, pitch rate swung between +454 and −569 µrad/s while the jaws were still closed. It went from −65 to −422 µrad/s in call 309. About −4.041 µN·m·s of normal angular impulse and +0.674 µN·m·s of friction drove this last change. At opening on 310 the rate was still −422 µrad/s with no reported normal impulse. The released plate carried the existing spin until it slept. On the −0.30° CPU case, the RMS pitch rate over 250–309 also rose from 96.46 to 154.86 µrad/s. The other eight distinct RMS rates fell.

The difference between external work from displacement and from endpoint impulse estimates was at most 4.13 µJ, down from 231–234 µJ. The ROT GPU +0.30° case shows an apparent gain of 0.569 µJ on the loaded interval. The friction work estimates still disagree in sign in some histories. Passivity and the causes of residual spin remain open.

## Included tables

[loss_pairs.csv](loss_pairs.csv) · [nearspread_cases.csv](nearspread_cases.csv) · [nearspread_predictions.csv](nearspread_predictions.csv) · [nearspread_windows.csv](nearspread_windows.csv) · [work_signs.csv](work_signs.csv) · [work_windows.csv](work_windows.csv)

Assisted by Codex
