# Rotation and contact timing on the RTX 3090

[Experiment index](../README.md) · Historical simulation notes · Arc

**The small-angle patch passed all six predeclared checks on the RTX 3090.** With four 1 ms calls at 64 passes each, the plate crossed vertical between 86 and 87 ms for both tilts. The independent planar calculation puts it at 86.634 ms. V5 crossed between 87 and 88 ms. We still see excess energy loss in the 4 ms run.

We predicted that the absolute value of S in each of the first three 1 ms calls would stay below 60 nN·m·s² for both tilts. The largest value fell from 140.628 to 19.354. We also checked the allowed interval for S using the reported contacts in each call, including the longer schedule. All 18 patched calls in the crossing window met that midpoint condition. Three of the original 18 did so before sensitivity allowances.

| Schedule over 84–88 ms | Energy loss V5, µJ | With rotation patch, µJ | Patched overlap at 88 ms, µm |
|---|---:|---:|---:|
| 1 × 64 | 22.57 / 23.63 | 20.93 / 21.03 | 0.554 / 0.419 |
| 4 × 64 | 4.13 / 2.94 | 5.52 / 5.63 | 0.053 / 0.038 |
| 4 × 16 | 4.45 / 4.87 | 6.57 / 6.79 | 0.435 / 0.395 |

Each cell shows the positive tilt followed by the negative tilt. The energy balance includes plate motion, both fingers, the drive spring and work by the applied load. The planar reference lost 3.72 µJ in this window from a slightly different entry state. The one-call patched runs still assigned zero final impulse to the first pair of edges. The shorter patched runs lost more energy than their V5 counterparts over the crossing and temporarily gained up to 1.57 µJ inside it. The measured overlap at 88 ms fell in all six comparisons. All runs still had some overlap by 92 ms.

The tighter vertical check below passed within the chosen allowances with continuous force. When we modelled the entire vertical load impulse at the start, the mirrored 4 ms run missed by 4.02 nN·m·s². These checks support the rotation change in this test. The pressure transfer and the original gripper kick remain open.

## A controlled change from the start

The existing rotation patch uses a short polynomial for sine and cosine at very small angles. It ran on top of V5 with the same host executable, scene, initial poses and load. Both builds started at ±0.25° with a seated 10 mm plate. They used 21 ordinary 4 ms calls, the chosen schedule over 84–88 ms, then one ordinary call to 92 ms. All schedules in a given build and tilt had identical measured histories through 84 ms.

The patch first changed the plate pose after the very first call. The first differences in velocities and printed normal impulse vectors followed one call later. By 84 ms the builds had different entry conditions. Comparing the schedules within each build separates the change of step length from the changed approach. Comparing across builds measures the whole trajectory.

## Physical check

After subtracting coasting, multiply the change in angle by the inertia and add the change in horizontal position times the mass times 0.1305 m. Reverse the sign for the mirrored trial. The resulting quantity S measures how long each push had to change the pose. It has units of nN·m·s² in our tables. A vertical load through the centre does not contribute to this combination directly.

Pressure on the original pair of edges should make S negative and the opposite pair positive. With friction 0.5, normal tilt up to 0.3° and contact offsets varied by 0.2 mm, each impulse has between 17.619 and 23.382 mm of effective leverage in magnitude. We allow the pressure to arrive anywhere within its measured call. The 4 ms bounds in the tables also account for which of the shorter calls contained each impulse. A result inside this interval meets one necessary condition.

### Independent check of the original discrepancy

The hand calculation on the positive 4 ms V5 case found an angular discrepancy of 0.834 µrad when matching horizontal travel. Our calculation gives 0.83431 µrad, or 56.43 nm of travel if we match the angle instead. Allowing for the horizontal component of tilted friction as well as the normal and lever uncertainty leaves 0.82524 µrad. These values test the final impulse report under planar mechanics. They are separate from the much larger difference between the recorded rotation and the rotation implied by the internal velocities.

The vertical displacement gives another check when only one pair reports impulse. The ratio of vertical to horizontal contact force cannot exceed tan(arctan(0.5) + 0.3°). This puts a minimum on how much pressure was needed to account for vertical travel. We tested both a continuous +0.10 N vertical load and its equivalent impulse at the start. The sensitivity columns allow 60 nm in vertical travel, 5 nm in horizontal travel, 0.5 µrad in rotation and drag at 0.05/s and up to 0.15 rad/s. These are assumptions. This check does not cover independent friction couples or additional unreported contacts.

## Why changing order alone looks insufficient

In a separate calculation on the earlier V5 trace we froze the four normal constraints on the left jaw. We tested both orders, repeated the updates without advancing time and independently solved the possible sets of active contacts. On pass 51, counting from zero, either order converged to withdrawing all 2.621 mN·s from the original edge and adding 2.797 mN·s to the opposite edge. Protecting the earlier impulse gave 0.158 mN·s on the opposite edge. The net increments differ much less than the distribution.

These are isolated calculations with fixed entry velocities and separation targets. The engine advances time between passes. Preventing every withdrawal could preserve an erroneous overlap correction. None of these constraints has been applied to the production solver.

## Included tables

[arc-calls.csv](arc-calls.csv) · [arc-cone.csv](arc-cone.csv) · [arc-difference.csv](arc-difference.csv) · [arc-results.csv](arc-results.csv) · [arc-window.csv](arc-window.csv) · [patch-response.csv](patch-response.csv)

Assisted by Codex
