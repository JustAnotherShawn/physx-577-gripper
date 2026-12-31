# PhysX #577 · GPU contact selection on a 10 mm plate

**Experimental patch for review. All five loaded grasp tests failed.** The two unloaded ejections were absent on the tested RTX 3090. A complete fix still needs to preserve support under load.

Assisted by Codex

[Issue #577](https://github.com/NVIDIA-Omniverse/PhysX/issues/577) · [Standalone patch](planar046.patch) · [Reproduce the results](REPRODUCE.md) · [Device review](CODE-REVIEW.md) · [Contact consistency checks](spec-review/README.md) · [Frame viewer](index.html)

On the stock GPU, a contact report implied more than a plate thickness of penetration while the jaws were still about 0.991 mm clear. PLANAR046 retries contact generation when the selected face points the wrong way. In the straight, loaded test the first deep report moved from frame 135 to 250. Testing only the three scenes from the original issue would miss the delayed failure.

## Inspect the recording

Open `index.html` locally for the interactive comparison. Select the straight load and jump to frame 250. The [entry reconstruction](onset/README.md) and [nearby stock controls](stockwake/README.md) show what the bodies looked like immediately before the response.

From this directory run `python3 -B verify.py` with Python 3.10 or newer. It reproduces the recorded numerical comparisons offline, including the failures. See the [host replay](host-replay/README.md) for isolated contact queries, [load audit](loads/README.md) for support and tilt, and [yaw audit](yaw/README.md) for initially intersecting cases. The [reproduction notes](REPRODUCE.md) explain how to restore the omitted scenes and drivers from the original issue attachment.

## Three supplied scenes and one delayed failure

All 500 steps per run used the same host executable and scene within each stock/candidate pair on a Windows RTX 3090. These are maximum distances from the initial plate actor position. The values come from the logged summaries, whose rounding limits resolution. See [measurements](grips.csv).

| Thickness | Stock peak, mm | PLANAR046 peak, mm | Recorded difference |
|---|---:|---:|---|
| 9.99 mm | 0.00545 | 0.00545 | Identical simulation stream |
| 10 mm | 1,870.41759 | 0.00088 | At 135 the reported minimum changes from −10.99143 mm to +0.99141 mm |
| 10.01 mm | 0.00671 | 0.00671 | Identical simulation stream |
| 9.999999 mm | 109.90439 | 0.00088 | Point count already changes at 135. Stock's first report below −5 mm comes at 140 |

Frame numbers start at zero. “Identical simulation stream” here covers the printed GPU header through SUMMARY with normalized line endings. Per-point detail is sampled during initial contact. No byte identity of unreported engine state is implied.

## The critical counterexample

At the end of frame 249 the straight plate is stationary at printed precision. Applying +0.10 N in Z for the first time on frame 250 produces five reported contacts with positive X normals, none with negative X normals, and a departure at **−1.068 m/s in X**. Peak drift over this test reaches 771.344 mm. The same candidate in the unloaded scene stays in place.

| Measurement at the loaded step | PLANAR046 | Earlier geometry V5 |
|---|---:|---:|
| Reconstructed entry overlap, left / right | 0.457 / 0.546 µm | 0.457 / 0.546 µm |
| Reported minimum | −9,999.55 µm | −0.54 µm |
| Sum of impulse magnitudes | 1.32414 N·s | 0.007997 N·s |

The reported value is inside the interval predicted by projecting to the opposite face. The poses after the step have already been affected by the push. They cannot establish the original overlap. [Reconstruction](onset/README.md) uses the entering pose. V5 and PLANAR046 agree on every printed state and load record through 249. The V5 executable has a different hash. Neither the internal cache nor the selected face ID was recorded at 250.

**Did this behavior exist on stock?** Yes, in two nearby 10 mm centre-of-mass configurations. Both start the first loaded step at rest and report −9,999.64 µm, ejecting the plate in the opposite direction at +1.068 m/s. The two outputs repeat the same trajectory. The stock original has already ejected by frame 249. It cannot supply an identical held-state comparison. This establishes a pre-existing failure pattern and leaves the exact branch at 250 unresolved. See [stock comparisons](stockwake/README.md).

## What stayed the same

* The five [moving impacts](impacts.csv) match stock from GPU through SUMMARY, including contact history, binary body records and calculated momentum residuals. At +0.1 mm offset, the response is at frame 118 and peak geometric overlap is 1.662 µm in 60 ms and 7.497 µm in 125 ms. The stock negative-offset anomaly also persists.
* Both [stationary ±1° yaw cases](yaw/planar/comparisons.csv) match stock for every BITS, STATE and CONTACT frame. Peak kinetic energies remain 12.198 and 8.381 J for positive and negative yaw. The severe final intersections also remain. These are deliberately overlapping starts.
* All four [tilted grasps](loaded.csv) at ±0.25° match the stock recorded channels. Both Y starts give deep reports at 140 and both Z starts at 137, before the external load. All five load tests therefore remain failures. The later free pulse verifies response after release. It cannot turn an ejection into a successful grasp.

Overall, 13 of 16 candidate STATE histories match stock. That count includes known bad controls.

## The change and its limits

The patch changes only `physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` on commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. In convex contact regeneration it retries a wrong-facing pair when both witnesses support a unique opposing quadrilateral. It checks that the clipped patch has positive area and consistent positive distances. It leaves the solver, speed settings and integrator untouched.

The retry requires a positive witness distance greater than 32 binary32 epsilons times the scene tolerance length, about **3.815 µm** at the recorded 1 m length. The measured shallow overlap is outside that intended domain. The estimated physical gap does not tell us the precise internal witness distance or whether regeneration ran. The [source review](CODE-REVIEW.md) lists additional contact-position and performance risks.

**Proposed next test.** Replay the pre-load pose, joint velocities and contact cache under a single host, swapping only stock, PLANAR046 and V5 GPU modules. Preserve both loaded and unloaded controls. Record whether the pair refreshed or regenerated, the two support face IDs, GJK witnesses, clipped positions and depths before any impulse. A repair must select a valid nearby support on either side of zero gap and preserve real shallow penetration. Check this before considering another solver change. Do not clamp the reported depth or edit the plate.

## Provenance

The one-file [PLANAR046 patch](planar046.patch) retains its tested SHA-256 `f8063ddb1ac739b589be261e43045eeb794f0508cc3e0c21e0c1d329fae86d6f`. The identical copy in the host comparison keeps its original filename. The diagnostic comment in the patch is unchanged. The two alternatives under `host-replay/comparators` are independent controls applied to clean stock. See the [PhysX notice](PhysX-LICENSE.md), [Apache 2.0 terms](PhysX-Apache-2.0.md) and [upstream notices in the host comparison](host-replay/README.md#upstream-notice). This study covers recorded simulations only.
