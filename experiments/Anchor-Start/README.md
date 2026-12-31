# Tracking friction from the first contact

[Experiment index](../README.md) · Historical simulation notes · Anchor-Start

PhysX 577 simulation.

The CPU diagnostic passed the predeclared capture, energy, support and release checks on all three starts. Tracking actual relative displacement from the first approach reduced the post-load RMS pitch rate by **80–99%**. Peak impact energy changed by less than **0.01%**. Two starts developed larger overlap during settling, and the −0.25° case still gained measured mechanical energy after unloading. Those regressions need further investigation.

## Impact and settling

Each CPU history used 4 ms calls, 64 position iterations, one velocity iteration, and the same distributed external force setting. Off used the original starting error. Early used the two-body shared-point calculation through 249 and reverted at 250. Whole used it for all 500 calls. The first friction preparation happened at 128, 128 and 129. Those speculative contacts preceded the first positive normal impulses.

| Initial pitch | First positive left / right | Peak plate kinetic energy off → whole, µJ | Peak overlap through 249 off → whole, µm | First sleep off → whole |
|---|---|---|---|---|
| −0.30° | 144 / 136 | 114.053 → 114.059 | 1.437 → 0.857 | 230 → 230 |
| +0.30° | 136 / 144 | 113.913 → 113.911 | 1.123 → 1.613 | 244 → 230 |
| −0.25° | 144 / 137 | 108.849 → 108.839 | 1.070 → 1.236 | 228 → 228 |

All jaws first supported the plate on the same calls as off, both sides together at 146. Neither side dropped out while awake after capture through 249. Peak kinetic energy occurred on 140, 140 and 141 respectively in every mode. On 120–159 the largest change in peak overlap was under 0.012 µm. The larger differences in the table arose later as the plate rocked through level. All met the 1 µm allowance for **additional** overlap.

At +0.30°, whole crossed level between 172 and 173 from −155.35 to +17.28 µrad. Overlap changed from 0.584 to 1.613 and back to 0.694 µm at 174. On 173 off was still at −4.38 µrad with 0.385 µm overlap. The entering states already differed so this comparison cannot isolate a faulty impulse. The −0.25° peak also moved to a later call, 184. The three peak overlap changes have different signs. A single favourable orientation would miss this.

## Load and release

The 0.9 N pulse acts on 250–299. The jaws remain closed without the pulse through 309, opening on 310. Rates below are RMS Y angular speeds on 300–309 in µrad/s. Signed pitch at 499 is in degrees.

| Start | Off | Early | Whole | Pitch off → whole |
|---|---:|---:|---:|---|
| −0.30° | 362.63 | 273.23 | 29.07 | −0.002526 → −0.000845 |
| +0.30° | 341.66 | 248.18 | 3.69 | −0.008583 → −0.000005 |
| −0.25° | 139.50 | 194.03 | 28.28 | −0.001792 → −0.000024 |

Early and whole had identical measured histories through 249 with identical incoming operands, contact geometry and sites at 250. Early alone made the final −0.30° pitch worse at +0.011219°. For whole, RMS during the loaded interval changed from 49.79 to 50.48, 255.71 to 66.09 and 38.46 to 50.10 µrad/s respectively. The gain after unloading does not extend uniformly to loading.

At +0.30° the plate entered 250 at +0.927 µrad in both switched runs, compared with −4.130 µrad off. In whole the two right anchors entering 300 dated from 253 and had 1.010 and 0.676 nm of vertical separation. In the previous ANCHORTRAVEL load experiment, which began tracking only at 250, they dated from 250 and had 21.251 and 20.898 nm. Different histories prevent a direct causal inference. A separate experiment varies only that vertical component on call 300 with identical preceding states.

Both pads carried the plate throughout 250–309. Whole opposed 180.014–180.020 mN·s against the nominal 180 mN·s. Maximum absolute reconstructed centre travel from 249 through 309 stayed below 0.010 µm in whole. The largest measured per-call Z momentum residual during this window was below 0.00046 µN·s for whole. All normal support ended after 309. All free pulses passed. The held overlap in whole peaked at 0.6522 µm or less.

On 300–309, measured plate and jaw kinetic energy plus nominal drive spring energy fell by 0.134 and 1.089 nJ on the first two whole starts, then **rose by 3.644 nJ** on −0.25°. The corresponding off gains were 10.515, 3.941 and 21.852 nJ. This balance omits contact storage and cannot establish passivity. During settling some mechanical energy also leaves at sleep. Earlier sleep alone does not prove better dynamics.

## Evidence and limits

The original seven ANCHORREAD static libraries and checked ROT V5 GPU module were verified. Off reproduced the original baseline byte for byte and all nine GPU histories were unchanged. The diagnostic operated only on CPU. All 1,970 off and 1,914 early and whole preparation records per respective mode were checked with no unresolved matches or missed awake reports. In whole, 1,900 starting vectors changed, with 114 of 120 sites retained on 300–309. The test driver needs extra memory and assumes this scene's two-site patches. These results do not validate a general engine change.

## Included tables

[anchorstart_cases.csv](anchorstart_cases.csv) · [anchorstart_predictions.csv](anchorstart_predictions.csv) · [anchorstart_windows.csv](anchorstart_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
