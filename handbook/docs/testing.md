# How to test a candidate fix

Start by writing down what the proposed change should do to the two gaps, the first impulse, the tilt and the energy. Specify where the available energy comes from. Keep those predictions with the run even when they prove wrong.

## 1. Recheck the captures

Run `python3 -B verify.py` from the handbook directory with Python 3.10 or later. The checks use saved measurements. New runs require a separately supplied fixture and engine.

## 2. Freeze the live comparison

Use a fresh build folder per variant. Keep a pristine checkout of PhysX at `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. The original Windows comparison used an RTX 3090, SM86, the OVPhysX 0.6.4 host, OVStage 0.2.1.385922 and GPU TGS. Record any change of OS, driver, compilation options, SDK or hardware. Reproduce a stock control on the new configuration.

- Compare pristine GPU, the historical V5 geometry experiment on pristine source, then a candidate with its exact stated base. Preserve any separate build adjustments. Keep the [host setter experiment](../labs/setting/README.md) in its own comparison, sharing the same GPU binary across both host builds.
- Use the same gripper executable for each matched set. Record source, executable, scene, host and GPU library hashes. Confirm the actual loaded module during simulation, GPU flags, solver, return code and expected frame count. Reject an incomplete or mismatched pair. Compare the recorded starting words including shapes, mass properties, transforms and velocities.
- Run normal binaries first. Save traced builds separately. Check the first diverging state before using an instrumented explanation for an uninstrumented run. Keep simulation time, elapsed wall time and solver pass count distinct.

## 3. Match the zero-drive challenge

| Cases | What can break |
|---|---|
| 0–4 | Stationary one-sided and two-sided intersections, mirrored torque and reversed step schedules |
| 5–7 | Abrupt response either side of 300 µm, or the loss of sideways slip |
| 8–9 | Centre and contact point moving in opposite directions. Compute v + ω × r relative to the jaw |
| 10–12, 18–19 | Missed braking, wrong jaw, early contact, oblique slip and pure rotation into contact |
| 13, 16–17 | Unwanted motion with a clear gap or a discontinuity across ±2 µm |
| 14–15 | Opposite one-degree yaw errors. Check the second push, renewed overlap and late peaks |

Use [the full protocol](../labs/challenge/protocol.md) for the individual starts, clocks and expected contact times. In the [V5 yaw case](../labs/challenge/v5-screen.csv), depth first falls to 1 µm or less at 300 µs, exceeds 1 µm again at 500 µs and later reaches about 60 µm after that first clearance. The final depth alone misses the return.

For a second host with moving jaws, follow the [six coasting controls](coast.md). 

## 4. Separate the experiments

- **Ordinary grasp.** Repeat the [neighbouring widths and mass-centre swaps](history.md). Include both sides of the rounding boundary, length scales, translated and rotated shapes, the original drive, the two-jaw load and the [support suite](../labs/support/README.md). Measure drift and torque after contact as well as the first face selection.
- **Recovery after a bad state.** Start from frame 137 and use 5 µs intervals in the fine window, then repeat with 250 µs. For direct restarts begin at 750, 830 or 835 µs and use 5 µs. Compare at equal times. A cold restart at 835 µs lacks the approach and cached state of a run that reaches 835 µs. Record both. [Recovery results](../tests/outcomes.csv)
- **Change the final velocity passes.** Begin from the frame 137 restart with 5 µs in the fine window. Request pass counts 0, 1, 2, 4, 8, 16, 32, 64 and 128. Zero skips the setter. Other requests change the body at 835 µs and restore one velocity iteration at 840 µs. Check the next steps too. [Saved series](../tests/passes.csv)
- **Artificial overlap at rest.** Try the original case labels 2 for rest, 3 for +10⁻⁷ m/s, 6 and 7 for opposite 0.5 m/s speeds, then 8 and 9 for two-sided overlap. Use 100 µs steps. Compare the measured input with the intended one.

## 5. Decide what needs further investigation

For the zero-drive cases treat an initial geometric overlap as carrying zero stored elastic energy. Sum translation at each mass centre and rotation in its inertia frame for the plate and moving jaws. Include actuator work, gravity, external loads and any defined stored energy when present. For genuine collisions check contact-point approach, normal direction, moment arm, braking and tangential slip. A plate can legitimately gain spin while losing total kinetic energy.

Flag excess combined kinetic energy above the larger of 1 µJ and 0.1% of incoming energy. Flag final penetration over 1 µm and any later return after first clearance. These are review thresholds for this fixture. Examine signed gaps on both sides throughout, torque, jaw speeds, mimic error and when a reported impulse exceeds 10⁻⁷ N·s. A callback records the preceding step. Its impulse magnitude alone gives neither a signed force nor the time of first touch.

The historical V5 comparison reduces peak energy in 17 of 20 cases, ties two and increases it at −1°. All 13 initially overlapping cases still exceed the energy threshold. Recheck the original failure, legitimate impacts, loaded grasps and negative controls before recommending any change. Keep the first counterexample with its full history.

Assisted by Codex
