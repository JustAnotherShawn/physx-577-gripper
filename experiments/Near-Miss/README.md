# A sideways kick on a clear pass

[Experiment index](../README.md) · Historical simulation notes · Near-Miss

The unmodified RTX 3090 solver gave a sphere sideways speed in **23 of 40 tests** where its path cleared the other sphere by at least 50 µm. In 11 of those cases its X position was unchanged at the end of the call. A position-only test would miss the change until later.

Both spheres weigh 1 kg, and each has a radius of 15.625 mm. They move in opposite directions along Y at 1 m/s each. Their centres start 31.30 mm apart along X. Even at closest approach that leaves 50 µm between the surfaces. No external force, motor, gravity, friction or bounce acts on the pair. One sphere is a free articulation with a single link. The other is an ordinary dynamic body.

## Three almost identical starts

We varied the initial distance along Y and let each pair move for 1 ms. Here are three runs with 64 position passes, one velocity pass and a 100 µm combined contact offset. That offset determines when the pair becomes eligible for a contact calculation. It does not increase the radius of either sphere.

| Initial Y distance | Final X velocity of A | Change in X position of A |
|---|---:|---:|
| 1.02 mm | 0 | 0 |
| 1.05 mm | +15.864 mm/s | 0 |
| 1.10 mm | +35.100 mm/s | +0.460 µm |

## How a clear pass becomes a possible collision

Each call starts with a line joining the sphere centres. The solver can estimate the closing speed along that line. As the spheres pass, the line turns. A projection that keeps the original direction can predict penetration even when the real gap stays positive.

The last velocity pass provides a second opportunity for a push. At 1.05 mm, even the projected gap is still positive at the end of the call. It is small enough for the velocity calculation to react. Positions have already advanced. We tested that explanation by predicting both the change of speed and the displacement for every run in advance.

For a single call of duration H, let s be the relative Y distance to closest approach at the start, x the X spacing, and r = √(x² + s²). The normal closing speed is q = 2s/r. The initial gap is g = r − D. Only pairs within their combined contact offset enter this calculation.

With one normal fixed for the duration of the call, the projected gap becomes g − qH. A true near miss can have a negative projected gap because the real normal turns. At the end of the position passes, a single velocity pass can also reduce closing speed for a positive remaining gap. With h = H/P our two-body prediction is

J = 0.5 × max(0, q − max(0, g − qH)/h)
    vx(A) = J × x/r
    Δx(A) = 0.5 × max(0, qH − g) × x/r

## What we checked

The [40 forecasts](miss-forecast.csv) were recorded before the stock test. All 80 X velocity and displacement measurements fell within the specified limits of 0.00025 m/s and 0.12 µm. The largest errors were 0.00002589 m/s and 0.000478 µm. Those are errors in predicting the solver. The physical reference for both quantities is zero.

The 4-pass runs produced 14 deflections in 20 trials. The 64-pass runs produced 9. The inputs deliberately sample the transition, so the counts say nothing about how often this happens in normal use. The result is consistent with a fixed contact direction and a final velocity pass. We did not instrument the individual passes.

We also ran the earlier timing experiment with the unmodified GPU library. Its 600 output samples matched the V5 geometry build. The test isolates a separate effect from the original gripper’s wrong-face contact. How far it carries over to a flat pad or a rotating plate still needs testing.

## Included tables

[comparison.csv](comparison.csv) · [miss-forecast.csv](miss-forecast.csv)

Assisted by Codex
