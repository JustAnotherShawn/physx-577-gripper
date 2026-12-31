# RELCARRY577 · The solver takes an impulse back after moving the plate

[Experiment index](../README.md) · Historical simulation notes · Relcarry

The two-call pass did not last. On the third call the baseline produced 24 cases where **both jaws reported zero final impulse, but the plate had already moved away from its free trajectory**. Position-stage impulses were applied and then fully reversed. The velocity recovered, while the travel accumulated between those updates remained. The discrepancy appears in the packet history, integrated plate motion and independently read world positions.

## One measured sequence

In baseline ID 114, call three starts with the 1.24 kg plate and the approaching jaw at identical velocity. Relative travel retained from the original centres gives a gap of +0.000384 nm. The stored centres give −0.474415 nm. Ordinary contact preparation rounds that again to −0.931323 nm. The first requested separating speed is +0.238419 mm/s. The accumulated impulse reaches 8.44556 µN·s on position visit 2, then returns to zero before the velocity passes.

The remaining-time-weighted impulse is 0.763504 µN·s. Independently, local plate travel requires 0.765604 µN·s and its world endpoint requires 0.756018 µN·s. No timeline of compressive impulses with zero total on both faces can give this result. For this case the unexplained motion exceeds 0.038 nm. Across the affected cases it reaches 0.310 nm. This diagnostic demonstrates a mechanism in a passive axial test. It does not establish the magnitude or cause of the original off-axis gripper event.

## Matched comparison

Each row below concerns the same 90 tracked histories out of 150. Speed and total impulse errors stayed under their thresholds on all three calls. Counts for weighted impulse errors and stored overlaps follow.

| Mode | Weighted errors on calls 1 / 2 / 3 | Stored overlaps on calls 1 / 2 / 3 | Worst call 3 weighted error in µN·s |
|---|---:|---:|---:|
| Base | 0 / 0 / 24 | 30 / 54 / 42 | 0.763509 |
| World | 0 / 24 / 30 | 30 / 48 / 30 | 0.411898 |
| Carry | 0 / 0 / 0 | 30 / 54 / 66 | 1.48 × 10⁻¹⁰ |

All three forecast counts agree with the native observations. The 60 deferred controls were untouched. They contributed another 16 third-call weighted failures in every mode, so Carry still has 16 across the full 150. The unmodified RTX control matched across all three launches. Only the CPU used the intervention.

Carry avoided the large timing error on the targeted contacts while increasing public overlaps from 42 to 66 on call three. Six tracked local gaps on call two were slightly negative, no deeper than 1.36 × 10⁻¹¹ nm. The maximum positive kinetic change on that call was 0.389 pJ in Carry. All three modes therefore still require checks on pose consistency and work. Losing the carried state is an especially important follow-up.

We verified one host, identical linked libraries and GPU module, the earlier baseline through call two, 3,600 state rows and all 201,600 paired CPU updates. Maximum residuals were 0.001008 µN·s for plate momentum, 0.003948 µN·s for the plate travel check and 0.000312 µN·s for inferred drive impulse.

## Included tables

[histories.csv](histories.csv) · [reference.csv](reference.csv) · [relative-summary.csv](relative-summary.csv) · [screens.csv](screens.csv)

Assisted by Codex
