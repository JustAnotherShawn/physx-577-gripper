# How many times can the plate pass level in 4 ms?

[Experiment index](../README.md) · Historical simulation notes · Small-Wake

PhysX 577 simulation.

An ideal hard-contact calculation predicts **one to three passages through level during the very first loaded call** across the nine observed starts. In this model the plate can still be rotating after a perfectly plastic impact. The light jaws reverse direction as the opposite diagonal takes over. Every calculated impact retains between 99.83% and 99.84% of the incoming angular speed.

The observed CPU plate and this ideal reference disagree. At 4 ms they agree on the sign of pitch velocity in six of nine cases. At 8 ms they agree in only one. The measured centre had downward velocity at both samples in all nine cases, while the hard-contact model predicted upward velocity. These results deserve a matched-start experiment. They cannot establish which motion is physically correct for a gripper of unknown compliance.

## The first loaded call

The external force is +0.9 N along Z. Positive pitch tips the top toward positive X. Off, Preclose and Preopen describe how the preceding grip was acquired. The CPU correction rules during loading were identical. All cases started asleep with zero recorded velocities.

| Capture and initial angle | Sleeping pitch, µrad | First passage, ms | Passages by 4 ms | Ideal Y rate, µrad/s | CPU Y rate, µrad/s |
|---|---:|---:|---:|---:|---:|
| Off −0.30° | −0.590 | 0.950 | 2 | +363 | +225 |
| Off +0.30° | +0.927 | 1.192 | 2 | +898 | −263 |
| Off −0.25° | −0.927 | 1.191 | 2 | −893 | +204 |
| Preclose −0.30° | +4.721 | 2.687 | 1 | −1742 | −1234 |
| Preclose +0.30° | −7.081 | 3.296 | 1 | +3343 | +1780 |
| Preclose −0.25° | −4.805 | 2.711 | 1 | +1806 | +1249 |
| Preopen −0.30° | +1.180 | 1.344 | 2 | +1694 | −316 |
| Preopen +0.30° | −0.337 | 0.719 | 3 | +263 | +1 |
| Preopen −0.25° | −4.383 | 2.590 | 1 | +1484 | +1113 |

## What is and is not matched

The reference uses the actual reported sleeping pitch and centre height. It projects onto a planar, symmetric, just-touching configuration. It discards lateral tilt, previous contact history and the observed overlap on both sides. This requires increasing the jaw half-opening by 0.422–0.491 µm and moving the plate relative to the jaw midpoint by up to 0.033 µm horizontally. The small corrections are large compared with the wedge created by a few microradians of pitch. Predictions are conditional on that projection. No trial measured an actual robot.

## Numerical checks

The dynamics use the verified prior two-edge equations with the load set to +0.9 N. For positive pitch approaching level, the lower left site sticks and the upper right slides up. At vertical the impulse solve considers all 100 combinations of admissible normal and friction states. The old contacts separate. After reflecting X and reversing the pitch coordinate the lower left slides up and the upper right sticks. At the next turning point the rates reach zero. Static balance would exceed available friction, and the return branch is the only admissible moving branch among the eight slip and stick combinations. The same construction handles negative starting pitches by reflection.

The reference checks positive reactions, friction direction, stick margins, momentum and work through integration. It bisects each crossing and turn and compares 40 and 20 µs integration intervals. The comparisons include all event times, velocities, pitch, energy and losses. Across the nine 8 ms histories there were 25 plastic impacts. Each had a unique outgoing state. Each angular-speed ratio was independently checked against the closed expression (C − D)/(C + D), with g = (l + Z − top)/2, b = l − g, C = I + M(g² + a² + μag) and D = m b(b + μa). Here a is plate half-thickness, l is the centre-to-lower-edge distance, m is generalized jaw mass and M is plate mass. Maximum energy accounting discrepancy was below 0.000001 nJ.

## Included tables

[collisions.csv](collisions.csv) · [comparison.csv](comparison.csv) · [events.csv](events.csv)

Assisted by Codex
