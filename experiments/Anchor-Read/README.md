# A fresh friction anchor starts with a measurable error

[Experiment index](../README.md) · Historical simulation notes · Anchor-Read

All four friction sites on the +0.30° CPU start were new on call 300. Each pair of stored local points came from one common world point. Before the solver moved anything on that call, the two reconstructed positions already disagreed. **The four original error vectors matched our predictions bit for bit**, including the different signs and zero components. The local positions, rotated arms, tangent vectors and contact indices also matched.

The tangent offsets were 7.45–17.57 nm. At the measured scale near 16,000 per second they contribute initial speed terms of 119–281 µm/s before weighting and clamping. Removing only new-site mismatch changed the first outgoing pitch rate from −109.82 to −16.89 µrad/s. The same incoming surface, pose and command produced different friction and normal impulses.

## How long the effect lasts

| CPU start | Original RMS rate | Widen sums | Widen sums and rotations | Clear new sites only |
|---|---:|---:|---:|---:|
| −0.30° | 362.63 | 219.72 | 63.46 | 331.58 |
| +0.30° | 341.66 | 268.48 | 65.31 | 311.14 |
| −0.25° | 139.50 | 91.05 | 56.38 | 195.09 |

These are RMS pitch rates in µrad/s over the ten unloaded calls before opening, 300–309. The new-site intervention **missed** its target of 170.83 µrad/s at +0.30°. Final pitch passed at +0.002594°, but the −0.25° start worsened from −0.001792° to +0.005153°. Widening sums and rotation helped all three rates. On −0.30° the measured mechanical gain still increased from 10.5 to 21.4 nJ. Lower spin alone is insufficient.

## The remaining uncertainty

The trace verified all seven predicted jaw-pair carry events at +0.30° on 299–309. Across the three original CPU histories, 74 of 132 sites were newly chosen in this window. All 74 had nonzero tangential mismatch. The other 58 kept both local coordinate sets. The original projection measures a mixture of real relative movement and representation error.

The offline transport.csv follows the same initial point with each body using normalized rotations in double precision. The seed is reconstructed from the jaw. This assumes two-site histories and the recorded mass poses. The table separates transported displacement, the remaining mismatch of the rounded sites with normalized rotations, use of the unnormalized rotation polynomial, binary32 rotation and final addition. Signed projections add, their magnitudes do not. For the original 58 carried sites the RMS transported offset was 7.24 nm and the RMS difference between the solver vector and transport was 16.12 nm. The next test passes that transported displacement to the solver.

Four launches shared one checked executable. The off log reproduced the original reference exactly, including the early impacts. GPU histories were unchanged. All three CPU interventions matched the original through 299 and all incoming operands on 300. All 7,880 probe records were checked. The off run completed before a missing variable interrupted the PC trace summary. The recorder was corrected and the existing trace checked without repeating the run. Every CPU hold retained support, Z excursion below 0.785 µm and overlap below 0.657 µm. All free pulses passed.

## Included tables

The original analysis also used `transport.csv`. That table is omitted from this selection.

[anchorread_cases.csv](anchorread_cases.csv) · [anchorread_predictions.csv](anchorread_predictions.csv) · [anchorread_windows.csv](anchorread_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [origin-match.csv](origin-match.csv) · [prediction.csv](prediction.csv) · [trace-groups.csv](trace-groups.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
