# Breaking the gripper fix

Twenty held-out starts for the RTX 3090, sealed before seeing the proposed fix. We want the actual plate, joint and contact-point motion to agree. A quiet plate can hide an unresolved overlap or an erased impact.

## Compare the same experiment

Use the yaw main.cpp restored by [these steps](../../REPRODUCE.md) as the gripper host with original_10.usda, original ovphysx 0.6.4 CPU library, and the checked GPU build under test. No other overrides. The host disables the only active drive and fixes both initial joint speeds at zero after setup. The scene has zero gravity. Use PX577_EXTRA values 0 to 19 individually. Preserve the executable for the matched comparison and observe the actual in-process library. Record all 500 calls and all three body poses as binary32 words. Use 50 ms for every case.

| Cases | Why these cases matter |
|---|---|
| 0 and 1 | Put a motionless plate 0.5 mm inside the left or right finger. A change of side should reverse the appropriate torque. It should not supply mechanical energy. Compare 0 with the previously captured SLOW 2. |
| 2, 3 and 4 | Repeat case 0 with short steps first and long steps first, then try two fingers in case 4. The 5 and 250 µs sequences cover 5 ms in both orders. After 19 calls at 200 µs all reach 8.8 ms, then 100 µs each. Compare at equal elapsed times. |
| 5 and 6 | Cross the 300 µm step distance by just ±1 µm with a tiny opening speed. Check for a discontinuity, including after the first call. |
| 7 | Start with only tangential slip at 0.4 m/s. Look for normal energy creation and unjustified sticking. |
| 8 and 9 | The left surface touches near world z = 0.099 to 0.14003 m. With the centre at 0.25 m, x speed there is vₓ + ωᵧ Δz. Case 8 has +0.2 m/s at the centre and −0.253 to −0.12991 m/s at the surface. Case 9 reverses both. The closing case can need an impulse while the centre recedes. |
| 10, 11, 12 and 18 | Start with 0.1 mm clearance on one side. The first two approach at 0.5 m/s and should meet near 0.2 ms. In 12 the plate is leaving the near side and approaching the other 1.9 mm away, with nominal contact at 3.8 ms. Case 18 adds tangential slip. Check side, time, torque and residual motion. |
| 13, 16 and 17 | A stationary plate with positive gap is a control even inside the contact offset. Compare 100 µm of clearance with 2 µm on either side of zero. Check actual cooked vertices. |
| 14 and 15 | Compare opposite 1° yaw errors, rotating the plate about its centre. Both initial poses intersect diagonally. Check mirror symmetry, drift and contact changes. |
| 19 | Start clear, with no translation and 4 rad/s rotation about Y. The left bottom edge should meet the jaw after roughly 166 µs. Record the first real response and any extra energy. |

## How to judge a result

Compute kinetic energy at the mass centres of the plate and both mobile links, including rotation in their principal frames. We model a pre-existing geometric error as carrying zero stored elastic energy. The fixed support can supply impulse. Its velocity is zero and the drive is off. A substantial gain in combined energy warrants explaining even when plate motion looks plausible. If a different model stores energy in an overlap, state its magnitude and explain the law that releases it.

Use the 15 separating axes of the cooked oriented boxes. Negative gap measures penetration, positive gap is a lower bound on clearance. Compare both signed gaps and record the deepest intersection, first time below 1 µm, any later return, and final depth. Include peak centre-of-mass displacement, peak jaw speed, spin and the mimic residual. In particular, check whether the jaws open too fast. A contact report describes the preceding solve and can be present before physical touch. Treat a reported sum of impulse magnitudes over 10⁻⁷ N·s as a diagnostic event, then examine both sides, velocities and actual time bounds.

Flag gains greater than max(1 µJ, 0.1% of incoming kinetic energy) for review, alongside unresolved final depth above 1 µm. These are screening thresholds chosen for this fixture. Compare continuous values too. A pass needs working braking, slip, legitimate torque and ordinary grasps. No scalar metric proves the solver correct. Each case is a single simulation run. This release includes the raw yaw histories for modes 14 and 15 only.

Assisted by Codex
