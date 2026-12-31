# Keeping the gap across one call removes all four coasting impulses

[Experiment index](../README.md) · Historical simulation notes · Carrytest

**All 96 initial coasting and static controls stayed free of positive CPU impulse estimates in both calls.** The four residual pulses from LOCALSTEP disappeared when the second call started with the first call's signed contact gap plus measured relative travel. The largest of those four estimates had been 6.3181 µN s. The eight genuine second impacts still delivered positive impulses on the expected face.

The experiment also exposes a regression after impacts. In the 28 guarded release histories, five second calls previously reported residual load. Seven now do. The worst final reported impulse increased from 0.003323 to 0.003343 µN s, even as the largest intermediate estimate dropped from 6.963 to 2.048 µN s. These small magnitudes matter diagnostically because the physical model calls for free travel.

## What changed in the second call

Each row counts CPU histories. A positive solver estimate may subsequently be withdrawn. The final report sums impulse magnitudes. A stored overlap is any strictly negative gap computed from the returned world centres, independently of the value passed to the solver.

| Group | Count | Estimates off → carry | Reports off → carry | Stored overlaps off → carry |
|---|---:|---:|---:|---:|
| Selected steady motion | 32 | 4 → 0 | 0 → 0 | 4 → 8 |
| Single increment or static | 64 | 0 → 0 | 0 → 0 | 0 → 0 |
| Guarded releases | 28 | 11 → 12 | 5 → 7 | 12 → 12 |
| Real second hit | 8 | 8 → 8 | 8 → 8 | 4 → 5 |
| Remaining impact controls | 42 | 35 → 38 | 35 → 22 | 40 → 39 |

The extra overlaps in steady motion are in the rounded world poses. Peak overlap stayed at 0.122 nm. Worst absolute gap error fell from 1.120 to 0.461 nm or less. The callback changes the prepared separation and leaves public coordinate storage alone. The inconsistency remains relevant if other constraints or a later contact query use those poses.

The worst per-face impulse error on a genuine second impact fell from 0.01212 to 0.01193 µN s. None of the endpoint energy, momentum or travel screens failed. The stricter check on the time-weighted solver estimates still flags two guarded releases, one later hit and five other controls with carry. Eight near-ties still exceed the 0.01 mm/s speed screen and reach 2.5 mm/s error. This test actuates a single handoff in a passive axial simulation. It does not establish how to retain a gap through moving contact frames or pose edits.

## Evidence and original replay

Both host runs used the same retained checked ten-patch CPU build and unchanged ROT V5 GPU. The off run reproduced the preceding LOCALSTEP combined output and all 100,224 CPU packets byte for byte. The first CPU call and every RTX endpoint were identical between modes. All 1,392 callback values and all 100,224 CPU contact updates across the two modes passed independent replay. Carry assigned 348 separations and changed 200 numerically, 156 on the impact side of the matrix and 44 among the 96 coasting controls. All 168 manifest entries checked before archiving. No GPU solution is inferred.

## Included tables

[second-impacts.csv](second-impacts.csv) · [summary.csv](summary.csv)

Assisted by Codex
