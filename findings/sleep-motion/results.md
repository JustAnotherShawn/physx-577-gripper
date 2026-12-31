# How much was the plate still moving relative to the jaws?

A 2 µm screen over eight recorded poses would have delayed three of nine distinct grips. Those three were the only grips whose contact gaps varied by more than 0.5 µm between the zero-counter reading and eight calls later. One of those three completed most of that motion on the very next call, before its pose actually froze. This distinction matters when judging an unnecessary delay.

## What an eight-call delay would see

All values are micrometres. The first three numeric columns show the largest gap range at any one of eight fixed sites over the eight POST samples ending at the indicated call. Zero is the first POST with both counters zero and both actors awake. The final column gives the largest absolute difference at one site between the original frozen pose and any later uninterrupted pose through POST 249, before the load.

| Backend | Start | Zero | +8 | +14 | Departure from frozen pose |
|---|---:|---:|---:|---:|---:|
| CPU | Flat | 0.061 | 0.034 | 0.057 | 0.055 |
| CPU | +0.25° | 1.752 | 0.088 | 0.058 | 0.091 |
| CPU | −0.25° | 3.604 | 0.641 | 0.077 | 0.641 |
| GPU ROT V5 | Flat | 0.074 | 0.117 | 0.127 | 0.125 |
| GPU ROT V5 | +0.25° | 3.414 | 0.214 | 0.069 | 0.214 |
| GPU ROT V5 | −0.25° | 1.931 | 0.183 | 0.042 | 0.218 |
| GPU GRIPBIAS | Flat | 0.003 | 0.002 | 0.002 | 0.002 |
| GPU GRIPBIAS | +0.25° | 1.900 | 0.119 | 0.012 | 0.119 |
| GPU GRIPBIAS | −0.25° | 4.654 | 0.930 | 0.089 | 0.930 |

The CPU histories match across module launches, so the table counts each once. Both CPU copies remain in the data. The original calls at zero were 210 for CPU flat, 213 for CPU tilted and 211 on GPU. On the next call, both original actors slept. At that call and every earlier endpoint, the plate and jaw poses matched KEEPGRIP bit for bit. In the original run those poses then remained fixed through 249. The uninterrupted trajectories had positive reported normal impulses on both jaws from the start of each first window through 249. Wake counters had been extended on KEEPGRIP at 210. The later columns describe continued wake under that experiment, without testing actual delayed deactivation.

## Sensitivity to the cutoff

Count a flag only for a range strictly above the cutoff. As an exploratory measure of missed motion, call a frozen pose consequential if subsequent departure exceeded 0.5 µm. This choice is a diagnostic yardstick with no assumed robotics tolerance.

| Screen cutoff | Flags at zero | At +8 | At +14 | Consequential at zero | Extra flags at zero | Missed at zero |
|---|---:|---:|---:|---:|---:|---:|
| 0.5 µm | 6 | 2 | 0 | 2 | 4 | 0 |
| 1 µm | 6 | 0 | 0 | 2 | 4 | 0 |
| 2 µm | 3 | 0 | 0 | 2 | 1 | 0 |

The 2 µm screen selected CPU negative and GPU GRIPBIAS negative plus GPU ROT positive. That last grip varied by 0.556 µm from zero through +8, but only 0.214 µm after the first sleeping pose. In GPU GRIPBIAS negative the corresponding figures were 1.742 and 0.930 µm. Neither case departed more than 1 µm from the frozen pose. With equal screen and outcome cutoffs of 1 or 2 µm, every flag was therefore an extra flag on this measure. The two remaining 0.5 µm flags at +8 also look backward at movement that had largely finished. Neither predicts another 0.5 µm departure.

This small, retrospective comparison supports testing one finite delay with independent controls. It cannot establish a universal cutoff, true static equilibrium, energy loss on sleeping or whether delayed sleep improves response when the load begins. Tangential sliding, speed, overlap at rest and impulse history require separate checks.

## Geometry and replay

Read the original binary32 transforms, shape data and hull vertices, normalizing each quaternion in double precision. The local +Z thickness axis of the plate points toward the left jaw. From each fixed site on a jaw, intersect the inward jaw normal with the corresponding moving plate face. For local face coordinate h, plate origin p, plate thickness axis n, site u and inward ray direction d, signed gap is (h − n·(u − p)) / (n·d). Negative gaps indicate overlap. Both jaw and plate motion contribute. The range at a stationary tilted grip is zero. The maximum range over a planar rectangular patch occurs at a corner because every pairwise difference of the gap fields is affine in site position.

Use four jaw-frame corners per side. Local X is on the inner face, Y is ±28 mm, and local Z is +5 mm or −35.93 mm. The tall jaws extend below the plate. Set the lower site 0.10 mm above the nominal seated plate bottom so every ray hits the finite plate. The smallest checked edge margin was 59.79 µm. Insets of 0.05 and 0.25 mm gave the same flags at all three checkpoints. These fixed sites avoid dependence on changing contact point identities. Eight endpoints span seven 4 ms intervals. Moving the endpoint by eight calls advances physical time by 32 ms.

Run `python3 -B test_motion.py` and `python3 -B motion.py` in a working copy with Python 3.11 or newer. The analysis checks four raw-log hashes and matching module identities. The input paths and exact hashes are in `motion.py`. Synthetic controls cover shared translation, plate translation, jaw squeeze, tilted rest and an excursion that returns to its starting gap.

- `sites.csv` gives signed gaps and edge margin at every measured POST. L and R identify jaws, m and p indicate negative and positive Y, and b and t denote bottom and top.
- `checks.csv` contains the three checkpoints. `rolling.csv` includes every endpoint from zero through 241. The pitch proxy multiplies the pitch range by 41.03 mm for comparison. Center motion uses the mean of the four corner gaps on each side.
- `thresholds.csv` counts retrospective classifications, omitting duplicate CPU histories. The next-eight range includes the current endpoint. Departure after one step starts from the next endpoint and compares against every later pose through 249. Only at zero is that next pose verified as the actual frozen pose. Later first-sleep poses are hypothetical.
- `sensitivity.csv` repeats the fixed-site calculation at each inset.

Assisted by Codex
