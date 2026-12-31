# Where the free rotation disappears

[Experiment index](../README.md) · Historical simulation notes · Free-Axis

After release, the CPU and rotation-corrected GPU moved every call. Four of six corrected GPU runs still showed no change in the two dominant quaternion components. An offline replay predicted **every Y and W word across all 996 CPU and corrected GPU updates** by composing the measured motion and rounding the product to binary32. This includes 581 updates where at least one of the two components changed.

## One interval without contacts

The six CPU, six geometry-only GPU and six ROT V5 GPU histories use three starts and two native hosts. From the end of 315 through 398 all plates were awake, with no reported contact or applied load. The measured actor origin moved in all 83 intervals. The local mass frame has an identity rotation. Reconstructing the actor from the centre of mass therefore cannot remove an orientation change.

We integrate the mean of the two measured world angular velocities over each 4 ms call, left-multiply the incoming quaternion and round each product component to binary32. This uses measured rates throughout. Starting only from the first orientation gives the same Y and W matches as restarting at each measured pose. Using either endpoint rate alone also predicts both words on every individual step. The chain uses no explicit normalization. Its agreement in two components does not imply that PhysX skips normalization.

| Per-call model, matching both Y and W | CPU, out of 498 | ROT V5 GPU, out of 498 |
|---|---:|---:|
| Round the product | 498 | 498 |
| Normalize in binary64, then round | 65 | 94 |
| Round, normalize in binary64 and round again | 332 | 166 |
| Round, then normalize with separate binary32 operations in source order | 498 | 143 |

In GPU TGS, integration.cuh composes the local delta with world orientation and calls getNormalized. The separate-operation model follows PxQuat.h, with rounded products, left-to-right squares and sums, square root, reciprocal and scale. It does not emulate fused operations or GPU reciprocal approximations. The discrepancies leave the compiled arithmetic unresolved.

## The size of the error

For +0.25° on the syncpose host, ROT V5 recorded +0.00015 µrad about world Y. Integrating the recorded rates gave −5.350 µrad. For flat on the same host the plate turned +69.964 µrad about Y against +74.706 µrad from the rates. For the latter, rounding amplified the error in the opposite direction to a model that normalizes at higher precision. Across all 12 CPU and ROT histories, the largest difference in final 3D orientation between using only entry rates and only exit rates was 0.031 µrad or less.

A second offline model saves the difference left after each normalized quaternion is rounded. Over the 12 CPU and ROT histories the peak full orientation error was below 0.056 µrad versus the same integration in binary64. This is a forced replay with identical angular rates. It cannot tell us the contact response if the corrected poses were fed back into the solver.

## Geometry-only GPU control

All 498 updates kept every orientation word fixed, even though a smooth step followed by rounding would have changed at least one word each time. Estimated substep half-angles stayed below 47 nanoradians. The earlier standalone RTX 3090 probe in probe.csv returned zero sine at each sampled value from 0 through 180 nanoradians in steps of 10, with nonzero output at 190. These samples and the SLOWSPIN results support a loss in the original small-angle arithmetic before the final composition. They cannot establish a continuous threshold. The geometry-only Y and W matches alone are uninformative here because they would already have been unchanged.

## Included tables

The original analysis also used `probe.csv`. That table is omitted from this selection.

[summary.csv](summary.csv)

Assisted by Codex
