# Five studies of one gripper

## 1. Change the input by one stored step

Changing 10 mm to 10.0000001 mm left the stored vertices unchanged. The first larger tested value that held on OVPhysX 0.6.4 was 10.0000006 mm. In an isolated selector sweep, the critical width doubled when the tolerance length doubled. Integer multiples of ten alone do not explain the outcome.

The earlier release kept a 10 mm plate within 0.018 mm yet displaced a 9.999999 mm plate by over 416 mm. Swapping the loaded centre coordinates transferred the exact-width failure between builds. [History and measured crossover](../docs/history.md) · [Stored words](../labs/original/scene/openusd.csv)

## 2. Catch the first wrong distance

Read frame 135 of the [jaw comparison](../labs/support/measurements/jawtrace.csv). The first three distances come from an independent separating-axis check, the device witness and the clipped points. Two positive distances precede the negative one. The solver receives the wrong sign. At 136 the simulated plate has already moved into the finger. At 139–142 a deep overlap on the other side is hidden by a positive reported gap. A single endpoint cannot reconstruct the approach direction.

The [right-jaw reconstruction](../math/entry/data/estimates.csv) uses stored poses and three independent velocity continuations. With the start of frame 137 as time zero, pose interpolation suggests contact between 0.95 and 1.00 ms. The shortest escape direction flips between 7.5 and 7.6 ms. At the [recorded starts](../math/entry/data/snapshots.csv) the shortest axis points toward negative X at frame 138 and positive X at 139. Choosing that axis at 139 loses the entry history. The [calculation](../math/entry/crossing.py) estimates geometry between samples. It cannot establish the actual within-step contact time.

The first X impulse divided by 1.24 kg predicts a speed change of about −1.068 m/s. At frame 136 the larger opposite impulse actually reduces kinetic energy. Follow both the [time history](../labs/support/measurements/launch.csv) and the [geometry explanation](../labs/support/launch.md).

## 3. Keep testing after the grasp succeeds

Ranking admitted faces by distance magnitude prevents the wrong selection in the first case. It can also change which support points survive on an edge. A contact impulse applied at the wrong height changes angular momentum even if total normal impulse stays the same. In the fixed dry edge experiment both first normal impulses are about 742 µN·s. The measured pitch rates differ by about 1.94 rad/s. Compare the [hand derivation](../math/edge/REPORT.md) with the [measured split](../math/edge/README.md).

The [load table](../labs/support/measurements/load.csv) records another hazard. In the stock controls `P0X0Z0_10` and `P0X0Z1_10` the plate barely moves while seating. At load onset the reported gap reaches −9.99964 mm and the X speed changes by about 1.068 m/s. These controls use altered mass centres. They establish that the symptom can occur on a stock engine. They do not diagnose a later candidate’s loaded failure. Check the [support experiments](../labs/support/README.md) for V3, V4, reversed order and V5.

## 4. Separate travel from final momentum

A V5 restart reached 835 µs with a real overlap. Holding the preceding state fixed and varying the requested velocity passes left the next 21 pose words unchanged across nine trials. All travelled 3.497097 µm in X. The X momentum increment changed from +0.321456 N·s at one pass to −0.298124 N·s at 64. The outgoing velocity was positive in both. Position updates and terminal velocity answer different questions.

[Measured reactions](../docs/reactions.md) · [Binary words](../tests/pass-words.csv) · [Independent impact and recovery models](../docs/maths.md)

## 5. Challenge recovery from a known bad state

Disable drive and gravity. Start the plate at either +1° or −1° yaw. Each angle puts opposite edges about 0.389 mm inside the jaws. Assign zero elastic energy to this artificial initial error. V5 reaches about 9.524 J in 200 µs in both cases. Stock reaches its peaks much later and the comparison changes sign with yaw. A real compressed part would require its own constitutive law and initial stored energy.

Check the [twenty restarts](../labs/challenge/README.md) and [six moving-jaw pairs](../docs/coast.md). Keep signed gaps, travel, impact times, spin, work and energy for both jaws and plate. Successful prevention of the original false contact leaves these recovery questions open.

Assisted by Codex
