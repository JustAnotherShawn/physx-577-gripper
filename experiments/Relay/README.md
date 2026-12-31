# Two impacts in one call

[Experiment index](../README.md) · Historical simulation notes · Relay

**The CPU and RTX 3090 both produced motion that a purely compressive contact cannot explain.** In the fast halfway case, pusher A entered and left at 1 m/s, delivering zero net impulse. It travelled just 362–366 µm over 488.281 µs. Nothing in this model can speed A back up after it slows down.

## A test without rotation or a motor

Two independent pushers approach the same free target B from the left. Each of the three bodies weighs 1 kg. The numerical contact shapes for A and C can pass through one another, modelling separate axial tracks. Each can touch only B. We removed friction, gravity, damping and restitution. A starts at 1 m/s touching B, which is at rest. C starts at 2.5 m/s with a gap of 488.28125 µm in lane 7.

A and B first share their speed and move together at 0.5 m/s. Until then C cannot be involved. C catches them halfway through the interval. Its collision with B takes both to 1.5 m/s and B separates from A. The one-way contact leaves A at 0.5 m/s. The two impulses are 0.5 and 1 N·s. All three bodies together retain 2.375 J of their original 3.625 J.

| Lane 7 on the 3090 | A impulse, N·s | A travel, µm | Exit speeds A, B, C in m/s | Energy, J |
|---|---:|---:|---|---:|
| Rigid calculation | 0.5 | 244.141 | 0.5, 1.5, 1.5 | 2.375 |
| One call, A inserted first | 0 | 362.396 | 1, 1.25, 1.25 | 2.0625 |
| One call, C inserted first | 0 | 366.211 | 1, 1.25, 1.25 | 2.0625 |
| Two calls, A inserted first | 0.5 | 244.141 | 0.5, 1.5, 1.5 | 2.375 |
| Two calls, C inserted first | 0 | 366.211 | 1, 1.25, 1.25 | 2.0625 |
| Four calls, both orders | 0.5 | 244.141 | 0.5, 1.5, 1.5 | 2.375 |

The CPU gave 362.396 µm in one call for both insertion orders. It matched the rigid speeds in two and four calls. All schedules use 64 position passes in total. Each extra call also adds a velocity pass, refreshes contacts and commits state. Reversing insertion does not guarantee a particular internal constraint order.

## Two checks independent of the inelastic collision law

1. Only a backward contact force can act on A. If it exits at 1 m/s it must have travelled at least 488.281 µm. The observed shortfall is 122.070–125.885 µm. This test uses only position, velocity and time.
2. When C starts clear, A alone has to stop the initial closure with B. If the first impulse is J, the speeds immediately after that event are 1 − J and J. Avoiding penetration requires J ≥ 0.5 N·s. The contact cannot subsequently pull A forward.

All eight frozen GPU impulse predictions passed, including the slower lane 2 where the observed one-call impulse was about 0.167 N·s. With one call all 12 delayed-hit trials on each processor violated the second check. With four calls, two delayed-hit trials still violated it on the GPU. Both had the second impact at the first quarter and C inserted first. Splitting calls can move the discrepancy.

Across 120 runs, absolute momentum error stayed below 0.00000036 N·s, centre-of-mass travel error below 0.002 µm and final overlap below 0.002 µm. The contact callback sums and velocity changes agreed within 0.00000018 N·s. Every run lost energy. These checks alone would miss the impossible travel. The result is a separate diagnostic on the tested V5 build. We still need the internal trace before assigning a specific row update to this effect.

## A limitation of simply preserving impulses

The first impact needs to be retained if the second is genuinely later. If both pushers touch at the start, their constraints need to be solved together. The local [timing sweep](timing-grid.csv) also tests the gap between these cases. With C at 2.5 m/s and an initial 7.629 µm gap, the second impact arrives halfway through the first position pass. A fully converged calculation using only projected end gaps gives A 0.167 N·s instead of 0.5 N·s, even when later passes cannot cancel that correction. This result is from a separate mathematical model.

## Included tables

[bounds.csv](bounds.csv) · [history.csv](history.csv) · [outcomes.csv](outcomes.csv) · [relay-forecast.csv](relay-forecast.csv) · [timing-grid.csv](timing-grid.csv)

Assisted by Codex
