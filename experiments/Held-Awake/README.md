# A moving joint reports zero for one GPU call

[Experiment index](../README.md) · Historical simulation notes · Held-Awake

Both native hosts showed the same discrepancy with the stock GPU module. In all eight moving GPU cases where only the slider's wake counter expired, the joint and link reported zero at the end of call 4. Both bodies remained awake and in contact. The free sphere continued to report the original velocity. The measured positions and subsequent impulses followed uninterrupted motion.

## Evidence from an awake pair

Two touching 1 kg spheres coast at ±0.9765625 mm/s without a motor, damping or friction. A is on a free slider. B is a free rigid body. Each 3.90625 ms call advances the pair by 3.814697265625 µm in its direction of travel. At call 4, A's counter reaches zero and B has 0.984375 s left. The two hosts each contribute two moving coast cases and two moving impact cases.

- In the four unforced cases the pair kept the same displacement through calls 3, 4 and 5 with zero impulse. A's published velocity recovered on call 5. Its counter remained at zero.
- In the four impact cases B received −1/64 m/s just before call 5. A's velocity was still reported as zero after the command. The measured impulse matched the prediction from uninterrupted travel in both directions.

| GPU travel before the command | Impulse predicted from public input, mN·s | Impulse predicted from travel, mN·s | Observed, mN·s |
|---|---:|---:|---:|
| Right | 7.32421875 | 7.8125 | 7.8125 |
| Left | 8.30078125 | 7.8125 | 7.8125 |

The public inputs leave an apparent momentum discrepancy of ±976.5625 µN·s on call 5, exactly one sphere's initial signed momentum. They also omit 0.476837158203125 µJ of kinetic energy. Using the coasting velocity gives zero momentum discrepancy and 61.03515625 µJ lost in every commanded collision across all 24 impact lanes. The collision loss is measured after the external command.

## Controls and limits

All 60 continuously awake trajectories had zero measured gap and one reported contact point per call. The CPU, reversed-counter and long-counter controls showed no velocity dropout. A stationary start provides no motion to hide. When both counters expired, both bodies slept on call 5. The moving stock pairs then had one step of gap or overlap on both backends. SYNCPOSE kept them aligned. Only the sleeping free body's position differed between hosts in the recorded fields.

These are 72 trajectories in two process launches on one machine. No device state was directly sampled. The observations distinguish the public velocity from the motion used in this example. They do not identify the exact instruction responsible or establish behavior in a driven gripper.

## Included tables

[held_scores.csv](held_scores.csv)

Assisted by Codex
