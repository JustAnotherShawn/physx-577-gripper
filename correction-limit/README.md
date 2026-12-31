# Runtime GPU update for maximum depenetration velocity

**Recommended for independent upstream review and testing.** Calling `setMaxDepenetrationVelocity()` after a body enters a GPU scene can change the getter while the simulation still uses the previous value. This standalone dynamic-body test uses [PhysX at the OVPhysX 0.6.4 tag](https://github.com/NVIDIA-Omniverse/PhysX/tree/6dc53585d7db07346f53d0598a5fd3bfdce47d8d) without USD or the gripper scene.

[Two-file host patch](setter/PhysX-GPU-depenetration-update.patch) · [Test program](response/limit_probe.cpp) · [Measurements](response/setter.csv) · [Source checks](setter/README.md)

## Result

The GPU simulation can keep the old correction speed even though the getter returns the requested value. Calling the maximum contact impulse setter with its existing value after changing the speed makes the GPU run match the requested speed.

The [patch](setter/PhysX-GPU-depenetration-update.patch) uses the existing GPU update helper after the CPU store. The host library and its callers must be rebuilt. The same pristine checked GPU library was loaded in both Windows runs.

| Switch | Reference motion | Original GPU motion | Updated GPU motion |
|---|---:|---:|---:|
| 3 to 0.1 m/s | 0.394922 mm | 8.997712 mm | 0.394922 mm |
| 0.1 to 3 m/s | 8.997712 mm | 0.394922 mm | 8.997712 mm |

Values are displacement in the first 4 ms call after the setting changed. All four motion samples for the two affected GPU modes match their requested controls after the patch. The remaining six GPU modes and all eight CPU modes match the original build. [Measured switches](response/setter.csv) include getter values.

## What we would test upstream

We found no regressions in these controls. Runtime coverage was one dynamic box against a static wall with TGS, zero gravity and a 4 ms step on the tested CPU and RTX 3090 configuration. The host check compiled the dynamic-body and articulation-link callers with GPU support both disabled and enabled. It did not run an articulation.

Please repeat both switches and fixed controls on the target branch. Check a live articulation link, a sleeping body after wake, repeated changes, updates before scene insertion and CPU-only builds. Compare motion as well as getter values. Test this patch by itself before evaluating other changes. No setting is switched in the original fixed-limit grip, so the update defect cannot explain its first bad contact.

## Replay the recorded results

From this directory, run `python3 -B response/check_setter.py`. It verifies the patch, driver, source identities and loaded GPU module against both captures, checks all 128 samples and compares the regenerated table with the saved CSV. This replay requires Python only.

## Rebuild the probe

1. Read the [source verification instructions](setter/README.md). Apply the patch from the directory containing physx. The optional host check compiles dynamic-body and articulation-link callers. Runtime coverage here is a dynamic body only.
2. For a Windows checked native build, copy [the C++ probe](response/limit_probe.cpp) into an `in/` subdirectory alongside [the CMake fragment](response/setter.cmake). Include that fragment after the static SDK targets are defined. Use the matching checked GPU DLL for both runs. Build the unmodified static SDK and probe first. Preserve the baseline. Then apply the host change, rebuild the core and callers and relink the probe. No optional stage or scene loader is needed.
3. Run `limit_probe` without arguments on each build. The first 32 LIMIT lines are CPU and the next 32 GPU. The columns are GPU flag, mode, step, getter, position XYZ, linear velocity XYZ and spin magnitude. Each new scene starts with 1 mm clearance and motion toward a wall. The first call leaves about 9 mm overlap. At step 1, modes 1 and 5 change only the speed. Modes 3 and 7 also rewrite the same maximum contact impulse. Modes 0 and 4 are fixed references. Modes 2 and 6 rewrite only the same impulse.
4. Preserve the new logs separately. Check the observed loaded GPU module, compare each four-sample trajectory against its fixed-speed reference and compare the two executable builds. The archived hashes describe the recorded build only. No binaries are distributed.

Assisted by Codex
