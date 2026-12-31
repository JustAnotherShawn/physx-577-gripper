# Reproduction notes

Assisted by Codex

## Offline replay

From the geometry directory, run Python 3.10 or later with assertions enabled.

```sh
python3 -B verify.py
```

The script checks file digests, observed module identities, the 16 recorded scene and host identities, every 500-step state stream and the archived numerical tables. It reruns the yaw and load comparisons, fixed-pose checks, geometry reconstruction and independent stock controls in temporary directories. It never starts the simulator. A successful verifier means the recorded results reproduce, including the failed tests.

* [targets.csv](targets.csv) pins the archived stock logs, scene hashes and executable hashes. All 16 used the listed stock executable. No alternate was needed. Each process had positive live detections of the expected GPU library. See streams for candidate results and stock for the matched records. The unchanged stock runs were archived earlier.
* [build.json](build.json) records the archive, source, compiler, linked object and DLL. The architecture-only build adjustment was common to both arms. The only additional source change against the checked stock configuration is planar046.patch. The original capture manifest digests in `return-manifests.csv` identify the source runs. The public file hashes are in `SHA256SUMS`.
* For gripper, impact and regression, simulation logs retain GPU through SUMMARY with line-feed endings. The common startup loader diagnostic was excluded from the comparison. The observed process module and GPU enablement were checked separately. The yaw startup diagnostic retains its message with local directories replaced. No binaries or device access are required for offline verification.
* The [host replay](host-replay/README.md) is a separate fixed-pose comparison. Follow its README to compile against a local source checkout. Two contraction modes use the same 220 inputs, plus three reconstructed witnesses in each mode. Its alternate patches are isolated controls. Its limits concern that host harness. The present bundle adds native measurements.

## Repeat on a CUDA simulator

The original and modified scene files, attachment, full reporter driver and its CMake project are omitted. Obtain the [original attachment](https://github.com/user-attachments/files/33368362/physx-10mm-repro.zip) from [PhysX issue #577](https://github.com/NVIDIA-Omniverse/PhysX/issues/577). The expected attachment SHA-256 is `96db0b382f107d68b068ca763c4edbbd92dd19778992f9748fdcec8ff65b1dec`. The offline numerical replay above does not require this file.

To restore inputs locally, choose a new directory outside this repository.

```sh
python3 -B fixtures/restore.py PATH_TO_ISSUE_ZIP ../../restored-inputs
```

The script reads only that local attachment. It checks its digest, applies the additions under [fixtures](fixtures/), creates the four gripper inputs, five corner tests, two yaw cases and five loaded starts, then verifies all 16 scene digests in [targets.csv](targets.csv) and five source and build-file pairs in [sources.csv](fixtures/sources.csv). The `.edits` blocks contain only replacement lines with zero-based, half-open line ranges. Each suite has its own host source and original filenames. The two yaw modes share their driver. The drivers are simulation instruments. Rebuilding them on another machine can change binary identity.

1. Start with two clean copies of PhysX commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. Use the Windows OVPhysX 0.6.4 and OVStage 0.2.1.385922 SDKs with the common sample headers and the recorded checked SM86 GPU configuration. Keep the SDK install untouched. For the single-architecture build, apply build/build-config.diff to both copies. In the candidate copy only, run `git apply --check planar046.patch` and `git apply planar046.patch` from the repository root with the patch accessible there. Do not apply V5 or any solver experiments.
2. The configure and build command templates appear in build/01-configure.txt and build/02-gpu-build.txt. Adjust only local paths to the source, CUDA toolkit and separate empty build directories. Use a Windows C++ development shell with CUDA and Ninja. Check the source digests in build.json. Build both GPU libraries. A different compiler or SDK can change binary digests. Preserve each new build and record live module checks for that run.
3. For each suite use its own fixture folder. Configure with `cmake -S ../../restored-inputs/gripper -B build-gripper -DOV_SDK_ROOT=PATH_TO_SDK_PARENT`, then `cmake --build build-gripper --config Release`. Use the equivalent paths for impact, regression, yaw14 and yaw15. The parent holds ovphysx and ovstage. Use the same resulting host executable in both arms, with the freshly built stock or candidate GPU module staged as PhysXGpu_64.dll in separate test runtime directories. Check the DLL actually loaded in each child process. Keep the same CUDA device, runtime libraries, scene and working settings.
4. Launch `ovphysx_simple_gripper.exe PATH_TO_CASE.usda` once per arm and target, preserving filenames exactly. The drivers choose pose and timing from the filename. Clear PX577 overrides except for yaw14 and yaw15, where PX577_EXTRA is 14 or 15 respectively and the scene is original_10.usda. Retain both output streams. Test all 500 calls. Compare GPU enablement, solver and broadphase, geometry, masses and initial state before scoring.
5. The original gripper runs at 4 ms. For regression the host applies +0.10 N in Z on steps 250–299, opens on 310, then repeats the force on 440–489. Compare the prior hold, onset, support, tilt, jaw separation and free response. Inspect per-point contact details only where captured. Impacts use 125 or 250 µs, yaw 100 µs. The supplied scripts pin the archived evidence. Store any new run separately and keep the original manifest intact.

For moving impacts, peak overlap comes from the most negative separating-axis gap across recorded post-step geometries. Energy includes translation and rotation of both bodies. Momentum residual is the norm of the sum of their momenta relative to entry, or to the previous step for the step column. It does not include a claim of conservation for a powered or constrained robot. For grips the full-stream flag compares bytes after the documented normalization. In the loaded table the force-support percentage is meaningful for a seated object. Ejections can produce very large or negative values. Count them as failed grasps.

## What was removed

The public package excludes correspondence, local paths, machine binaries, full build logs and reporter materials. Module observations keep the file name, identity, timing and hashes. Directory names in startup diagnostics and local CUDA paths in the build record are replaced. [capture-digests.csv](capture-digests.csv) maps the original masked yaw and build digests to their public versions. The verifier checks the published bytes and the independently recorded yaw channel digests. Original return and request digests in metadata refer to the source capture only. They cannot independently authenticate omitted files.

The numerical verifier checks the archived summaries against the measurements, including the 846 visible frame-and-arm samples in the dashboard. Run `python3 -B spec-review/check.py` for the contact inequality study alone, `python3 -B loads/test.py` and `python3 -B yaw/test.py` for additional rejection controls. No network calls are needed. Preserve the original line endings on checkout.
