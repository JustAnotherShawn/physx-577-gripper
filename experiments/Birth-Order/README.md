# A push while the right jaw is still clear

[Experiment index](../README.md) · Historical simulation notes · Birth-Order

The plate slowed too soon in every approach. With no drive, friction, spin or gravity, the left jaw initially travels with the plate. The right gap closes at 20 mm/s. For rigid surfaces the first right hit belongs 15.625 µs into step 5. In all 64 runs the right jaw delivered 198–760 µN·s by the end of step 4. The measured right gap was still 312.98 nm and the plate had lost at least 99.35 µN·s of rightward momentum in that step. Reversing jaw creation did not cure this.

## Could a hit have come and gone inside step 4?

No, under passive ideal gearing and hard, unenergized contacts. Each jaw has mass b = 26.5 g. Write m = 2b and M for plate mass. A unit compressive impulse on the left increases the right gap rate by 1/m − 1/M. On the right the coefficient is 1/m + 1/M. Both are nonnegative for M ≥ m, so no such impulse can accelerate closing. For the lighter plate use the kinetic energy bound √(2E(1/M + 1/m)) on relative speed, by Cauchy–Schwarz. These bounds also rule out reaching the configured jaw speed limit from passive energy. Allow 50 nm less clearance at entry and 0.1 mm/s more speed on each side. Even across the whole step the minimum remaining clearance is 174.74 nm. See reach.csv. This test excludes an actual touch under the stated assumptions. A speculative solver can intentionally brake before impact.

CPU replay matched all 2,552 local updates. In all 32 histories the right row first picked up a positive impulse on velocity visit 1 of step 4, after pose integration. No GPU visit trace was recorded. The endpoint momentum residuals stayed below 0.00181 µN·s per step for the plate and 0.00014 µN·s for the geared jaws. Impulse accounting alone cannot validate the timing. Maximum later overlap reached 261.14 nm and the largest single-step kinetic energy increase was 0.0127 µJ.

## What changed with sibling creation order?

| Contact offset per shape | First left and right reports | CPU order once both present at step 4 | Changed CPU pairs | Changed RTX pairs |
|---|---|---|---:|---:|
| 300 µm | 0 and 0 | right then left | 0/8 | 8/8 |
| 1.9 µm | 0 and 3 | left then right | 0/8 | 0/8 |

All eight RTX differences started in step 4, with peak plate speed differences up to 3.738 mm/s and right gap differences up to 76.35 nm. This separates the early push shared across every case from sensitivity to link creation. Contact offset changes the search margin as well as when the second contact appears. The experiment does not isolate those effects or observe GPU row order. Results concern these checked simulation builds and this axial fixture only.

## Included tables

[endpoint.csv](endpoint.csv) · [endpoint_pairs.csv](endpoint_pairs.csv) · [reach.csv](reach.csv) · [trace-calls.csv](trace-calls.csv) · [trace-first.csv](trace-first.csv) · [trace-pairs.csv](trace-pairs.csv)

Assisted by Codex
