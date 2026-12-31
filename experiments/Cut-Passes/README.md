# What a second velocity pass removes

[Experiment index](../README.md) · Historical simulation notes · Cut-Passes

**The second pass removes the last reported normal impulse on the jaw that was already supporting the plate. The plate keeps its displacement.** In the +0.30° CPU case the right estimate changes from 461.236 µN·s at the last position visit to 19.605 after one velocity pass, then zero after two. On RTX at ±0.30° the corresponding estimates after one pass are 120.86 and 120.66 µN·s. Both reach zero on pass two. Other cases were already at zero after one pass.

Only the number of velocity iterations in the fifth 0.5 ms piece of logical interval 146 changed. The eight position visits had already advanced the motion. All 18 histories match their control through entry to the changed piece. Every matched set retains identical pose words, joint positions and reported contact geometry at its exit. The CPU traces are exact prefixes. The one-pass control reproduces TIMECUT eight in all four streams.

## What we predicted correctly

| CPU tilt | Returning jaw | Predicted at 2 passes | Observed | Predicted at 8 | Observed |
|---|---|---:|---:|---:|---:|
| −0.30° | right | 1426.65 | 1426.65 | 1673.78 | 1673.78 |
| +0.30° | left | 1375.16 | 1375.16 | 1657.08 | 1657.08 |

Values are accumulated normal impulses in µN·s. The pre-run calculation applied the recorded contact equations and removed the mean jaw velocity after each pair. Across 33 pass observations including shared prefixes, its largest error in a pad total was below 0.00012 µN·s. The model also predicted the plate's horizontal momentum change to within 0.00058 µN·s. It describes the solver well. Physical consistency is a separate check.

## Can different pressures rescue the motion?

We let the contact pressures vary arbitrarily, including when they act. Units are µN·s. The required impulse after eight passes is within 0.002 of the two-pass value.

| Case | Available at most | Needed after one pass | Needed after two |
|---|---:|---:|---:|
| CPU −0.30° | 612.04 | 778.12 | 778.12 |
| CPU +0.30° | 587.38 | 813.99 | 853.22 |
| RTX −0.30° | 599.25 | 675.02 | 916.60 |
| RTX +0.30° | 584.23 | 664.79 | 905.98 |

At −0.25° this X-only test is inconclusive. The separate CPU test using travel and rotation first excludes the earlier load estimate at the eighth position update, before the velocity pass. Retaining one final impulse or adjusting how fast an opening gap unloads would miss this case.

## Where the forecast failed

We expected extra passes to leave a larger gap by the end of 146. **Five of six gaps shrank.** The only increase was 0.014 µm on RTX at −0.25°. The largest decrease was 1.412 µm on RTX at +0.30°. CPU +0.30° illustrates the compensation. The returning jaw gains 588.26 µN·s in the changed piece, then loses 570.89 relative to control in the next. Every case had both jaws pushing and both reconstructed gaps negative by the end of 147.

All launches passed the impact, peak energy, overlap change, later support, load, travel, release timing and free-pulse screens. The capture screen flags three one-pass runs and clears in both alternatives because the original double push disappears. That does not prove better capture. Peak overlap reached 1.173 µm, up to 0.210 µm above control. Load opposition was 179.997–180.029 mN·s. Alignment remains sensitive. At +0.30° on RTX final pitch moved from −0.000860° at one pass to +0.011234° at two and +0.000010° at eight. No setting is recommended as a repair.

The CPU plate lost kinetic energy on every measured velocity pass. Total plate and jaw kinetic energy decreased overall, with tiny increases in five individual passes linked to biased friction corrections. In the +0.30° example the first two passes remove 8.53 and 3.14 µJ. The missing earlier support is detectable even during energy loss.

## Included tables

[drive.csv](drive.csv) · [exit.csv](exit.csv) · [metrics.csv](metrics.csv) · [metrics_windows.csv](metrics_windows.csv) · [passes.csv](passes.csv) · [prefix.csv](prefix.csv) · [recovery.csv](recovery.csv) · [work.csv](work.csv)

Assisted by Codex
