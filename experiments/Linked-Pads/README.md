# Does including the linkage change the pressure prediction?

[Experiment index](../README.md) · Historical simulation notes · Linked-Pads

**Yes.** The linkage materially changes how much load each pad receives. Allowing the sliders to respond independently and then imposing the linkage only after the contact solution would miss this effect. A simultaneous linked solve still puts the pressure at one corner per pad in the −0.30° case.

This is an offline calculation for the velocity stage of call 146, CPU off. The same 4 ms history, carried impulses and measured normal targets feed each calculation. A separate native test is recorded in VELCOUNT577. This calculation does not advance the trajectory or apply more drive.

| Contact model with equal and opposite slider speeds | Left impulse, µN·s | Right impulse, µN·s | Z spin, mrad/s | X spin, mrad/s |
|---|---:|---:|---:|---:|
| Frictionless | 2126.52 | 4242.03 | +27.899 | −0.058 |
| Two anchors, recorded friction targets | 2164.11 | 4196.85 | +26.986 | +0.028 |
| Two anchors, passive shear | 2113.78 | 4251.90 | +25.880 | +0.002 |
| Local disks at normal sites, passive shear | 2112.36 | 4254.28 | +26.663 | −2.238 |

The independent-slider result with recorded targets in Coupled Pads was 2489.47 and 3881.89 µN·s. With the linkage included the left pad gives up roughly 325 µN·s and the right gains roughly 315 µN·s. The fixed base takes a reaction. Comparing total plate impulse to the jaw momentum alone would overlook that reaction.

## A converged normal solution can still have impossible local shear

In each row above only L0 and R3 carry pressure. Local dry shear restricted to one pressure point cannot twist about that point's normal. The two-anchor solution using the original displacement targets still exerts 23.64 and 63.88 µN·m·s of twist at the respective loaded points. With μ = 0.5 this would need shear support at least 21.85 and 30.44 mm away, respectively, even allowing its entire friction budget. Removing only the friction displacement targets also leaves a large twist. The local-site calculation has zero twist at each loaded point and larger X spin. The two pad moments can partly cancel on the plate.

The linked ordered forecast at 512 iterations is close in pressure to the simultaneous biased solve at ±0.30°, within 1.13 µN·s at every site. For −0.25° one pressure differs by 1993 µN·s while Z spin differs by only 0.000575 mrad/s. That is a warning against inferring pressure from angular alignment. The 512-pass estimate is an extrapolation of a reduced model. No 512-iteration run was requested. The simultaneous solver changes the numerical update including the tangent metric. These endpoints need not agree.

## Included tables

[balance.csv](balance.csv) · [linked.csv](linked.csv) · [order.csv](order.csv) · [torque.csv](torque.csv)

Assisted by Codex
