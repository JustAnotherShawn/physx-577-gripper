# The plate and fingers stop one step apart

[Experiment index](../README.md) · Historical simulation notes · Wake

**On the step when the assembly went to sleep, the plate kept its earlier pose and the jaws kept their later ones.** We reproduced the exact sleeping geometry from two successive snapshots of a run that stayed awake. Waking the plate with no upward force reproduced the transient gain. This explains a specific late discrepancy in the gripper. The earlier impact and short-step anomalies remain open.

## What the RTX 3090 recorded

We used the 10 mm plate at +0.25°, the original closing drive and the same ROT V5 GPU build for all six runs. Each had 32,000 position passes in 2 seconds. The two first-contact schedules are the ordinary call (arm 0) and a split near the predicted encounter (arm 2). For each schedule the new sleep instrumentation reproduced all recorded DOCK motion and contact histories exactly.

Protocol 0 is the ordinary loaded hold. Protocol 1 explicitly wakes the plate once at 1.000 s and omits the 0.10 N upward load for the entire hold. Protocol 2 refreshes both wake timers once at 0.784 s and keeps the original load. Each pair matches its control through the point of intervention. We recorded both sleep flags and counters before commands, immediately after commands and after each call.

- Through slot 200 the measured mechanical states agree with the runs kept awake.
- At the end of slot 201 (0.808 s), the measured poses and joint coordinates still agree exactly. The control already reports zero jaw and joint speeds. The awake joint speeds are −0.321 and +0.191 mm/s in the two schedules. Both control sleep flags still read awake.
- At the end of slot 202 (0.812 s), the control flags both read asleep. The plate transform is exactly the previous one. Both jaw transforms and both joint positions exactly match the awake run at the new time. All velocities are zero. The assembly stays asleep for 48 consecutive recorded endpoints.
- After the command at 1.000 s, the plate reports awake first. Both report awake by the end of that call.

## Reconstructing the saved pose

Signed gap in µm from the full cooked boxes. Each cell gives left and right. Negative means overlap. The four possible combinations of two adjacent awake samples were tested for each schedule.

| Plate slot | Jaw slot | Whole | Split |
|---|---|---|---|
| 201 | 201 | −0.525, −0.644 | −0.120, −0.310 |
| **201** | **202** | **−1.587, −1.687** | **+0.234, +0.036** |
| 202 | 201 | +0.198, +0.993 | −0.996, −0.850 |
| 202 | 202 | −0.864, −0.050 | −0.642, −0.503 |

Only the highlighted combination matches every recorded transform bit and joint position in the sleeping controls. This is a geometry comparison. The earlier divergence in velocity matters when interpreting what the solver consumed.

## Energy over the first 4 ms of the hold

| Schedule | Loaded wake | Wake without load | Already awake, loaded |
|---|---:|---:|---:|
| Whole | +1.959 µJ | +1.960 µJ | +0.001 µJ |
| Split | −0.825 µJ | −0.811 µJ | +0.031 µJ |

Gain measures change in plate and jaw kinetic energy plus the driven spring's energy, less upward load work. With no upward force and the ordinary schedule, the increase includes 1.606 µJ in the spring and 0.354 µJ in the plate. The split opens a small clearance at sleep. On returning to motion the spring releases 1.169 µJ and the plate acquires 0.358 µJ. The drive remains connected throughout.

The transient gain does not exceed the preceding loss. From the start of slot 202 through the first wake call, the ordinary schedule without load loses 3.933 µJ overall. Keeping the assembly awake allows another 192 ms of settling, so its smaller transient cannot by itself establish that retaining the later plate pose would fix the problem. The model assigns no recoverable elastic energy to contact overlap.

All runs registered first and last positive normal impulses in slots 137 and 309. Average summed normal force during the 200 ms hold was about 2 N. All released and received the free pulse within 2×10⁻⁸ m/s of the predicted vertical speed change. Neither residual overlap nor drift has been eliminated.

The external runtime build is pinned by hash. The exact scene-controller branch inside that binary has yet to be traced. A separate native test with two co-moving spheres removes the drive and the tilted plate to isolate this mechanism.

## Included tables

[cross.csv](cross.csv) · [decisions.csv](decisions.csv) · [scores.csv](scores.csv) · [transition.csv](transition.csv)

Assisted by Codex
