# Why a freely spinning CPU control gains angular speed

[Experiment index](../README.md) · Historical simulation notes · Spin-Rate

In a torque-free sphere with isotropic inertia, angular velocity should stay constant. Using the initial rate and each previously recorded pose, a binary32 replay of the Windows CPU TGS inertia conversions reproduces **all 5,760 angular velocity updates bit for bit**, including 2,716 increases in speed, 138 decreases and 2,906 unchanged calls. The two CPU histories agree exactly. These counts refer to one history. The GPU preserves every starting rate in both launches.

## A single call

At −90° the normalized input in lane 3 has y = −0.7071068286895752 and w = 0.7071068286895752. Its X and Z components are zero. The x86 vectorized formula for the rotation matrix gives its Y diagonal u = (2w² − 1) + 2y² = 1.000000238418579 after rounding. For a rotation about Y, that entry should be one.

Both square-root inertia matrices use this same rotation on each side of a diagonal tensor. Y therefore receives two factors of u on entry and two more on exit. With f denoting binary32 rounding the replay uses

I = f(0.4 / 4096)
    R = f(sqrt(f(1/I)))
    S = f(1/R)
    A(s) = f(f(s*u)*u)
    next = f(f(rate*A(S))*A(R))

Here A(S) = 0.009882123209536076 and A(R) = 101.19293212890625. The first 1 ms call takes 0.0000152587890625 rad/s to 0.000015258805433404632 rad/s, nine binary32 spacings higher. All 256 calls have the same prior pose in this lane. The recorded speed grows by 259.64 ppm while orientation stays frozen.

At the highest rates, lanes 14 and 16 start at identity with ±0.015625 rad/s. Their first rate change is call 24 at 1 ms. By call 256 the magnitude error reaches 2.1699816 µrad/s and kinetic energy has grown by 3.31136 pJ. The accumulated error depends on the number of conversions and on the pose history. The replay applies the rate conversion once per simulation call.

## Where the operations occur

Paths are relative to physx at 6dc53585d7db07346f53d0598a5fd3bfdce47d8d in the V5 tree.

* source/lowleveldynamics/src/DyTGSDynamics.cpp lines 764–769 and 107–121 prepare the padded rotation and both square-root tensors. Line 171 converts the starting velocity. Line 1181 uses the inverse conversion for motion. Lines 1324–1327 convert and store the final rate.
* include/foundation/PxSIMDHelpers.h lines 22–27 call QuatGetMat33V. The x86 implementation in include/foundation/PxVecMathSSE.h lines 31–42 gives the diagonal above. source/common/src/CmUtils.h lines 43–50 apply the two rotation factors per tensor.
* source/gpusolver/src/CUDA/preIntegration.cuh lines 266–279 and 304 use PxMat33. Its constructor in include/foundation/PxMat33.h lines 113–139 gives u = 1 − 2x² − 2z², exactly one here. The inverse conversion is in source/gpusolver/src/CUDA/integration.cuh line 367.

Changing only u to one in this offline calculation preserves every initial rate for the tested inertia and speeds. This is a source-level explanation checked against logged outputs. No internal registers were traced. The replay conditions on the recorded poses and makes no prediction of their rounding. It does not establish how the gripper acquired spin, what happens off-axis or how general inertia tensors should be handled. A useful isolated test would change only the CPU TGS rotation construction in a diagnostic build, then compare these controls with off-axis, asymmetric and loaded controls.

## Included tables

[summary.csv](summary.csv)

Assisted by Codex
