# Threshold for the second impact on a tilted plate

[Experiment index](../README.md) · Historical simulation notes · Tilt-028

## An unloaded point can remain touching

Both left gaps become strictly positive only for **|b| < 1/15 m**. At exact equality the right point supplies the whole second impulse. Both left increments are zero, yet one left rate and gap remain exactly zero. For b = +1/15 m that point is L−. L+ opens to 37.006579 nm. The roles reverse for negative b. Its statement that both points open at equality goes too far.

Use the exact threshold for the test. The displayed 66.667 mm is slightly above it. At that lever a second left impulse is already required.

## Unequal initial gaps can still give just two impacts

Keep b = +0.12 m and every other input from the question except the L+ clearance. Increase it from 156.25 to 218.75 nm, still less than the right clearance of 312.5 nm. The resulting three gaps are all different.

1. L− hits at 15.625 µs. Its 324.489796 µN s impulse leaves L+ closing at 3.673469 mm/s across 62.5 nm. The right closes at 13.265306 mm/s across 156.25 nm.
2. The right arrives first among those remaining, at 27.403846 µs. L+ still has 250/13 nm clearance. The additional impulses are 38.523903 µN s on L− and 117.979452 µN s on the right.
3. L+ now opens at 90/73 mm/s. The other two rates are zero. L+ has 62.5 nm clearance at the sample. It cannot hit later during this free motion with the same fixed rows.

Thus distinct initial arrival estimates do not guarantee three impacts. The first collision changes the later approach speeds. The exact replay in unequal.csv includes the mirrored case.

## Scope and replay

Uniqueness here uses the specified plastic mass-metric projection with complementarity. Nonnegative impulses and nonpenetration alone would also permit an excessive impulse that made the striking point rebound.

## Included tables

[audit.csv](audit.csv) · [corners.csv](corners.csv) · [retro.csv](retro.csv) · [unequal.csv](unequal.csv)

Assisted by Codex
