# Why the 10 mm failure moved between releases

**The exact 10 mm grasp regressed between the tested OVPhysX 0.5.11 and 0.6.3 packages. A neighbouring plate already failed on 0.5.11.** Swapping the loaded centres of mass between those two versions transferred the outcome in both directions. The GPU face selection code that makes the failure possible predates both releases.

## What ran on the RTX 3090

Each cell gives the largest displacement of the plate actor from its initial position, in millimetres, during 500 steps of 4 ms on Windows. Parentheses give the first zero-based frame with reported separation below −5 mm. That threshold flags a suspicious contact for inspection. It does not measure the actual intersection.

| OVPhysX | PhysX | OVStage | 9.9999 mm | 9.999999 mm | 10 mm | 10.000001 mm |
|---|---|---|---:|---:|---:|---:|
| 0.5.11 | 5.10.0 | 0.1.0.346039 | 0.00133 | 416.77579 (135) | 0.01791 | 0.00088 |
| 0.6.3 | 5.11.0 | 0.2.0.377349 | 0.00124 | 109.90439 (140) | 1870.41759 (135) | 0.00088 |
| 0.6.4 | 5.11.0 | 0.2.1.385922 | 0.00124 | 109.90439 (140) | 1870.41759 (135) | 0.00088 |

Keep **9.9999** and **9.999999** as separate inputs. The former held on every release tested. At 9.999999 mm on 0.6.3 and 0.6.4, frames 135–139 reported positive gaps. The minimum fell from +0.52937 mm at frame 139 to −10.41954 mm one step later. A test that stopped at first contact would have missed the fault. Compare the [trajectory records](../labs/original/observations/verified.csv) and [matched scene hashes](../labs/support/measurements/gripper_history.csv).

## The experiment that isolated the trigger

The loader computes a mass-weighted centre. The earlier vector arithmetic used a double-precision reciprocal and multiplication. The later implementation uses single precision here. On the 10 mm plate the local centre Z changed from binary32 `0x3be56042` to `0x3be56043`, about 0.466 nm. The finger centre X magnitudes changed by about 0.931 nm. [Recomputing the centres](../labs/original/host-cpu/comparison/check.csv) reproduced all 108 recorded coordinates, including the unchanged ones.

We set those values explicitly on each release while keeping the same geometry. Both binaries gave the following peak travel for the 10 mm plate. Changing the finger centres along Z alone left the printed motion unchanged.

| Plate centre Z | Finger centres X from 0.5.11 | Finger centres X from 0.6.3 |
|---|---:|---:|
| From 0.5.11 | 0.01791 mm | 1681.91719 mm |
| From 0.6.3 | 1372.99776 mm | 1870.41759 mm |

Across three thicknesses, all 20 pairs with matched explicit inputs agreed on every recorded STATE, CONTACT and BITS line. Six native controls brought the total to [46 runs](../labs/original/observations/swap.csv). Restoring the earlier rounding would recover this 10 mm result while leaving the neighbouring failure exposed.

## What the older code establishes

The GPU selector admits planes up to one tolerance behind the witness and ranks them by signed distance. When the far plane lies exactly one tolerance behind the near plane, the strict comparison can exclude the near plane. In the failing 10 mm run this turns about +0.991 mm of clearance into a reported −10.991 mm before the first impulse. The [device trace and support tests](../labs/support/README.md) also distinguish a separate projection problem.

The selector and polygon clipper bodies match across [13 sampled GPU source tags](../labs/original/history/history.tsv) from PhysX 5.6.0 through 5.13.0. The [compiled SM86 sections compared](../labs/original/history/kernels.csv) match across the three tested packages within each operating system. Other parts of the engine changed. The [source history](../labs/support/history/README.md) reaches March 2025 for this GPU path. The original introduction date, behaviour of untested binaries and developers’ intent remain unknown.

## Reproduce the distinction

1. Repeat the [centre swaps](../labs/original/observations/swap.csv) while holding transforms, joint state, geometry and libraries fixed.
2. Check [stored vertex words](../labs/original/scene/openusd.csv) before treating a decimal change as a new geometry. In this fixture, 10.0000001 and 10.0000005 mm stored the same vertices as 10 mm. The first successful increase tested on 0.6.4 was 10.0000006 mm. This boundary depends on the coordinate representation.
3. Vary the length scale independently of thickness. In the [isolated selector test](../labs/original/observations/cuda.csv), only 10 mm among integer widths 1–100 mm selected the far face at scale 1. At scale 2, the tested failure moved to 20 mm. Full gripper controls at the default scale held the centred 20 mm plate and the 100 mm plate in a widened fixture.
4. Retain separate tests for recovery from a genuine overlap, contact timing and torque on an edge. A successful ordinary grasp only demonstrates prevention of the initial launch in that case.

Assisted by Codex
