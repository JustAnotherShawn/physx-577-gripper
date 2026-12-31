# The target itself moved at the wrong speed

[Experiment index](../README.md) · Historical simulation notes · Free-Target

**We replaced the fixed stop with a free 1 kg target and measured its momentum.** The target gained exactly the impulse the contact report claimed, within the precision of the logs. The discrepancy with the inelastic calculation is present in the motion.

## What we changed

A 26.5 g simulated finger was already moving at its 0.1 m/s limit. We continued to push it with 10 N for 4 ms. In separate lanes an identical finger faced a fixed stop or a free 1 kg target. The original PhysX build and V5 gave byte-for-byte identical logs for both this experiment and the previous fixed-stop control. The discrepancy predates V5 in the tested 0.6.4 source.

We used a single translating joint, no motor, gravity, friction, damping or bounce. The 0.1 m/s limit was active throughout the approach. We disabled constraint force mixing on the finger to isolate timing. These are controlled tests of the solver. The original gripper includes a motor, a second coupled jaw and a rotating plate.

## An independent calculation

With a 200 µm gap the finger travels for 2 ms. A speed limiter must supply a reaction of 20 mN·s to oppose the continuous push during that interval. The finger arrives with 2.65 mN·s of momentum. During the remaining 2 ms the force adds another 20 mN·s. With a perfectly inelastic collision the two bodies then move together. They stay below the speed limit.

Divide 22.65 mN·s by the combined mass of 1.0265 kg to get 22.06527 mm/s. The target has a mass of 1 kg, so that gives 22.06527 mN·s in the target. This calculation assumes the 10 N push acts continuously. PhysX can apply external force once per scene step or spread it through the position passes. Those choices approximate continuous motion differently.

| Gap | Time after touch | Reference | Original PhysX | T3R |
|---|---|---|---|---|
| 100 µm | 3.00 ms | 31.807 | 2.582 | 41.549 |
| 137 µm | 2.63 ms | 28.203 | 2.582 | 41.549 |
| 200 µm | 2.00 ms | 22.065 | 2.582 | 41.549 |
| 300 µm | 1.00 ms | 12.323 | 2.582 | 41.549 |
| 317 µm | 0.83 ms | 10.667 | 2.582 | 40.004 |

Values are final target momentum in mN·s on the RTX 3090 after one call with external force applied once. At 317 µm the T3R bodies still overlap by 2.62 µm and have different speeds at the end. For a 200 µm gap and no push both produce 2.582 mN·s. Starting at rest against the free target under 10 N, both produce 38.967 mN·s.

## Where the extra impulse appears

The fixed stop gave the expected result after 16 calls of 250 µs each at a 200 µm gap. The free target reveals a different result. We measured the following with the default force mode. Calls are numbered from one.

| End of call | Original finger | T3R finger | Original target | T3R target |
|---|---|---|---|---|
| 7 | 100.000 | 100.000 | 0.000 | 0.000 |
| 8 | 2.588 | 96.928 | 2.581 | 2.581 |
| 9 | 5.017 | 7.453 | 5.017 | 7.453 |
| 10 | 7.453 | 9.888 | 7.453 | 9.888 |
| 16 | 22.065 | 24.501 | 22.065 | 24.501 |

All speeds are in mm/s. At the end of call 8 the target speeds agree. The T3R finger is still moving toward the target much faster. During call 9 the T3R target gains 4.871 mN·s, twice the expected 2.435 mN·s for sustained contact.

The final excess is 2.43546 mN·s. That matches one 250 µs interval of the 10 N push divided between the two masses. **This identifies when the excess moves into the target.** The table alone cannot identify the internal constraint visit that produced it.

## One extra pass moves the push by one call

We repeated the experiment with one, two and eight velocity passes. At 200 µm, adding just one velocity pass to T3R moved 2.43546 mN·s from call 9 into call 8. The free target still ended with 24.50073 mN·s. In the fixed-stop version, adding the pass or changing the order of the constraints raised the total from 22.65 to 25.15 mN·s. The earlier agreement at the fixed stop depended on the solver settings.

The free target gives another way to see the timing. Subtract the incoming finger momentum from the final combined momentum of the two bodies moving together. Dividing the remainder by 10 N gives the duration of an equivalent push after contact. Subtract that duration from 4 ms to infer the touch time that would explain the momentum.

| Gap | Physical arrival | Arrival inferred from T3R momentum |
|---|---|---|
| 100 µm | 1.00 ms | 0.75 ms |
| 137 µm | 1.37 ms | 1.25 ms |
| 200 µm | 2.00 ms | 1.75 ms |
| 300 µm | 3.00 ms | 2.75 ms |
| 317 µm | 3.17 ms | 3.00 ms |

Each inferred time falls at the beginning of the 250 µs interval ending at or containing the arrival. This held for all twelve combinations of force timing, constraint order and velocity passes tested on the free target. These times are inferred from the final momentum. We have no direct measurement of the internal moment of impact.

For the four builds, 9,216 samples cover both CPU and GPU, two ways of applying external force, five step sizes and sixteen lanes. We matched all starting states and CPU controls. Across 3,968 free-target samples after simulation began, each contact report agreed with the measured momentum change within 1.12 × 10⁻⁸ N·s, both for individual calls and for cumulative totals. The table entries come from the measured target velocity.

## Included tables

[order-impact.csv](order-impact.csv)

Assisted by Codex
