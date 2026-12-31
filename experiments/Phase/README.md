# Moving one call boundary by half a millisecond

[Experiment index](../README.md) · Historical simulation notes · Phase

**On the RTX 3090, moving the boundary from 86.5 to 87 ms roughly quadrupled the energy lost while the plate passed through vertical.** Both schedules made two calls with a total of 64 position passes across the same 4 ms. The result repeated for the opposite starting tilt. The later boundary also exposed movement that the final contact impulses could not explain under our planar assumptions.

The 10 mm plate started seated between the fingers at +0.25° or −0.25°. Gravity was off. A 0.10 N load acted upwards through its centre of mass. The linked fingers used a drive stiffness of 400 N/m, damping of 80 N·s/m and force limit of 100 N. Every run used the V5 build with the small-angle rotation change. We verified all eight histories against the corresponding unsplit ARC control through 84 ms, including the binary state records. The two controls came from the earlier host. The eight new runs used one executable and the same scene, GPU library and runtime files.

## Measurements

Each pair lists the positive tilt first. Energy loss includes plate and finger motion, the drive spring and work by the applied load. Spin is the magnitude of angular velocity around Y. Overlap uses the sharp boxes reconstructed from the cooked vertices at each measured pose.

| Boundary | Position passes | Loss 84–88 ms, µJ | Spin at 88 ms, rad/s | Loss 84–92 ms, µJ | Overlap at 88 ms, µm |
|---|---|---|---|---|---|
| None | 64 | 20.93 / 21.03 | .08578 / .08389 | 24.34 / 24.76 | .554 / .419 |
| 86.000 ms | 32 + 32 | 6.66 / 6.93 | .09593 / .09471 | 10.71 / 11.03 | .265 / .246 |
| 86.500 ms | 40 + 24 | 4.14 / 4.14 | .09609 / .09614 | 8.07 / 8.09 | .410 / .430 |
| 86.625 ms | 42 + 22 | 5.51 / 5.12 | .09510 / .09491 | 9.56 / 9.23 | .441 / .423 |
| 87.000 ms | 48 + 16 | 17.81 / 16.48 | .08764 / .08882 | 21.74 / 20.79 | .347 / .293 |

All four predeclared tests at 86.500 and 86.625 ms met both targets, a loss of 0–12 µJ and spin of 0.090–0.105 rad/s. No individual call gained net energy in this window. The plate itself lost 0.268 / 0.009 µJ of kinetic energy with the 86.500 ms boundary and 14.194 / 12.996 µJ with the 87 ms boundary. Changing the spring measurement from driven finger travel to half the jaw spacing shifts the reported loss by less than 0.5 µJ. It cannot account for the difference.

At 86.500 ms the plate still had its original tilt sign in both runs, yet the opposite edges already reported 0.329 / 0.252 mN·s of normal impulse. At 86.625 ms both tilts had crossed. By 87 ms in the late split the plate was already tilted the other way and one side overlapped by 1.081 / 0.972 µm. All eight split tests still overlapped by 0.71–0.76 µm after a further ordinary 4 ms call. The 86.500 ms case has the smallest measured loss here. The 86 ms case has smaller overlap at 88 ms.

## What the final pressure misses

In the 84–87 ms call, the original pair of supporting edges reported 0.704 / 1.025 mN·s. The new pair reported 4.941 / 4.649 mN·s. The velocity change fits the torque range of those impulses. The distance travelled during the call does not.

Subtract free drift from the measured change in angle and horizontal position. Multiply the angular remainder by the plate inertia and the horizontal remainder by mass times 0.1305 m. Add them and reverse the sign for the mirrored case. This measures how long signed contact torque acted. The original edges contribute negatively, the opposite edges positively. With friction 0.5, contact normal tilt up to 0.3° and 0.2 mm lever uncertainty, the effective lever is between 17.619 and 23.382 mm in magnitude.

Give all original pressure the entire 3 ms and delay the opposite pressure to the last instant. Even this extreme only reaches −49.37 / −71.93 nN·m·s². We measured −106.15 / −112.26. Allowing another 6.16 nN·m·s² for 0.5 µrad angular error, 5 nm horizontal error and drag of 0.05/s at up to 0.15 rad/s leaves a shortfall equivalent to at least 0.722 / 0.487 mN·s of original pressure at entry. This is a conditional lower bound. It assumes unilateral impulses, Coulomb friction at the measured edges, no independent friction torque and no other lateral forces. It does not identify which internal update changed the reported pressure. The other 16 calls across this window meet the same necessary travel test.

## Independent calculation

Conditioning a rigid planar calculation on the measured angle, angular speed, vertical position and vertical velocity at 84 ms puts vertical at 86.542 / 86.581 ms. Each half-gap must open by about 0.556 µm to remove the initial overlap. The calculation also centres the mimic constraint and adjusts the horizontal velocities. These adjustments add 2.21 / 2.25 µJ relative to the actual driven coordinate, or 1.12 / 1.16 µJ relative to a centred half-gap model. The projected state has its own energy baseline.

With simultaneous perfectly inelastic impact on the opposite edges and Coulomb friction, the calculated loss is 3.71 µJ up to 88 ms, including about 0.48 µJ at impact. The upper contact sticks immediately. Spin is .09652 / .09665 rad/s at 88 ms. Calculated loss reaches 6.67 / 6.68 µJ by 92 ms. Halving the integration interval preserves the results. Retaining the original offsets on the ideal trajectory instead would let the opposite edges reach zero clearance 121–153 µs before vertical. This last estimate only checks geometry.

**The timing is consequential. A fixed split remains unsuitable as a general fix.** Changing the call duration also changes contact preparation, how the drive and bias are evaluated, and the timing of velocity passes. This test leaves the original closing impact, other loads and broader regressions open. The next diagnostic follows the individual normal impulses inside the 40- and 48-pass calls and checks the traced runs against these uninstrumented controls.

## Included tables

[overlap.csv](overlap.csv) · [phase-forecast.csv](phase-forecast.csv) · [reference.csv](reference.csv) · [schedules.csv](schedules.csv) · [segments.csv](segments.csv) · [vertical.csv](vertical.csv)

Assisted by Codex
