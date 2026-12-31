# When the speed limit gives braking back

[Experiment index](../README.md) · Historical simulation notes · Release

At 200.14 µm, the test finger has almost reached the target. Doubling the number of position passes from four to eight changes how much of the earlier braking the experimental solver returns. We predicted the change in advance. **All 36 new RTX 3090 cases matched the prediction. The candidate still transfers too much momentum.**

## Try the same approach three ways

The finger weighs 26.5 g and starts at its speed limit of 0.1 m/s. A steady push drives it towards a stationary 1 kg target. Each experiment lasts 4 ms. The target moves freely, so its velocity gives an independent measurement of the transferred momentum. T3R is our experimental change to how the joint limit remembers the impulses it has applied.

At 10 N and 200.14 µm with 16 calls, the predicted transition sits at 200.198 µm for four position passes and 200.099 µm for eight. The finger finishes the first 2 ms at 0.099076 m/s in the first run and 0.100000 m/s in the second. The final target momentum changes by just 0.032 mN·s. Both runs exceed the continuous reference by over 2.4 mN·s.

## What the prediction tests

Our first idea put a sudden jump exactly at 200 µm. The earlier experiments disproved that. A change in one push could be cancelled by the next. The revised model tracks how much braking the limiter has available to undo.

1. The speed limit has already taken out the drive impulse for the current simulation call, **F Δt**. The contact anticipates the collision while a small gap **d** still remains at 2 ms.
2. In these tests the predicted contact impulse is **J = μ (u − d/h)**. Here μ is the reduced mass, u the finger speed limit, and h the call duration divided by the position passes. Each case has 0 &lt; d &lt; uh.
3. The limiter can return **R = min(J, F Δt)**. If J exceeds the available braking, the finger stays below the cap. Otherwise the limiter brings it back to the cap. This predicts both the target momentum J and the finger speed **u + (R − J)/m** at 2 ms.
4. By 4 ms, the moving pair shares the momentum **mu + R + F × 0.002 s**. Multiply by the target’s fraction of the total mass to get its share. For the continuous reference, braking before contact is spent. The momentum shared is **mu + F × (0.002 s − d/u)**. We assume a perfectly inelastic, one-dimensional collision, constant input and an ideal speed limit. The pair stays below that limit after impact.

The returned impulse is inferred from motion. We did not instrument the GPU solver. This model applies to the particular force timing, gaps and single velocity pass tested here.

## How close did the forecast get?

The [forecast](prospective.csv) and tolerances were recorded before either build ran. Each of 36 T3R cases had three numerical predictions and a full or partial return prediction. All 108 values were within their limits. The counts of full returns matched at 5, 3 and 11 out of 12.

| Quantity | Allowed error | Largest observed error |
|---|---:|---:|
| Target momentum at 2 ms | 0.005 mN·s | 0.003059 mN·s |
| Finger speed at 2 ms | 0.0002 m/s | 0.000116 m/s |
| Target momentum at 4 ms | 0.005 mN·s | 0.001405 mN·s |

Errors are rounded up. The largest discrepancy from the **continuous physical reference** at 4 ms was 2.4491 mN·s for T3R and 0.1676 mN·s for stock in this sample. Reported cumulative impulse agreed with measured target momentum within 0.000007 mN·s on both builds. These tests isolate a fault in T3R. They do not establish the cause of every gripper launch.

## Can initial speed imitate a steady push?

A second experiment put the entire 4 ms drive impulse into the finger’s starting speed. The initial joint and link readings confirmed 1.609434 m/s. With the normal cap in place, both GPU builds behaved like a coasting finger at 0.1 m/s. With the cap raised, both retained the higher speed. A control with 20 mm of clearance travelled 400 µm capped and 6,437.74 µm uncapped. That difference occurs even without contact.

| One 4 ms call, 200 µm gap | Fixed stop, mN·s | Free target, mN·s |
|---|---:|---:|
| High start, normal cap, both builds | 2.650 | 2.582 |
| High start, wide cap, both builds | 42.650 | 41.549 |
| 10 N once per call, stock | 2.650 | 2.582 |
| 10 N once per call, T3R | 42.650 | 41.549 |
| Continuous 10 N reference | 22.650 | 22.065 |

This is consistent with joint speed scaling before contact in the GPU forward dynamics code. The experiment sets initial velocity. It leaves open what happens when an impulse arrives during the solve. In future tests we need to distinguish incoming momentum, sustained force and numerical overlap correction.

## Included tables

[comparison.csv](comparison.csv) · [prospective.csv](prospective.csv) · [pulse.csv](pulse.csv)

Assisted by Codex
