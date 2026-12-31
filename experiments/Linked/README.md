# The opening impulse in a driven grip

[Experiment index](../README.md) · Historical simulation notes · Linked

**The first impact matters, but resolving it alone made 40 of the 52 long-step results worse.** We tested the same mirror-linked fingers and drive as the centreline controls. On the RTX 3090, the biggest improvement came at 62.5 µs with 64 position passes. The 4 ms run exposed a regression that a check on penetration alone would have missed.

## One controlled change

The 26.5 g fingers arrive at 25 mm/s on opposite sides of a 1.24 kg object. A motor closes the grip through a mirror linkage. Before advancing time, the host calculates the plastic impact of whichever fingers actually touch. Both fingers contribute to the effective moving mass even if only one touches. The motor is force limited and has no time to supply an impulse during this calculation.

With one contact the closing speed falls to 1.025 mm/s and the object acquires the same speed toward the open side. With two contacts the object stays at rest. We record the opening impulses separately and include them in the totals. The same engine then advances the driven mechanism. This is a host experiment on separate idealised contacts.

## RTX 3090 results

Each entry below is the median of 52 trials on V5 covering 13 initial geometries, two drive distributions and both solver orders. Speed error is the largest absolute discrepancy across the object and both finger speeds relative to a time-resolved rigid calculation. We reconstruct gaps from the joint travel and object motion.

| Call and position passes | Speed error before → after, µm/s | Median penetration before → after, nm | Speed error increased |
|---|---:|---:|---:|
| 1 µs, 1 | 5,745 → 16.96 | 0.53 → 0 | 0 / 52 |
| 62.5 µs, 1 | 912.8 → 962.6 | 92.0 → 5.05 | 25 / 52 |
| 62.5 µs, 64 | 867.9 → 5.14 | 0.122 → below 0.001 | 6 / 52 |
| 4 ms, 64 | 401.1 → 457.4 | 242.2 → 154.3 | 40 / 52 |

At 4 ms, 48 of 52 trials reduced penetration, yet the largest speed discrepancy rose from 697 to 909 µm/s. The worst mismatch between the two fingers’ linked speeds rose from 271 to 866 µm/s. The additional ENDPOINT guard changed eight projected 1 µs runs and four projected 62.5 µs single-pass runs. Neither 64-pass schedule changed.

All 416 GPU predictions matched the engine’s three speeds and two engine-only impulses within 0.000001 in SI units. The audit checked 2,496 new records, 1,664 prior control records, 66 returned file hashes and both live GPU library identities. The maximum plate momentum residual across all controls and variants was below 0.00000000076 N·s. Accurately predicting the solver still leaves a discrepancy with the mechanical model.

## Following subsequent collisions

A separate calculation splits a time interval whenever the next finger actually arrives. It solves the joint and contact together at that instant, then updates the drive over the time remaining. For a force evaluated at the midpoint we can eliminate the final velocity and solve a quadratic for the arrival time. Every segment checks momentum and the work of the applied drive. The midpoint method also checks the spring energy, impact loss and damping loss together.

At 4 ms with 64 scheduled intervals, the maximum speed error over 13 geometries fell from 11.03 µm/s with a force sampled at the start of each segment to 0.636 µm/s with midpoint sampling. The largest object displacement discrepancy was 0.275 nm. Both methods agreed with the reference on impact counts at this resolution. They can do extra work at impacts. These are local calculations using the same rigid assumptions as the reference. They do not demonstrate GPU performance or validate the full three-dimensional gripper.

## Included tables

[checks.csv](checks.csv) · [slices.csv](slices.csv) · [summary.csv](summary.csv)

Assisted by Codex
