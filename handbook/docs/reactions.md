# Same position, opposite change in momentum

Take two pictures of the gripper 5 µs apart. Every plate and jaw finishes in exactly the same recorded pose across nine trials. Could the plate have gained forward momentum in one trial and lost it in another? The [matched runs](../guides/PhysX-577-Recovery-and-Reactions.md) show both outcomes.

The clock here starts from a saved state just before frame 137, after the stock geometry failure. We reach 835 µs using V5 and change only the requested velocity passes for the next step. The plate starts at +0.547866 m/s. Every centre-of-mass displacement along X is +3.497097 µm. All 21 endpoint position and orientation words match.

| GPU-counted velocity passes | Final X velocity (m/s) | Change in X momentum (N·s) | Final spin (rad/s) |
|---:|---:|---:|---:|
| 1 | +0.807104 | +0.321456 | 38.054 |
| 8 | +0.610477 | +0.077638 | 36.200 |
| 64 | +0.307443 | −0.298124 | 24.560 |

The plate continues forward in each run. The displacement divided by elapsed time gives a mean of +0.699419 m/s. To recover the net X impulse we need the velocity change and mass. To apportion that impulse we also need the solver records. The change in momentum first switches sign between the requests for 8 and 16. Only the counts listed above have instrumented confirmation. [All nine requests](../tests/passes.csv) include an unchanged control.

## Follow the second push

1. **Travel.** The position passes accumulate motion. Later velocity passes can change the outgoing momentum after the pose has been accumulated. The [left jaw](../guides/PhysX-577-Recovery-and-Reactions.md) travels −0.611 µm and leaves with a velocity of +0.123 m/s.
2. **Normal impulse.** At [left point 0](../guides/PhysX-577-Recovery-and-Reactions.md) the surfaces are separating at 1.452 m/s, with 760.531 µm of overlap. The recovery target is 3 m/s. The first pass adds 0.037873 N·s. Turning off the correction term in that frozen calculation gives zero. A live change would also change every later input.
3. **Work.** In the [unaltered control](../guides/PhysX-577-Recovery-and-Reactions.md), normal impulses add 2.595734 J to the plate and tangential impulses remove 0.197730 J in solver order. Their sum agrees with the measured gain of 2.398000 J within 5 µJ. Rotation accounts for 2.170757 J of that gain. The plate alone can exchange energy with both jaws.
4. **Joint reactions.** The [left slider](../guides/PhysX-577-Recovery-and-Reactions.md) receives about −1.5795 N·s from normal contact and −0.0318 N·s from friction. The speed limit contributes +1.4507 N·s and the mimic constraint +0.1607 N·s. Include the drive and entry terms to close the balance. Across 184 jaw steps the maximum residual along X is 8.1 × 10⁻⁹ N·s or less. The other bearing loads would require additional measurements.

## What this rules out

Endpoint positions alone cannot tell us which push occurred. A quiescent final pose can hide extra spin, a missed impact or a later return to contact. This comparison isolates a solver mechanism without establishing any wall-clock lag. Whether the correction should supply kinetic energy depends on the physical model and the work available.

This restart is separate from the [original face error](../studies/README.md) and the [tilted plate released from rest](../labs/challenge/README.md). Use the [independent mechanics](maths.md) to test assumptions and the [replay procedure](testing.md) to try a change.

Assisted by Codex
