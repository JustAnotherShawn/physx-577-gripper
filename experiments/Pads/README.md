# When should the plate rotate?

[Experiment index](../README.md) · Historical simulation notes · Pads

**A small side load really can turn the plate in the two-point model.** For the specified grip the threshold is 0.020408 N. In the RTX 3090 trial the angular velocity could point the other way even with the correct geometry. With no external load at all, the model predicts rest and the GPU reported −0.001186 rad/s after the first 62.5 µs.

These are end velocities. The 24 GPU trials at 62.5 µs all retained zero reported yaw. A nonzero rate can affect the next call even when the plate has not visibly rotated.

## Independent mechanical check

The 10 mm plate has mass 1.24 kg. Both pads touch 120 mm above its centre of mass. A single motor closes two linked fingers. At rest they squeeze with 1 N per side. The coefficient of friction is 0.5 and the plate carries a downward 0.5 N load at its centre. X is the additional horizontal force to the right.

For sticking, horizontal balance gives left and right normal loads 1 − X/2 and 1 + X/2 in newtons. Vertical and angular balance require friction forces of 0.25 + 12X and 0.25 − 12X. The left contact reaches its friction limit at X = 1/49 N. At +0.030 N it slips downward, the right sticks, and the plate starts pivoting counterclockwise. The predicted angular velocity is +2.655 µrad/s.

The manual calculation independently agrees with the coupled model. We also checked the closed form against 600 randomized simultaneous solutions. The threshold depends on the geometry. A distributed contact patch can carry a moment in other ways.

## Measured angular velocity after one interval

Values below are µrad/s. Both solver orders use a motor on the left and no gravity. The load is applied directly at the centre.

| Applied force | Coupled model | GPU default | GPU contacts last |
|---|---:|---:|---:|
| No external load | 0 | −1185.71 | −1046.42 |
| Downward load plus +0.030 N across | +2.655 | −1209.35 | −1061.53 |
| Downward load plus −0.030 N across | −2.655 | −1213.07 | −1065.11 |

Every one of the 24 single-interval cases on each backend ended with negative angular velocity. Reversing the load leaves the actuator in place. The mechanically mirrored test must also swap the actuator.

## How the unwanted motion develops

In the default unloaded case, the reconstructed motor step moves one finger inward about 0.248 µm before the next contact calculation. The next normal impulses are about 99.03 and 5.77 µN·s. The difference acts 120 mm above the centre. Friction and the other constraints do not restore the balance in that call.

A reconstruction using left pad first on GPU reproduced all 72 GPU angular velocities within 0.024 µrad/s. Right pad first fit the CPU results within 1.09 µrad/s. This comparison used the measured initial separations. The sequence is inferred from the motion. The raw impulses and end rates are measured.

The two pads each reported one normal contact and one friction anchor. Plate momentum and moment balances closed to within 8.1 × 10⁻¹⁰ N·s and 2.2 × 10⁻¹¹ N·m·s across the 144 post-call states. An internally consistent impulse can still be wrong for the physical grip. The longer 4 ms trials include both ways of scheduling the external load. The single-interval threshold calculation alone cannot validate the longer trajectories.

## Included tables

[balance.csv](balance.csv) · [mirror.csv](mirror.csv) · [pad_replay.csv](pad_replay.csv) · [pads-reference.csv](pads-reference.csv) · [unloaded.csv](unloaded.csv)

Assisted by Codex
