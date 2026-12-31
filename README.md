# PhysX #577 · Why a 10 mm plate leaves the gripper

On frame 135, the GPU distance query found **0.99142 mm of clearance**. After face selection and clipping, the contact report showed **10.99143 mm of penetration**. The difference in sign matters. The reported depth spanned the air gap and the full plate thickness before the solver applied the first large impulse.

[Original issue and attachment](https://github.com/NVIDIA-Omniverse/PhysX/issues/577) · [Interactive guides](guides/README.md) · [Tested revision](https://github.com/NVIDIA-Omniverse/PhysX/tree/6dc53585d7db07346f53d0598a5fd3bfdce47d8d) · [Download the complete study](https://github.com/JustAnotherShawn/physx-577-gripper/archive/refs/heads/main.zip)

## Two independent changes

| Change | Recommendation | Evidence |
|---|---|---|
| [GPU contact generation](geometry/planar046.patch) | **Experimental.** The supplied scenes pass, but the plate still ejects under load. | [16 paired runs](geometry/README.md) · [Review the device code](geometry/CODE-REVIEW.md) · [Repeat the test](geometry/REPRODUCE.md) |
| [Runtime correction limit](correction-limit/setter/PhysX-GPU-depenetration-update.patch) | **Recommended for separate upstream review and testing.** Both speed changes worked. We found no regressions in the controls we ran. | [Standalone reproducer and results](correction-limit/README.md) · [Host source check](correction-limit/setter/README.md) |

Apply each change to a clean base. Please retest every proposed change on the target branch. The other patches and models here document experiments, including approaches we rejected.

## Original scenes and a delayed failure

Peak plate displacement over 500 calls of 4 ms on a Windows RTX 3090 using OVPhysX 0.6.4. Each stock and PLANAR046 pair used the same host executable and scene. We verified the GPU module loaded by each process.

| Plate thickness | Stock | PLANAR046 | What changed |
|---|---:|---:|---|
| 9.99 mm | 0.00545 mm | 0.00545 mm | Identical recorded simulation stream |
| 10.00 mm | 1,870.41759 mm | 0.00088 mm | The first reported separation became positive |
| 10.01 mm | 0.00671 mm | 0.00671 mm | Identical recorded simulation stream |
| 9.999999 mm | 109.90439 mm | 0.00088 mm | The delayed false penetration on frame 140 disappeared |

[Measurements](geometry/grips.csv) · [Contact trace](handbook/labs/support/launch.md) · [Release comparison and centre-of-mass swaps](handbook/docs/history.md)

The exact 10 mm case regressed between the tested 0.5.11 and 0.6.3 packages. The neighbouring 9.999999 mm case already failed on 0.5.11. Swapping the loaded centres of mass moved the failure between inputs. This is why changing the thickness by a tiny amount can hide the problem.

### What still fails

In the straight grasp, the first 0.10 N vertical load arrived on frame 250. Both jaws overlapped the plate by roughly half a micrometre at entry. PLANAR046 reported **9.99955 mm** of overlap and the plate left sideways at 1.068 m/s. The narrow retry is limited to separated pairs. We did not capture the internal face ID on that step.

[Two nearby unmodified 10 mm cases](geometry/stockwake/README.md) also ejected on frame 250. The original stock scene had already ejected at 135, so the exact stationary state cannot be compared directly. Four tilted grasp tests still failed as they did on stock. All five impact controls and both yaw histories matched stock, including its existing errors.

[The earlier V5 experiment](findings/SCOPE.md) held the loaded grasps but worsened a moving corner and the −1° yaw energy peak. A [separate refresh experiment](findings/corner-refresh/README.md) improved that corner. The combined approach still needs yaw and load checks.

**Most informative next measurement.** At the first loaded step, record the cache decision, distance witnesses, chosen face IDs, anchors and clipped separations before the first push. The [proposed geometric consistency check](geometry/spec-review/README.md) flags both unloaded false contacts in archived traces. Its behaviour at the loaded step is unverified.

## Runtime correction limit

In a separate box-and-wall test, calling `setMaxDepenetrationVelocity()` after scene insertion changed the getter while the GPU continued to use the previous limit. The two-file host patch requests the GPU update after storing the value. Both builds loaded the same unchanged GPU library.

| Limit switch | First 4 ms correction on stock | After patch | Fixed-speed reference |
|---|---:|---:|---:|
| 3 → 0.1 m/s | 8.997712 mm | 0.394922 mm | 0.394922 mm |
| 0.1 → 3 m/s | 0.394922 mm | 8.997712 mm | 8.997712 mm |

The other six GPU modes and all eight CPU modes matched stock. The dynamic-body and articulation-link callers both compiled. Runtime testing covered a dynamic body only. Please repeat both switches on live links, sleeping bodies and your supported configurations. The original fixed-limit gripper never makes this runtime switch.

## Guides and related work

* [All seven interactive pages](guides/README.md) cover solver tracing, contact construction, prediction, GPU rows and recovery. Download the repository, extract it and open `guides/PhysX-577-Trace-Guide.html` locally. The [three field guides and follow-up](handbook/guides/README.md) can be read directly on GitHub.
* [Frame viewer](geometry/index.html) compares measured separations. Open it locally and jump to 135, 140 and 250.
* [Research handbook](handbook/README.md) includes [hand calculations](handbook/math/edge/REPORT.md), [test procedures](handbook/docs/testing.md), [source history](handbook/labs/support/history/README.md) and [jaw and plate accounting](handbook/docs/reactions.md).
* [Independent findings](findings/README.md) cover premature and withdrawn impulses, sleep, rotation, yaw and impact tests. [Stock sphere controls](findings/stock/EVIDENCE.md) isolate solver behaviour from the convex geometry change.
* [192 supplementary experiments](experiments/README.md) preserve the additional measurements, models, failed attempts and limits encountered along the way.

## Offline verification

From the repository root, with Python 3.11 or later and the standard library, run

```sh
python3 -B verify.py
```

This checks the published file digests and replays calculations from saved observations. A passing verifier reproduces failed tests too. It runs no GPU simulation. For a new native run use the [GPU procedure](geometry/REPRODUCE.md) or [independent correction-limit probe](correction-limit/README.md). The original issue attachment is only needed to reconstruct its derived inputs.

This is an independent simulation study. The [source notices](NOTICES.md) identify the upstream material. The public edition omits workstation paths, team correspondence, binaries and some large raw histories.

Assisted by Codex
