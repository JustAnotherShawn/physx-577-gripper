# Looking farther ahead caught a missed collision and created an early push

[Experiment index](../README.md) · Historical simulation notes · Reach

We doubled the distance at which PhysX considers a possible contact, keeping the physical surfaces fixed. The same adjustment helped a heavy impact and braked a lighter case before contact. In the lighter case, correcting the early braking exposed an energy gain in the fingers.

## What the GPU measured

Each shape’s contact offset went from 0.3 mm to 0.6 mm. The combined range grew from 0.6 to 1.2 mm. Both rest offsets stayed zero. The changes below use the default solver order. A negative gap means penetration.

| Measured outcome | V5, original range | V5, wider range | ENDPOINT, wider range |
|---|---:|---:|---:|
| 2.48 kg, 64 passes, left gap after call 2 | −446.24 µm | −22.02 µm | −22.02 µm |
| 2.48 kg, 32 passes, left gap after call 3 | −252.80 µm | −56.05 µm | −56.05 µm |
| 1.24 kg, 32 passes, left gap after call 2 | +27.07 µm | +27.07 µm | +27.07 µm |
| Left impulse in that lighter case | 0 | 1.0194 mN·s | 0 |
| Kinetic energy change over that lighter call | +191.40 µJ | −59.21 µJ | +191.40 µJ |

The heavy case at 64 passes began call 2 with 701 µm clear on the left. The original range excluded that contact for the entire call. The wider range admitted it and reduced penetration by about 95%. The frictionless sphere still passed through the surface by 22 µm. At 32 passes, the separate 32.57 mJ gain on call 2 was unchanged.

In the lighter case, ENDPOINT stops an unloaded, still-separated contact starting a push in the final velocity calculation. The narrower control never generated this left contact. Those two runs agreed. The wider V5 run charged the left contact too early. Its extra braking happened to mask another effect.

## Where the fingers got their speed

The lighter case has no drive, gravity, restitution or friction. In the narrow V5 run the fingers entered call 2 closing at **0.03245 m/s** each. They finished at **0.09097 m/s**, with zero net reported impulse at both pads and unchanged object velocity. In the FLOOR control, excluding existing depth from the calculation kept the incoming speed and eliminated the energy gain.

A replay of the solver gives a testable explanation. The right contact starts 157.32 µm inside the surface, though the gap is opening. The accumulated right impulse reaches 10.12 mN·s on the second pass. The speed limit reacts. By pass seven the contact impulse has returned to zero. The limit reactions remain at 1.551 mN·s per finger in opposing directions. Dividing by the finger mass, 0.0265 kg, accounts for the extra 0.05852 m/s.

The intermediate values come from a reconstruction. The GPU measured the entry and exit values. Raising only the speed limit from 0.1 to 0.2 m/s at that same entry state should eliminate the residual in the model. This is a proposed control, not a change recommended for the robot.

Both manifests, observed GPU libraries, the shared executable and the archived forecast were checked against the returned files. All 96 predeclared checks passed across 16 GPU rows. The two new runs agreed on all 600 CPU records. Both matched the narrower control in all 120 first-call GPU states. Each subsequent call was replayed independently from its measured start. All 960 GPU object speeds and both pad impulses per call matched within 0.00001 in SI units. These wider runs also fit left-first ordering, so they cannot resolve which contact is processed first when a pair disappears and returns.

## Included tables

[hidden.csv](hidden.csv) · [reach-forecast.csv](reach-forecast.csv) · [reach_scores.csv](reach_scores.csv) · [transient.csv](transient.csv) · [wide_order.csv](wide_order.csv)

Assisted by Codex
