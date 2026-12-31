# Two real impacts in one step

[Experiment index](../README.md) · Historical simulation notes · Two-Impacts

**The first jaw should already be opening when this step ends. In every tested CPU and RTX configuration for this example it was inside the plate.** The ideal plastic calculation keeps both impulses even though the first jaw has released. Hardware results use the checked experimental builds and an axial fixture.

A 159 g plate starts at rest between two 26.5 g jaws closing at 10 mm/s each. The left clearance is 156.25 nm and the right 312.5 nm. The left face hits at 15.625 µs. The right then closes at 5 mm/s, hitting at 46.875 µs. With both impacts inside one 62.5 µs call, the left face finishes 39.0625 nm clear. Recomputing from the recorded binary32 starting state gives 38.98 nm. The discrepancy below is much larger than this change.

| After the first call | Left gap, nm | Right gap, nm | Plate speed, mm/s | Left and right impulses, µN·s |
|---|---:|---:|---:|---:|
| Ideal | 39.06 | 0 | 1.250 | 397.50 and 198.75 |
| CPU, either creation order | −86.66 | 12.15 | 0.139 | 273.58 and 251.43 |
| RTX, left created first | −92.34 | 38.33 | 0.288 | 279.83 and 233.99 |
| RTX, right created first | −86.66 | 12.15 | 0.144 | 273.80 and 250.95 |

## Changing geometry and changing creation order

At 1.24 kg with the same clearances, the right face should first push in step 3. Both backends report a right impulse in step 0. At 159 g with the right clearance increased to 468.75 nm, the first right push again appears in step 0 instead of step 1. The reference based on the recorded entry states agrees with both nominal predictions.

At 159 g with equal clearances, ideal simultaneous impact stops the plate. Reversing only link creation changes the RTX exit speed from −0.0209 to +0.0209 mm/s. Physical arrival order has not changed. Across the full matrix reversal changed the RTX speed history in all 16 pairs and none of the CPU pairs. Mirroring the two staggered gaps without changing link order left peak speed discrepancies of 0.14946 mm/s on CPU and 0.14459 mm/s on RTX.

CPU contact visits remained right then left throughout. Replaying all 4,608 updates matched exactly. No GPU visit order was recorded. Per-call momentum residuals stayed below 0.000058 µN·s on the plate and 0.000103 µN·s on the gear. Only two per backend failed it in the first call. The test is necessary under its assumptions and cannot certify a correct result.

## Included tables

[endpoint.csv](endpoint.csv) · [endpoint_pairs.csv](endpoint_pairs.csv) · [trace-calls.csv](trace-calls.csv) · [trace-first.csv](trace-first.csv) · [trace-pairs.csv](trace-pairs.csv)

Assisted by Codex
