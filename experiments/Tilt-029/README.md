# Which jumps belong to the rigid model?

[Experiment index](../README.md) · Historical simulation notes · Tilt-029

The hand calculation and the two exact calculations agree on all three limits at zero tilt. The right pad sees no impact for small negative tilt, 44.469 µN·s at zero and 78.351 µN·s for small positive tilt. Each outcome loses energy. A jump alone cannot establish numerical instability. A different answer for a fixed, resolved nonzero tilt when the rows swap order would be stronger evidence.

All 30 numerical entries of the hand table and seven exit values at +2.34375 and −1.9 µrad agree within half the final printed unit. The independent calculations agree across 301 rational angles. In audit.csv the impulse comparisons use the hand table's mN·s after converting the corresponding µN·s columns of limits.csv.

## Two qualifications

* The 17.2 µs quoted between the second and third hits on the positive side is a limit. At finite tilt the interval is (625/4 − 200x/3) × 2401/21770 µs, with x in µrad. It vanishes at 75/32 µrad.
* The upper branch has the same eventual exit only if observed long enough. Above 1825/432 µrad, the right strike lies beyond the requested 62.5 µs sample. The rounded boundary +2.344 µrad also slightly exceeds the exact second jump at +2.34375 µrad.

These results use fixed rows and instantaneous plastic impacts. They cannot establish a real pad's contact duration or identify the cause of a particular engine trace. The original hand notes are intact. The separate 028 correction supersedes the claim that unequal gaps must give three hits.

## Included tables

[audit.csv](audit.csv) · [boundaries.csv](boundaries.csv) · [intervals.csv](intervals.csv) · [limits.csv](limits.csv)

Assisted by Codex
