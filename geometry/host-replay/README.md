# PLANAR046 · PhysX #577

Assisted by Codex

The question is whether correcting a misoriented facing pair alone can recover a positive gap in the imported gripper. The host replay recovers it at both recorded false penetrations. This isolated host adapter omits CUDA execution and live motion. The [paired GPU results](../README.md) test trajectories separately.

## One change on stock

Use only `planar.patch` on PhysX `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. It adds 110 lines to `physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu`. The two comparison patches are independent reference runs, each starting from clean stock.

| Object | SHA-256 |
| --- | --- |
| Stock source | `efe48e450a0a98f1bcd034c7815d800dbfcab7ab5b63f9c9b96213a133dcfded` |
| PLANAR046 patch | `f8063ddb1ac739b589be261e43045eeb794f0508cc3e0c21e0c1d329fae86d6f` |
| Patched source | `512fb06257cb1926444c34432858d553eba4603223c2d9ffe03c93e6a3cd1f66` |

Inside convex contact regeneration, retry only if a selected face points away or is almost perpendicular. Require a positive witness gap inside the contact distance, near-unit direction, consistent witnesses, support across all vertices and one opposing quadrilateral on each hull. An already oriented side must retain its index. Require 3–4 clipped points with resolved projected area and positive separations consistent with the measured gap before writing the manifold. Rejection falls through to stock. The common face selector, capsule path, solver and time integration are untouched.

## Offline checks

From this directory use Python 3.10 or newer. The first command checks the manifest, recomputes the 74 box separation bounds, checks the three reconstructed inputs against trace excerpts and validates the archived tables. Rebuilding also needs a local Git repository containing the pinned commit, Git, tar, threads and C++20. The reference machine used Apple Clang 21 on arm64. Set CXX to a compiler executable if needed. Supply a fresh results directory.

```sh
python3 -B verify.py
python3 -B replay.py ../PhysX ../planar-results
```

Replay works in a temporary Git archive, verifies the source hashes and reverses the candidate patch there. It compiles the extracted contact code with a 32-thread warp adapter twice, with contraction enabled and disabled. The host adapter masks a shift count, initializes unused lanes, makes one shared EPA flag single-writer and records whether the fallback commits. It aborts if the simplified empty-manifold harness reaches reduction or a prior-contact normal. No engine build or network access is required. A differing CSV fails the comparison and leaves the generated tables for review. Compiler choices may affect the last bits or change a selected face.

## Evidence

| Reconstructed stock witness | Stock minimum, mm | PLANAR046 minimum, mm |
| --- | ---: | ---: |
| 10 mm, link7, frame 135 | −10.991427 | +0.991425 |
| 10 mm, link8, frame 135 | +0.991413, one point | +0.991413, four points |
| 9.999999 mm, link7, frame 140 | −10.419546 | +0.419544 |

Rounded fast-contraction values. Both builds recovered four contacts on all three inputs. `inputs/direct.txt` uses printed local witnesses, relative translation and direction from `inputs/traces.txt` with recorded pose rotations. It assumes a nondegenerate query. The real frame 140 had four prior contacts. Host reconstruction tests face generation with an empty manifold.

The 440 fixed evaluations use 107 poses, plus three extra skew cases with a saved simplex, both hull orders and two contraction policies. The 74 gripper poses include later damaged states. The 33 other poses cover skew, edge, initial corner and other controls. Starting poses in `inputs/fixed.txt` use metres, quaternion xyzw and zero-based vertex indices. In the CSV files, `sat_mm` bounds the separation from vertex projections. `live_pair_min_mm` is the recorded scene-wide minimum for that frame and may belong to another jaw. `sameStock` and `sameV1` compare the count and all 12 binary32 words per contact in order.

| Contraction | Changed by fallback | Inactive, identical count and printed minimum | Inactive, all words identical |
| --- | ---: | ---: | ---: |
| Off | 17 | 203/203 | 203/203 |
| Fast | 2 | 218/218 | 137/218 |

Every activation was on separated gripper faces, within 0.000010 mm of the independent projected gap. No corner control or overlapping pose activated. Both builds leave stock's false negative contacts on some oblique inputs, including the negative-offset corner. No claim of unchanged trajectories follows from these checks. The fast build changed other contact words on 81 inactive inputs. The [native comparison](../README.md) includes the moving corner and the 9.99 and 10.01 mm controls. CUDA resource cost, behavior at other scales and live cache refresh need further tests.

## Upstream notice

Context in the patches comes from PhysX. See PHYSX-LICENSE.md. The upstream source bears the following notices.

Copyright (c) 2001-2004 NovodeX AG. All rights reserved.  
Copyright (c) 2004-2008 AGEIA Technologies, Inc. All rights reserved.  
Copyright (c) 2008-2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.  
SPDX-License-Identifier: Apache-2.0
