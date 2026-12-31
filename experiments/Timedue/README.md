# TIMEDUE577 · A correct hit can still leave a negative stored gap

[Experiment index](../README.md) · Historical simulation notes · Timedue

**With 16 velocity iterations, changing just the due face's gap calculation cleared all three error screens across 150 passive two-call trials.** It also deepened 48 second-call overlaps relative to the matched control. The overlap and the amount of momentum delivered in the wrong call can be separated experimentally. This is a measurement on a diagnostic CPU build. It is not a proposed general engine fix.

## Matched native runs

All six serial processes used the same checked host, retained CPU libraries and ROT V5 GPU. We verified 504 manifested files, 5,400 state records and 501,120 CPU packets. Replaying each PRE through the contact formulas matched all 250,560 POST updates. The eight-iteration baseline reproduced the filtered earlier LASTGAP trace and states byte for byte. At the same iteration count every RTX state and every deferred CPU history was unchanged. Those forecasts preceded the measurements.

Each triple counts histories exceeding 0.01 mm/s in relative face speed, 0.1 µN·s in impulse or 0.1 µN·s in impulse weighted by remaining call time. We use the worse face for each quantity. The weighted value is reconstructed from changes in each impulse accumulator with weight max(0, 1 − visit/64). Its independent equivalent is the average of the first 64 accumulator values. The reference uses the continuous impact time. The position-derived estimates in due-calls.csv include subsequent pose rounding. Use moments.csv for the individual measured impulses and timing errors.

| CPU mode | First speed / impulse / timing | Second speed / impulse / timing | Worst first impulse error µN·s | Deeper on second call vs matched base | Positive second kinetic changes |
|---|---:|---:|---:|---:|---:|
| base8 | 48 / 72 / 12 | 0 / 72 / 72 | 22.58339 | 0 | 0 |
| accurate8 | 18 / 48 / 0 | 0 / 48 / 48 | 1.30973 | 36 | 0 |
| base16 | 30 / 30 / 12 | 0 / 30 / 30 | 22.49417 | 0 | 12 |
| gap16 | 0 / 0 / 0 | 0 / 0 / 0 | 0.02505 | 48 | 42 |
| neutral16 | 0 / 0 / 12 | 0 / 0 / 0 | 0.00427 | 18 | 18 |
| accurate16 | 0 / 0 / 0 | 0 / 0 / 0 | 0.00433 | 48 | 18 |

The frozen forecast classified speed, impulse and timing correctly on every CPU call. Peak differences between predicted and measured impulse and timing were below 0.00056 and 0.00016 µN·s. Actual overlap depths and energy did differ. In all six modes, all 90 due impacts were loaded in the first call and all 60 deferred impacts in the next. This alone misses load transfer between calls. In base16, 30 histories still received over 0.1 µN·s on the second call after their only ideal impact in the first. Even there, the largest two-call impulse error was only 0.000176 µN·s.

With the ordinary gap, 60 due histories first received impulse on position visit 63 and 30 on velocity visit 64. With the widened gap all 90 first received it on visit 64. Very small nonzero timing errors remain. Neutralising velocity bias alone leaves the 12 position-stage timing failures. With the widened gap it further trims the worst impulse error. More iterations alone leave the bias in place.

## Where the stored overlap appears

The closing side has 50 overlaps at the first endpoint and 90 at the second in every CPU mode. We reconstructed successive rounding operations, using actual accumulated jaw and plate motion from the packets. For a jaw with side sign s, the stored coordinate is binary32(q₀ − jaw motion) and its world centre is binary32(sR − q₁). We verified both against the reported state whenever the jaw motion was present. The increments in pose.csv separate the joint store, conversion to a centre, and plate world travel. This is an algebraic replay of the observed stores. It does not require a new trace.

* For the 90 tracked first-call impacts, integrated motion leaves zero negative gaps. Storing the joint coordinate creates 30. The next two conversions leave their signs unchanged. For 20 of the 60 deferred histories the final gap is also negative. Their omitted jaw has no motion packet, so we cannot assign that change to an individual store.
* In all 150 second calls, the same 50 gaps remain negative after integrating motion. Joint storage introduces 40 additional overlaps. Converting the joint to a centre clears ten and creates ten others. Plate world travel changes no signs. The unchanged count of 90 therefore hides changed identities.
* In gap16 case 0, the first-call integrated clearance is +0.0000462 nm. Joint storage contributes −0.2160903 nm and the plate contributes −0.0000120 nm. The stored clearance is −0.2160561 nm. This is a computed surface gap, not an observed material penetration.

The largest second-call deepening for gap16 was 0.026788 nm. The largest positive kinetic change was 0.000000743 µJ, less than 0.75 pJ. Every full two-call history lost energy. The maximum single-call plate momentum residual and inferred uncommanded jaw impulse stayed below 0.001 µN·s. Neither rounding nor the small gains have been accepted as harmless.

## Scope and replay

These are axial, passive, no-friction and no-restitution deadline cases. RTX was the unmodified same-iteration control. At both iteration counts its control applied early impulse in all 60 future cases, and 40 had no closing impulse at the subsequent expected event. No candidate was tested on the GPU solver. The fixture has no motor load, off-axis attitude or sustained grip. The next test should carry motion relative to a consistent geometric origin from integration through preparation of the following contact, check the load and work, and preserve absolute world poses for comparison.

## Included tables

The original analysis also used `due-calls.csv`, `moments.csv`, `pose.csv`. Those tables are omitted from this selection.

[due-ratings.csv](due-ratings.csv) · [due-summary.csv](due-summary.csv) · [moment-summary.csv](moment-summary.csv) · [pose-summary.csv](pose-summary.csv) · [reference.csv](reference.csv)

Assisted by Codex
