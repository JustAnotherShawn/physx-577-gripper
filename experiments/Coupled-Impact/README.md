# The angular bias followed the motor

[Experiment index](../README.md) · Historical simulation notes · Coupled-Impact

Moving the drive to the opposite finger reversed the sign of **all 24 single-pass GPU angular velocities**. Both orientations used the same mirrored mechanism, stiffness, damping, physical squeeze and load. The plate still had zero reported yaw at the end of each 62.5 µs test. The difference was in the angular velocity carried forward.

| Default order, angular velocity in µrad/s | Drive on left | Drive on right | Simultaneous mechanics |
|---|---:|---:|---:|
| No external load | −1,185.71 | +1,260.87 | 0 |
| Down 0.5 N, right 0.03 N | −1,209.35 | +1,288.29 | +2.655 |
| Down 0.5 N, left 0.03 N | −1,213.07 | +1,285.56 | −2.655 |

The model of the current solver predicted all 648 measured GPU velocity and impulse components within 0.0000002 in their SI units. Simply reversing the original motion left angular errors up to 76.21 µrad/s. The order of the contact calculations also matters. The left and right cases agreed in all 144 starting observations. These are two point contacts. The full gripper has a different contact patch.

## A fresh start reproduced the kick

A separate test created new actors at the measured positions and velocities after a previous impact. There was no inherited contact cache or motor. The original closing speed of 0.032446 m/s rose to 0.090968 m/s, and the fingers gained 191.397 µJ with zero reported net pad impulses. The object kept its velocity. Both endpoints matched the original control.

All 384 GPU checks passed the predictions of the current algorithm. In the default order, the gain appeared between 132 and 133 µm starting overlap. Processing contacts last moved that boundary to 94–95 µm. With 157.32 µm overlap, increasing the speed cap from 0.144 to 0.145 m/s effectively removed the gain in default order. With contacts last the latter cap produced the largest gain measured, 290.99 µJ. Changing the limit is unreliable as a remedy.

One additional control started 20 µm clear on the right and moved away. The opposite surface started 780 µm away, beyond the 600 µm contact range. Straight-line motion gives a real encounter at 3.952607 ms. PhysX reported no left contact in either order and ended 9.35 µm inside that surface. We need to catch a real hit even in the final 47 µs.

## Testing a correction separately

It matched the analytical target in both pad orders for 24 grip and 240 signed impact rows, including repeated controls. It retained genuine slip while eliminating the unforced spin. Momentum, energy, release, saturation and load checks passed.

We also tested when to apply the reaction. Using the final gap alone gave the wrong exit speed in 288 of 504 straight-line cases. Splitting free flight at the instant of impact matched all 504, including exact boundary hits. The missed encounter above was checked separately.

This is a Mac reference for testing proposed corrections. It does not change PhysX. Driven motion through a changing contact surface, 3D friction and recovery of pre-existing overlap remain open.

[Actuator swap](reflect_scores.csv) · [Cold start](comparison.csv) · [Free motion check](coast.csv) · [Coupled solver](model.csv) · [Impact timing](timing.csv)

## Included tables

[coast.csv](coast.csv) · [comparison.csv](comparison.csv) · [model.csv](model.csv) · [reflect_scores.csv](reflect_scores.csv) · [timing.csv](timing.csv)

Assisted by Codex
