# Separating two impacts

[Experiment index](../README.md) · Historical simulation notes · Launch

**Resolving an impact that is already happening before advancing time improved the RTX 3090 result from 13 to 56 matches out of 64 on V5.** A separate change that prevents premature pushes brought this to 58. It also lost a genuine impact exactly at the step boundary. Both changes remain experimental.

## What changed

Two independent pushers A and C approach the same target B along parallel tracks. The three unit masses have no motor, damping, friction, gravity or bounce. Only A and B or C and B can collide. Each call spans 488.28125 µs in 64 position passes and ends with a velocity pass that advances no time.

The host first records the untouched state. In the experimental arm it resolves only surfaces already touching at time zero. It iterates the inelastic impulses at that same instant, allowing them to decrease until every touching point has a valid separating speed. It then hands the resulting velocities to PhysX. We add the opening impulses to the later callback impulses and check the sum against both pushers’ actual speed changes. This is a test of how to separate events. It does not implement the procedure inside PhysX.

| Trials matching the rigid calculation | Ordinary start | Opening impact resolved |
|---|---:|---:|
| CPU control | 15 / 64 | 56 / 64 |
| RTX 3090 on V5 | 13 / 64 | 56 / 64 |
| RTX 3090 on ENDPOINT | 16 / 64 | 58 / 64 |

Each cell covers 32 lanes in two insertion orders. We require all three velocities and both impulses within 0.00001 m/s and N·s respectively and all three displacements within 0.02 µm. The ideal reference uses exact rational impact times and independent checks on the two successive collisions. The CPU records were identical across the two GPU libraries.

- **Lane 24, halfway.** A and B initially share 1 m/s equally. C then strikes B. With the opening solve, A retains its 0.5 N·s and C delivers 1 N·s. Without it, the first impulse vanishes, C delivers 1.25 N·s and A exits twice as fast as expected.
- **Lanes 0 and 1, almost simultaneous.** At true coincidence with C going 1.5 m/s, the three bodies share 0.833333 m/s. At a 7.451 nm initial C gap, the opening solve resolves only A and B. A exits at 0.5 m/s, the other two at 1 m/s. Both outcomes agree with the ideal rigid model. Real materials can behave differently at these scales.
- **Lanes 15 and 31, both initially clear.** There is no opening impulse. Both orders still miss the reference. The same distinction between simultaneous and later hits needs to be made during motion.

## The last velocity pass

ENDPOINT suppresses a first impulse at the end of a call when the contact started clear and the solver still sees a positive gap. This prevents an extra push from looking ahead past the end of the interval. The decision is sensitive to how that last gap was computed.

**Lane 27.** At entry, C has 976.5625 µm left to travel relative to B. Their relative speed is 2 m/s. They reach contact exactly after 488.28125 µs, and both recorded final centres confirm zero gap. The GPU had the right initial separation. Its contact normal had length 0.9999999403953552, one representable step below 1. Projecting the motion onto it left **0.058208 nm** of apparent clearance. V5 reported 0.99999613 N·s. The strict positive-gap test suppressed the entire impulse in ENDPOINT.

**Lane 28.** The actual final gap is 7.629395 µm. The prepared gap was already 3.725290 nm too small, and projection onto a slightly long normal added another 0.116415 nm of error. V5 applied a premature 0.50025183 N·s. ENDPOINT correctly suppressed it.

In lane 28 the last internal C speed differed from the host by one single-precision step, 0.0000001192 m/s. Rounding after the combined multiply and add reproduces the internal speed. Rounding the impulse first reproduces the host speed. Both orders gave the same result.

A separate two-lane executable reproduced all 24 corresponding host records. Removing the device packets reproduced its uninstrumented V5 output byte for byte. We checked the normal, initial separation, projected displacement and resulting impulse against the [individual GPU visits](visits.csv). The full trace is from instrumented V5. We evaluated the ENDPOINT source condition on those recorded inputs and checked its predicted result against the separately measured ENDPOINT callback.

The GPU source forms the sphere normal and separation in `sphereCollision.cuh` lines 24–38. The solver projects relative motion using that normal in `solver.cuh` lines 435–442, then adds it to the stored separation at lines 482–498. The contact callback multiplies the impulse by the normal in `PxSimulationEventCallback.h` line 666. This also explains the small difference between the solver’s scalar and the reported impulse along the axis.

In a [local floating-point model](precision.csv), rounding the distance to the nearest single-precision value and dividing directly gave the correct signed gap at all 8,193 tested axial distances. Allowing one representable step of error in the square root or reciprocal produced overlapping estimates for exact touch and the first clear neighbour. This is a sensitivity test. It does not identify the exact instructions the GPU executed or establish that an absolute tolerance would work for other shapes.

## Limits and checks

Of 120 predeclared GPU results, 116 met their predictions. Both orders of lane 27 missed on ENDPOINT. Both orders of lane 28 on V5 received a predicted early push, but measured 0.50025183 N·s exceeded the expected 0.5 by more than the 0.00001 tolerance. V5 and ENDPOINT ran the same executable. All 1,536 host records were checked, including before and after the opening solve, alongside the two live module identities, pre-launch receipts, saved forecasts and source hashes.

Across the full matrix, momentum error stayed below 0.00000084 N·s, centre-of-mass travel error below 0.0005 µm and disagreement between impulse and velocity changes below 0.00000185 N·s. Every trial lost energy. Final overlap reached 1.9074 µm. Those aggregate checks can all miss an incorrect sequence of impacts.

This test concerns the reduced system. The driven multi-point gripper also needs load, release, linkage, friction, angular and overlap checks. The choice to count an impact exactly at the end of the interval is explicit. Deferring it would require showing that the following call applies it before further travel.

## Included tables

[boundary.csv](boundary.csv) · [outcomes.csv](outcomes.csv) · [precision.csv](precision.csv) · [visits.csv](visits.csv)

Assisted by Codex
