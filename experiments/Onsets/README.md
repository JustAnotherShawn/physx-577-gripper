# Automatic contact selection recovers the release in the reduced model

[Experiment index](../README.md) · Historical simulation notes · Onsets

In 28 resolved two-impact cases with an object heavier than the jaws, every native CPU and RTX trajectory exceeded the 0.01 mm/s speed error screen. The Mac model selected all 28 from the prepared geometry and masses. Changing only the lower impulse bound removed 14 failures. Also changing the confirmed second face's velocity target removed the remaining 14. The worst speed error over those cases fell from 2.720 to 0.00124 mm/s in the model. The worst gap error fell from 96.974 to 1.960 nm.

This is an offline result. The CPU and RTX runs tested the unchanged engine. The first-call Mac control reproduced all 78 CPU endpoint impulse pairs within 0.00149 µN s and speeds within 0.000029 mm/s. All 22,464 recorded CPU updates matched local replay, and all 74 manifest entries passed verification. The previous passive control matched six endpoints and 576 CPU packets. The first-call prepared gaps matched the predictions on CPU, including loss of the sign of the smallest offsets.

Fourteen speed failures remain in the 30 unresolved or single-hit cases in the unmodified Mac model. Both the loss of geometric information near a tie and the individual overlap regressions below block a general fix.

## Can we choose the correction without knowing the answer?

Yes, in the passive two-impact fixture when the prepared geometry resolves impact order. The predictor reads the initial clearances, approach speed and masses. From those values it estimates the transition tick and protects the first collision's calculated impulse. During the velocity passes, the already struck second face targets zero normal speed. No measured impulse or reference trajectory enters the predictor.

Among 78 distinct inputs, the uncertainty test identifies 48 ordered double impacts and 12 single impacts. It declines to choose in 18 cases. The three central offsets at each mass have different initial geometry, yet the same prepared gaps. A general solution needs better geometric information or a physical model for nearly simultaneous hits.

## What broke

The equal-mass control should stop. Applying the new rule there increased the largest gap error in the two-order model from 0.452 to 3.273 nm. The narrower guard therefore requires the object to outweigh the combined jaws. It affects 28 of the 78 geometries. This extra condition was chosen after reviewing the first model sweep.

The follow-up stress test covers 518 combinations of mass, offset and order. The guard acts in 266. Within this subset the worst absolute face speed error fell from 4.392 to 0.00264 mm/s and worst impulse error from 403.66 to 0.120 µN s. No active case got worse on either of those measures. No net energy gain occurred. These statements apply to the reduced model.

**Position remains a regression risk.** The worst gap error fell from 96.894 to 4.467 nm, but 26 individual cases got worse by more than 0.000001 nm, including ten by over 1 nm. Penetration increased in 107 cases by more than 0.000001 nm, including 62 by over 0.1 nm. Accumulating local travel separately reduced peak overlap from 2.409 to 1.471 nm, but increased peak speed error to 0.00426 mm/s. Neither change is ready to recommend as a patch.

## Included tables

[certificate.csv](certificate.csv) · [compared.csv](compared.csv) · [predicted.csv](predicted.csv)

Assisted by Codex
