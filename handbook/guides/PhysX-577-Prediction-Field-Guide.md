# PhysX 577 · Engine prediction field guide

## What the engine predicts

In this fixture the engine creates contacts across the summed offset. The extended Temporal Gauss–Seidel solver then projects each point’s relative motion as it integrates the position passes. Live queries confirmed persistent contact manifolds and GPU dynamics, with both swept and speculative CCD off for the tested actors. The fixed articulation base also skips the floating-root centre-of-mass correction. These mechanisms have distinct gates and evidence.

In the 830–835 µs restart step the near right row begins 5.225651 µm clear. Its signed bias coefficient is −12,800,000 s⁻¹. At position pass 18 the updated clearance is 0.095119 µm. The normal speed is −3.90605 m/s, bias −1.21752 m/s and impulse increment 0.064025 N·s. The final accumulated value is 2.676864 N·s. This pass index marks an internal solver decision. It does not establish an exact physical impact time.

## Distinct findings

1. At original frame 135 the stock contact generator supplies four incorrect negative gaps before the solver responds. The system is already receiving the wrong geometry.
2. In the later fresh-frame-137 restart a standalone correction-speed change can be visible in the getter and absent in the GPU row. A second, same-value setter changes the outcome. This points to the host-to-GPU refresh route. Queue membership itself has not been directly printed.
3. Joint speed limits strongly affect the second push at 835 µs. Disabling drive effort alone barely changes it. The controls are diagnostic experiments. There is no proposed change to production settings.

## Device check

### What changed at the second push?

At 835 µs, mode 4 read back the plate limit as **0.1 m/s** on the host. The GPU still used **3 m/s** in every remaining recorded step. Mode 6 made the same request and additionally set the maximum contact impulse to its existing value. The GPU then used 0.1 m/s on that step, and the right normal impulse fell from 1.26315 to 0.12127 N·s.

| Mode | Action | GPU limit at 830 / 835 µs, m/s | Right impulse at 830 / 835 µs, N·s | Left impulse at 830 / 835 µs, N·s |
|---|---|---|---|---|
| 0 | No change | 3 / 3 | 2.676864 / 1.263152 | 2.379533 / 1.581160 |
| 4 | Plate cap only at 835 | 3 / 3 | 2.676864 / 1.263152 | 2.379533 / 1.581160 |
| 6 | Cap and same-value impulse setter at 835 | 3 / 0.1 | 2.676864 / 0.121268 | 2.379533 / 0 |
| 3 | Cap and same-value impulse setter at 830 | 0.1 / 0.1 | 1.101090 / 0.019585 | 0 / 0.001746 |

These are two successive 5 µs steps, numbered 19 and 20. Each entry sums the final accumulated normal impulses in that jaw’s contact rows. The sign of normal X identifies the side in this nearly aligned fixture. The device stores negative speed caps. Endpoint 0 stayed at −3 m/s. Endpoint 1 supplied the changed cap. The prepared pair value was the larger signed value in all 368 point records. The normal solve used the same signed value.

The observed difference is consistent with an update being queued by the second setter. The capture establishes which cap the row received. It does not directly trace host queue membership or prove the outcome for other scenes.

## Where the response came from

In mode 0 the right row first accumulated a positive impulse 1.328125 µs into step 19 and 0.390625 µs into step 20. These are solver pass times. Neither is a continuous collision timestamp. The right bias reached its +3 m/s ceiling on 33 normal-row visits in step 19. In step 20 its peak was +2.47410 m/s. Both steps also involved the opposite jaw.

During step 19 the summed link 1 drive increments were −0.000500 N·s. The two joint speed-limit increments summed separately to −2.545906 and +2.546393 N·s. The mimic impulses summed to +0.143768 N·s on each geared coordinate. Those quantities act in different joint coordinates and include repeated solver corrections. Adding their magnitudes to a world contact impulse would double-count coupled reactions. The separate L hook had no records. J reported the before-static speed-limit branch on every recorded pass.

## What was checked

- The same scene and executable were used across all four modes. The live checked diagnostic DLL matched its expected digest in each ROW process. The paired PUSH runs used checked V5 without J577.
- Each capture yielded 23 measured steps, four prepared points per step and 65 visits per point. All four matched the corresponding PUSH prefixes exactly for STATE, CONTACT, BITS, PUSH, RESTART, INTERVAL and ENDSTEP. This covers the 23-step prefix only.
- Three device messages crossed host records. Mode 0 had a split warm-up J line. Mode 3 had a split M and J during step 0. The checker rejoins captured fragments before reading the control comparison. No reference value is inserted.
- Device records do not carry a host step number. The checker groups them by P records, verifies the row sequence and matches each group’s four separations to its host contact set within 5.1 nm. Early groups in modes 3 and 6 span output boundaries. Steps 2–21 appear in the following host interval. Step 22 appears after ENDSTEP 22. All expected A, N, R, F, V, P, J and M records are accounted for.
- Across 23,920 N visits, the clamped separation, bias speed, normal speed, projected total and increment match binary32 arithmetic from their logged inputs. All trial changes also match when the velocity product is rounded before the final multiply-subtract. The largest difference using straight double arithmetic was 0.00000763 N·s or less. This checks arithmetic consistency without identifying machine instructions.
- Summed device normal totals agreed with the printed contact vector magnitudes within 0.000000426 N·s on each side. Tangential impulses have a separate channel. The paired friction update, joint increment sum and hard mimic equation were checked in the original trace analysis.

## Independent native setter check

The two-box control uses a checked static CPU core and the same pristine GPU DLL before and after a CPU-only change. The host setter now calls `gpu_updateBodySim` after storing the signed value. At step 1 the original GPU control retained the prior response on a standalone update. The isolated fix matches the refreshed comparison for all four steps in both directions. All CPU and the other six GPU modes are unchanged between builds.

| Mode | Getter m/s | CPU baseline mm | GPU baseline mm | CPU patched mm | GPU patched mm |
|---|---|---|---|---|---|
| 0 | 3.0 | 49.997766 | 49.997717 | 49.997766 | 49.997717 |
| 1 | 0.1 | 41.394979 | 49.997717 | 41.394979 | 41.394927 |
| 2 | 3.0 | 49.997766 | 49.997717 | 49.997766 | 49.997717 |
| 3 | 0.1 | 41.394979 | 41.394927 | 41.394979 | 41.394927 |
| 4 | 0.1 | 41.394979 | 41.394927 | 41.394979 | 41.394927 |
| 5 | 3.0 | 49.997766 | 41.394927 | 49.997766 | 49.997717 |
| 6 | 0.1 | 41.394979 | 41.394927 | 41.394979 | 41.394927 |
| 7 | 3.0 | 49.997766 | 49.997717 | 49.997766 | 49.997717 |

The values are the centre X after the first correction step. Modes 1 and 5 switch the cap alone. Modes 3 and 7 add a second same-value property write. Inspect all four native steps. The patch is an isolated diagnostic result. It does not change face selection in the initial grip.

## Velocity iteration control

| Request | Right N·s | Energy at 840 µs (J) | At 845 µs (J) | At 12 ms (J) |
|---|---|---|---|---|
| Unchanged | 1.263152 | 3.829242 | 5.418810 | 0.283520 |
| 1 | 1.263152 | 3.829242 | 5.418810 | 0.283520 |
| 2 | 1.262821 | 3.735644 | 5.372551 | 0.288318 |
| 4 | 1.254915 | 3.576053 | 5.287440 | 0.168423 |
| 8 | 1.218092 | 3.323845 | 5.139442 | 0.270659 |
| 16 | 1.102186 | 2.943296 | 4.902116 | 0.135497 |
| 32 | 0.837177 | 2.358298 | 4.538408 | 0.117721 |
| 64 | 0.373770 | 1.507331 | 3.987375 | 0.281243 |
| 128 | 0.158570 | 1.395771 | 3.914986 | 0.234707 |

The plate iteration request changes at 835 µs, then resets at 840 µs. Short device runs confirm 1, 8 and 64 velocity iterations while preserving 64 position iterations. The lower 840 µs energy does not establish convergence over subsequent steps.

## Per-point records

The wider investigation recorded 218 measured extended-contact rows, each with 65 recorded passes. These measurements used separate P577 diagnostic builds. For this extract see [the measured normal rows](evidence/ledger/normal-rows.csv) from the J577 diagnostics.

## LEVEL controls

| Mode | Plate limit m/s | Drive k | Jaw speed limit m/s | 830 N·s | 835 N·s | Speed at 12 ms | Spin at 12 ms |
|---|---|---|---|---|---|---|---|
| 0 | 3.0 | 400 | 0.1 | 2.676864 | 1.263152 | 0.561865 | 4.315866 |
| 1 | 0.1 | 400 | 0.1 | 2.676864 | 0.121268 | 0.366102 | 2.981776 |
| 2 | 0.5 | 400 | 0.1 | 2.676864 | 0.143655 | 0.551024 | 4.328056 |
| 3 | 1.0 | 400 | 0.1 | 2.676864 | 0.144753 | 0.555008 | 4.387448 |
| 4 | 1.5 | 400 | 0.1 | 2.676864 | 0.164381 | 0.566481 | 4.433365 |
| 5 | 2.0 | 400 | 0.1 | 2.676864 | 0.518603 | 0.767863 | 6.526757 |
| 6 | 2.5 | 400 | 0.1 | 2.676864 | 0.891311 | 1.029524 | 8.712679 |
| 7 | 3.5 | 400 | 0.1 | 2.676864 | 1.263152 | 0.561865 | 4.315866 |
| 8 | 3.0 | 400 | 0.1 | 2.676864 | 1.263152 | 0.561865 | 4.315866 |
| 9 | 3.0 | 0 | 0.1 | 2.676864 | 1.263147 | 0.533442 | 4.092711 |
| 10 | 3.0 | 400 | 100.0 | 2.676864 | 0.000000 | 0.167030 | 20.670774 |
| 11 | 3.0 | 0 | 100.0 | 2.676864 | 0.000000 | 0.483619 | 22.305498 |
| 12 | 0.1 | 0 | 100.0 | 2.676864 | 0.022668 | 0.480574 | 22.233995 |

The impulse columns sum right-side printed normal magnitudes during five-microsecond intervals. Their labels identify the start time in µs. Speed is in m/s and spin in rad/s. The jaw designation follows the observed direction of the contact normal and the reconstructed geometry. Printed normals exclude the tangential constraints.

## How to follow a symptom

### Did prediction create the false overlap?

Start at the measured clearance. Check the cached contact, initial witness, selected face and clipped separation before the solver receives the point.

[Check the active prediction mechanisms](#live) → [Separate a bad gap from a predicted impulse](#disagreement) → [Route the actual geometry pair](#np-dispatch) → [Read the cooked hull and simulation distances](#np-layout) → [Schedule refresh, conditional search and output](#np-launch) → [Refresh each anchor in the second shape’s frame](#np-refresh) → [Decide whether relative motion warrants a new search](#np-invalidate) → [Bound separation and construct a witness pair](#np-gjk) → [Resolve overlap and inconsistent directions with EPA](#np-epa) → [Insert the direct witness before clipping](#np-seed) → [Rank the hull planes around each witness](#np-selector) → [Select the reference face and orient the contact normal](#np-reference) → [Construct clipped points from vertices and crossing edges](#np-clip) → [Reduce the contact set and commit local anchors](#np-reduce) → [Separate cached anchors from the current output count](#np-persist) → [Filter world points and reserve contact storage](#np-emit) → [Resolve the patch in solver preparation](#np-handoff) → [Predict closure for a positive gap](#pred-activation) → [Determine when a prediction first produces a push](#pred-project)

### Why does the solver act before touch?

Follow a point that has positive separation but is closing rapidly. Find the first pass on which the projected impulse becomes positive.

[Check the active prediction mechanisms](#live) → [Set the base detection distance for each shape](#bounds-offset) → [Filter world points and reserve contact storage](#np-emit) → [Identify the interval each prediction uses](#pred-clocks) → [Follow a finger contact to the extended solver](#pred-routing) → [Separate the preparation state from the evolving state](#pred-state) → [Project motion at the actual contact point](#pred-arms) → [Measure how a unit impulse changes closing speed](#pred-response) → [Predict closure for a positive gap](#pred-activation) → [Gate restitution over the whole step](#pred-bounce) → [Estimate which parallel copies need impulse response](#pred-references) → [Advance the signed gap inside a solver pass](#pred-advance) → [Determine when a prediction first produces a push](#pred-project) → [Find the first nonzero update](#passes) → [Remove overlap bias without rewinding the pose](#pred-velocity) → [Connect the last row value to the next outer step](#pred-report)

### Did the requested correction limit arrive?

Compare the public getter with both device endpoints, the signed header value and the accepted change. Verify the effect of a second setter.

[Isolate the stale GPU correction limit](#refresh) → [Reproduce the stale update with two boxes](#native) → [Check whether a changed speed cap reached the GPU](#pred-cap-upload) → [Dispatch the free plate and the linked fingers](#motion-launch) → [Separate the preparation state from the evolving state](#pred-state) → [Measure how a unit impulse changes closing speed](#pred-response) → [Predict closure for a positive gap](#pred-activation) → [Determine when a prediction first produces a push](#pred-project) → [Track an outer-step forecast into friction support](#pred-friction) → [Connect the last row value to the next outer step](#pred-report) → [Match a printed row to a host interval](#match)

### Why is there another push five microseconds later?

Follow joint limits and contact motion from interval 19 into interval 20. Compare synchronized device and host records.

[Match a printed row to a host interval](#match) → [Find the first nonzero update](#passes) → [Predict the next drive effort from relative travel](#pred-joint) → [Test a joint limit one substep ahead](#pred-limits) → [Carry a correction across the two jaws](#pred-mimic) → [Distinguish explicit 1D rows from contact rows](#pred-joint-row) → [Advance the signed gap inside a solver pass](#pred-advance) → [Determine when a prediction first produces a push](#pred-project) → [Track an outer-step forecast into friction support](#pred-friction) → [Propagate a contact response before advancing the jaw](#pred-link-motion) → [Remove overlap bias without rewinding the pose](#pred-velocity) → [Separate drive effort from the joint speed limit](#limits) → [Change one interval’s velocity passes](#iterations)

### Does the engine recompute geometry?

Trace the previous anchors and movement thresholds that permit the solver to reuse a patch. Check the current count separately.

[Pass the distance budget to contact generation](#bounds-pair) → [Bind a pair to its contact manager and output slot](#np-manager) → [Initialise the persistent contact manifold](#np-pcm) → [Refresh each anchor in the second shape’s frame](#np-refresh) → [Decide whether relative motion warrants a new search](#np-invalidate) → [Assemble the convex search in B space](#np-scratch) → [Choose the GJK seed and search direction](#np-simplex) → [Bound separation and construct a witness pair](#np-gjk) → [Resolve overlap and inconsistent directions with EPA](#np-epa) → [Insert the direct witness before clipping](#np-seed) → [Reduce the contact set and commit local anchors](#np-reduce) → [Separate cached anchors from the current output count](#np-persist) → [Distinguish touch changes from patch-count changes](#np-events) → [Resolve the patch in solver preparation](#np-handoff)

### Which CCD mechanisms are eligible?

Follow candidate bounds and flags, then inspect the speculative and sweep paths separately. The live gripper disables both forms of CCD.

[Check the active prediction mechanisms](#live) → [Identify what the engine can predict in this scene](#bounds-evidence) → [Select the broad phase independently of the solver](#bounds-dispatch) → [Refresh the host shape pose and its uninflated bounds](#bounds-host) → [Compute GPU world bounds from the current shape pose](#bounds-gpu) → [Expand the intervals used to find overlapping pairs](#bounds-sap) → [Pass the distance budget to contact generation](#bounds-pair) → [Distinguish speculative margins from swept CCD](#ccd-flags) → [Estimate a conservative motion allowance per shape](#ccd-rigid) → [Evaluate moving links separately from their root](#ccd-articulation) → [Follow an updated distance into both GPU consumers](#ccd-transfer) → [Gate a second broad phase on actual displacement](#ccd-sweep) → [Estimate which candidate could hit first](#ccd-toi) → [Refine the candidate with a convex shape sweep](#ccd-refine) → [Apply a sweep response and decide whether to search again](#ccd-passes)

### Which pose and velocities feed the next step?

Separate the input transform, unconstrained velocities, fixed-base motion and integrated pose. The free plate and moving links have different updates.

[Start one simulation interval](#motion-submit) → [Derive prescribed motion from a kinematic target](#motion-kinematic) → [Convert accumulated forces and impulses into motion inputs](#motion-effort) → [Dispatch the free plate and the linked fingers](#motion-launch) → [Form the dynamic rigid body’s unconstrained velocity](#motion-rigid) → [Convert angular motion into solver coordinates](#motion-inertia) → [Build each finger’s incoming velocity from the joint tree](#motion-links) → [Assemble link inertia, damping and force terms](#motion-bias) → [Propagate inertia up the tree and accelerations back down](#motion-forward) → [Decide when an external load changes velocity](#motion-substeps) → [Propagate a contact response before advancing the jaw](#pred-link-motion) → [Update the plate pose and the next projected displacement](#pred-rigid-motion) → [Accumulate the motion that advances each pose](#motion-poses) → [Test the guard on predictedCOM](#motion-com) → [Commit corrected state for the next simulation call](#motion-publish)

### Why push a point that is already separating?

Inspect the measured sign of the normal velocity, negative gap, bias cap and target before deciding whether an increment is expected.

[Isolate the stale GPU correction limit](#refresh) → [Separate the preparation state from the evolving state](#pred-state) → [Predict closure for a positive gap](#pred-activation) → [Gate restitution over the whole step](#pred-bounce) → [Separate a spring forecast from rigid gap correction](#pred-compliant) → [Check whether a changed speed cap reached the GPU](#pred-cap-upload) → [Determine when a prediction first produces a push](#pred-project) → [Remove overlap bias without rewinding the pose](#pred-velocity) → [Connect the last row value to the next outer step](#pred-report)

## Reading the chapters

This version follows the pinned source revision `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. The order is a reference, since tasks, branches and multiple solver passes do not form a single serial call chain. Each range opens the indexed file. Names are static matches and include unobserved alternatives. Use the live flags and GPU capture to decide which branches were executed in a particular experiment.

## Diagnostics

<a id="live"></a>

### 01 · Check the active prediction mechanisms

The captured engine can act across a small positive gap with both types of CCD switched off.

**Reads**  
Scene flags · solver type · Body flags · both links and plate · Body and articulation iteration counts · Shape contact and rest offsets

**Writes or changes**  
Effective contact envelope · Applicable engine paths · Quantities to trace at the row

The live 10 mm gripper diagnostic queried the scene and actors after setup. GPU dynamics and persistent contact manifolds were on. Scene swept CCD was off. The plate and both jaw links had swept CCD and speculative CCD off. The articulation base was fixed. The plate and the articulation each requested 64 position passes and one velocity pass.

Each shape returned contact offset 0.000555555627 m and rest offset zero. The summed contact distance is about 1.111111 mm. PhysX explicitly describes predictive enforcement in the shape API. This permits preparing rows while two objects are slightly apart. The solver decides how much impulse each should carry.

In the measured fixture there are several distinct operations to follow. Contact generation decides whether a separation is available. Preparation converts the separation into coefficients. The temporal solver accounts for relative displacement and velocity changes on each pass. The published impulse is a final accumulated value.

| Condition | Effect or alternative |
|---|---|
| Small positive gap inside the combined offset | A candidate can survive contact processing. Check face choice, persistence and the row target before predicting motion. |
| Speculative CCD flag set on an eligible endpoint | Look for velocity or rotation expansion in the contact distance path. This was off in the diagnostic. |
| Swept CCD enabled | Also check the scene, pair and body gates. No swept time of impact was measured in this fixture. |
| A fixed articulation base | The free-root centre-of-mass correction does not execute. Individual links still move. |

**What to check**  
Check the live values in the evidence panel. The original uninstrumented logs lack some of these getters. The diagnostic uses the same original_10 scene with measurement code added.

- [`physx/include/PxShape.h` L352–370](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxShape.h#L352-L370) · Predictive enforcement and contact offset

- [`physx/include/PxRigidBody.h` L80–107](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxRigidBody.h#L80-L107) · Body CCD flags

<a id="disagreement"></a>

### 74 · Separate a bad gap from a predicted impulse

The first stock jump already has a negative separation at the entrance to the constraint solver.

**Reads**  
Continuous GRASP · stock 10 mm · Preparation separation per point · Link and plate positions just before the step · Face-selection witness and clipped points

**Writes or changes**  
Which stage first disagrees · Separate count and load per row · Compare stock and V5 under the same drive

At frame 135 the independently reconstructed minimum clearance is +0.99142 mm. The measured stock contact seed is about +0.991424 mm. Clipping gives a minimum of −10.991426 mm. The diagnostic GPU build with the unmodified stock contact generator prepares five rows, one positive and four deeply negative. Two negative rows take positive impulse on the first position pass. The correctly separated point remains unloaded. The solver is already receiving erroneous geometry.

The V5 diagnostic prepares eight positive gaps at frame 135 and none of the eight gets a positive normal impulse. At frame 144 its smallest gap is roughly 1.6 µm and a positive impulse appears during the position iterations. This is a separate prediction example with a valid small gap.

At stock frame 136 the left box actually overlaps by 10.56925 mm. Keep this later physical state separate from the fabricated penetration at 135. At 139 the stock initial contact seed is −21.14325 mm and clipping instead returns a positive point. The reversal of sign can run in both directions.

| Condition | Effect or alternative |
|---|---|
| Seed agrees with the geometric check but the clipped points do not | Inspect the candidate planes, orientation, clipping and retained manifold. Changing the solver cannot recover a discarded feature. |
| Prepared gap is positive and agrees with geometry | Check relative normal speed and accumulated motion. A later pre-contact impulse can be consistent with predictive enforcement. |
| Changing the contact generator changes point order or support extent | Recheck velocity and spin as well as depth. V5 is an experimental modification. |

**What to check**  
The initial stock and V5 comparison uses traced checked builds paired with the original clean trajectories. The seed-to-clip association comes from the pose-matched jawtrace table. The two pushes in WINDOW use a different history.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L588–699](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L588-L699) · Candidate face selection
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L716–729](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L716-L729) · Load point and separation
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L773–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L773-L829) · Preserve gap and scale bias
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L481–520](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L481-L520) · Use the prepared row

<a id="passes"></a>

### 75 · Find the first nonzero update

Read a particular prepared point all the way through its 64 position passes and final velocity pass.

**Reads**  
5 µs interval · 830 to 835 µs · Nearer right point · gap 5.225651 µm · Normal velocity and relative displacement · Previous applied impulse

**Writes or changes**  
Updated gap on each pass · Trial and accepted impulse · Turn-on pass · Final accumulated normal impulse

The first position pass starts from the prepared positive gap of 5.225651 µm. Its coefficient is −12,800,000 s⁻¹ because each position pass spans 78.125 ns. The uncapped product is about −66.8883 m/s. Relative normal speed at that row is −4.012516 m/s. The trial change is negative, and accumulated impulse cannot go below zero.

On pass 18 the updated gap has fallen to approximately 0.095119 µm. The normal velocity is about −3.90605 m/s. The row now admits roughly 0.064025 N·s. This is the first positive update at a solver clock of 1.328125 µs within the step. The final value after 65 passes is 2.676864 N·s. In the next 5 µs interval the near row begins at 0.242842 µm and first gains impulse on pass 6.

A whole-step linear extrapolation can be useful for orientation. It does not replace the evolving displacement, angular terms or other rows. The onset is an iteration of the simulation. It is not a continuous collision timestamp.

| Condition | Effect or alternative |
|---|---|
| Trial < −old | Accept only enough negative increment to reduce the running total to zero. |
| Trial within the feasible interval | Add the increment to the old accumulated value. Apply only its change to the two responses. |
| Final velocity iteration | Check the different minimum penetration and unchanged position clock. The last impulse may differ from the one that supplied earlier displacement. |

**What to check**  
Choose mode 0, step 19 and pass 18 in the [normal-row table](evidence/ledger/normal-rows.csv). Compare the same row at passes 1, 17, 18, 64 and 65. Match the point by signed normal and gap because row order changes.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L772–799](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L772-L799) · Positive-gap coefficient
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L454–474](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L454-L474) · Previous total and response
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L480–520](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L480-L520) · Current motion, bias, projection and writeback

<a id="refresh"></a>

### 76 · Isolate the stale GPU correction limit

Two runs have the same incoming state and the same public 0.1 m/s setting. Their device headers differ after one additional same-value setter.

**Reads**  
PUSH modes 4 and 6 at 835 µs · Plate max depenetration velocity · Existing maximum contact impulse · Link and body header values

**Writes or changes**  
Signed cap in each endpoint · Signed bound in the prepared header · Per-pass bias and correction · Second normal impulse

Mode 4 writes the plate correction speed to 0.1 m/s. The CPU getter reports 0.100000001. Device preparation still sees −3 at both endpoints, and the solver sees a signed bound of −3. The second right-side impulse equals the baseline at 1.263152 N·s.

Mode 6 performs the same cap write and also sets maximum contact impulse to its existing value. The paired input at the second step is matched. Device preparation now reads −0.1 from the changed endpoint, and the bound becomes −0.1. The second right-side impulse falls to 0.121268 N·s. Mode 5 performs only the unchanged maximum-impulse write and matches the clean baseline.

The signed setter stores directly in the low-level core. The maximum-impulse and offset-slop setters each also call gpu_updateBodySim. This difference is consistent with an omitted GPU refresh on a standalone cap change. The observed header discrepancy is direct evidence. Identifying the exact missing internal queue event still requires tracing the update lists.

| Condition | Effect or alternative |
|---|---|
| Mode 0 or 4 | Both device headers remain at −3. Mode 4 differs at the public getter. |
| Mode 6 | Change the cap at 835 µs together with the unchanged impulse setter. The first push stays matched. |
| Mode 3 | Make that same paired change at 830 µs. The first push now differs, so the next step begins with a different gap. |
| Slop written back to its original value | Modes 7 and 8 provide separate uninstrumented refresh controls. They lack the J577 header prints. |

**What to check**  
Trace the CPU store, queued index, packed W field, device scatter, both prepared operands and the solver header with one body index and step. Keep the existing-value setter as a diagnostic control. The observation does not justify a production workaround.

- [`physx/source/physx/src/NpRigidBodyTemplate.h` L830–848](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L830-L848) · Public correction-speed setter and getter
- [`physx/source/simulationcontroller/include/ScBodyCore.h` L61–65](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/include/ScBodyCore.h#L61-L65) · Signed store in the body core
- [`physx/source/physx/src/NpRigidBodyTemplate.h` L851–883](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L851-L883) · Impulse limit and contact slop setters
- [`physx/source/simulationcontroller/src/ScBodyCore.cpp` L454–465](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodyCore.cpp#L454-L465) · Both setters notify the GPU simulation
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L632–642](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L632-L642) · Take the larger signed value
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L675–685](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L675-L685) · Store the pair bound
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L484–500](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L484-L500) · Use the bound on each pass

<a id="limits"></a>

### 77 · Separate drive effort from the joint speed limit

The second impulse couples to the jaw constraints. Use the parameter sweep to distinguish drive and speed effects.

**Reads**  
LEVEL at 835 µs · Plate cap · Joint stiffness, damping and maximum force · Slider speed limits · Contact order and CFM

**Writes or changes**  
Printed second normal impulse · Velocity-limit increments · Matched motion at 1 and 12 ms

In the clean control the drive stiffness is 400, damping 80, maximum force 100 and both speed limits 0.1 m/s. The scene contact-last flag reads zero. Both links report a constraint force mixing scale of 0.025. In LEVEL, each plate limit write is followed by the same-value contact impulse setter. Every arm matches the incoming controls through 835 µs.

Turning the drive off alone changes the second inferred right impulse only from 1.263152 to 1.263147 N·s. Raising both speed limits to 100 m/s gives zero printed right normal impulse for that interval in modes 10 and 11. Combining high speed limits, no drive and a 0.1 m/s plate cap in mode 12 instead gives 0.022668 N·s. The controls interact.

The baseline device replay shows large opposing velocity-limit increments on the two internal links. These are joint-space quantities and cannot be added directly to the reported world-space normal impulses. Check the response mapping, mimic coupling, order and final state before interpreting energy or attribution.

| Condition | Effect or alternative |
|---|---|
| Modes 0 through 7 | Change the plate limit with an update notification. The 3.5 m/s setting cannot increase a two-body bound above an unchanged 3 m/s jaw limit. |
| Modes 8 and 9 | Rewrite the existing drive and speed parameters, or disable the drive while leaving the speed limits low. |
| Modes 10 through 12 | Raise the two slider limits. Compare drive on and off, then the extra smaller plate cap. These runs only provide host measurements. |

**What to check**  
Use device J and M records to examine the active drive, mimic and speed increments in ROW. LEVEL has its own clean GPU library. A final zero normal impulse alone does not exclude transient work in earlier passes.

<a id="match"></a>

### 78 · Match a printed row to a host interval

GPU printing is buffered. Assign events by row order, gap, normal and final impulse before interpreting a frame.

**Reads**  
Raw J577 output · binary32 fields · P, N, R, A, F, V, J and M records · PUSH uninstrumented counterparts · INTERVAL and ENDSTEP labels

**Writes or changes**  
23 grouped calls per mode · Matched controls and numeric replay · Source links into instrumented diffs

The short captures contain six startup joint groups before the measured work. A step has four preparation records here. Check the two normal directions and signed point separations against the four reported contacts. On these runs the device prints often appear under the following host interval. The last records may flush after the last ENDSTEP.

The device capture covers four 23-step runs. The audited normal-row calculation was reproduced from 23,920 binary32 trial records. Some host and device text interleaved. The audit separates observed fragments before validating the host channel digests. The evidence folder preserves sanitized logs and the audit. No missing numeric value is taken from an uninstrumented run to construct the device view.

P577 captures are a different diagnostic build with a smaller field set. They include the live flag queries, continuous stock and V5 gripper comparisons and RATE and STICK checks. Selected rows are identified by contact sequence and separation. Do not equate P577 record positions or print timestamps with J577 host frames.

| Condition | Effect or alternative |
|---|---|
| Data arrives after ENDSTEP | Check the next print burst and final flush. An adjacent host marker is insufficient to identify the device step. |
| Multiple points share the same normal | Use separation, point index, batch, time and final accumulated impulse. Mark ambiguous matches explicitly. |
| A runtime channel changes | Treat the trace as a separate trajectory and identify the first difference. Only matched intervals support direct comparison. |

**What to check**  
Inspect run-checks.csv, steps.csv and the decoder in the kit. L records were absent in these captures. The active joint limit increment is in J.

<a id="native"></a>

### 79 · Reproduce the stale update with two boxes

The native SDK test removes USD, the robot, the patched narrow phase and the CUDA print probes. Only the CPU setter implementation changes between builds.

**Reads**  
1 kg dynamic box and static wall · Initial centre X 51 mm · initial speed −2.5 m/s · 4 ms step · zero gravity · Correction speed 3 or 0.1 m/s · Same pristine checked GPU library

**Writes or changes**  
Public getter before each result · Box pose, linear velocity and angular speed · Control versus fixed transitions · Host-to-device refresh path

The wall ends at X = 0. Both boxes have half-width 50 mm. The dynamic box starts 1 mm clear, outside the 0.1 mm summed contact range. During step 0 it travels 10 mm toward the wall. At centre X ≈ 41 mm it overlaps by about 9 mm. Step 1 therefore exercises a real correction without the original false-face event.

The test switches the correction limit in either direction between two steps. The old setter only writes the signed value in the CPU body core. In the isolated patched build the setter also calls `gpu_updateBodySim(*this)`. That helper checks for an attached simulation body and queues an update through the current scene under GPU support. For this free rigid body the GPU controller records a body index and the packing path reads the latest signed value.

Compare the cap-only arms with the corresponding always-low and always-high controls within each backend. The trajectory comparison includes position, all velocity components and angular speed. The source diff changes the declaration and implementation only. The GPU binary is identical between builds. This test is independent of contact-face ranking and does not repair the malformed contact in frame 135.

| Condition | Effect or alternative |
|---|---|
| Modes 0–3 | Start at 3 m/s. Modes 1 and 3 lower the limit to 0.1 just before step 1. |
| Modes 4–7 | Start at 0.1 m/s. Modes 5 and 7 raise the limit to 3 before step 1. |
| Mode bit 1 set | Reapply the existing maximum impulse. Modes 2 and 6 test notification alone. Modes 3 and 7 combine it with the limit change. |
| Body is already queued | The updated-body bitmap suppresses duplicate queue entries. A later staging operation can still read the current CPU value. |
| No attached simulation body | The helper returns without a simulation update. Initial actor insertion supplies its own data. |

**What to check**  
Use position as well as speed. A correction applied during the position passes can move a box almost 9 mm even when its final X velocity is near zero. Compare CPU and GPU against their own controls at matched steps.

- [`physx/source/physx/src/NpRigidBodyTemplate.h` L830–847](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L830-L847) · Set and read the signed value
- [`physx/source/simulationcontroller/include/ScBodyCore.h` L61–67](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/include/ScBodyCore.h#L61-L67) · Pristine inline assignment
- [`physx/source/simulationcontroller/src/ScBodyCore.cpp` L15–24](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodyCore.cpp#L15-L24) · GPU helper and attached body check
- [`physx/source/simulationcontroller/src/ScBodyCore.cpp` L454–465](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodyCore.cpp#L454-L465) · Neighboring property setters
- [`physx/source/simulationcontroller/src/ScScene.cpp` L3018–3023](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L3018-L3023) · Forward body update
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L472–482](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L472-L482) · Dispatch rigid or articulation update
- [`physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp` L750–758](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp#L750-L758) · Deduplicate the queued index

<a id="iterations"></a>

### 80 · Change one interval’s velocity passes

Keep the 64 position iterations fixed. Change the requested velocity count only in the second five-microsecond step.

**Reads**  
Original V5 · plate iteration settings · Link settings held at 64 and 1 · Incoming state at 835 µs · Measured velocity pass counts

**Writes or changes**  
Normal impulse totals · Reported post-step energy of the plate · Effect of resetting the limit · Energy at common later times

Unmodified mode 0 and a same-value write in mode 1 agree. Requests for 1, 8 and 64 velocity passes are independently confirmed in the short device records. All three use 64 position passes. The steps immediately before and after each use one velocity pass.

At 840 µs plate kinetic energy is 3.82924 J with one velocity iteration, 3.32384 J with eight and 1.50733 J with 64. The right normal sum falls from 1.26315 to 0.37377 N·s between 1 and 64. The host-only 128 request reaches 1.39577 J at that instant, then 3.91499 J at 845 µs after the setting is restored.

Velocity passes change the velocity and constraint totals. The position already accumulated for this step follows its own path. A lower energy reading on a single frame does not establish convergence across the trajectory. Plate energy excludes the drives, link motion and the other body.

| Condition | Effect or alternative |
|---|---|
| Mode 0 | Keep the previous counts untouched. |
| Mode 1 | Set the same value explicitly. Check for a side effect from the setter itself. |
| Modes 2 through 128 | Request the chosen power of two at 835 µs. Return to one at 840 µs. The host getter checks both bodies before and after. |

**What to check**  
Compare post-step position and velocity separately, then follow the next interval after restoration. Only 1, 8 and 64 have independent device pass counts here.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L480–499](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L480-L499) · Effective separation and trial impulse
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L595–625](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L595-L625) · concludeContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L211–226](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L211-L226) · concludeBlocksTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L252–271](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L252-L271) · writeBackBodiesTGS

## Bounds

<a id="bounds-evidence"></a>

### 02 · Identify what the engine can predict in this scene

PhysX can enlarge a detection region, predict a constraint violation or sweep a trajectory, and each operation has its own switch.

**Reads**  
Scene and body descriptors · Runtime scene and body flags · Shape contact and rest offsets

**Writes or changes**  
Active broad-phase and dynamics paths · Evidence for or against a swept pass · Eligibility for motion-dependent margins

The original 10 mm USD requests GPU broad phase, GPU dynamics and TGS. It sets scene CCD to false. The rigid-body descriptor initializes both `enableCCD` and `enableSpeculativeCCD` to false. The parser can override them independently for each body. The loader applies those fields to rigid dynamics and articulation links.

The original lab banner reports the GPU dynamics bit, broad-phase enum, time step and solver type. It does not print the scene CCD flag, the per-body CCD flags or the effective filter result.

A separate instrumented V5 STICK baseline matched the original 500 printed states. Its live getters showed persistent contact manifolds enabled, scene CCD disabled and both sweep and speculative flags clear on the plate and both fingers. Each shape reported a contact offset of 0.000555555627 m and zero rest offset. The fixed-base articulation and the plate each reported 64 position iterations and one velocity iteration. This observation applies to that replay. The sweep and speculative branches below explain alternative configurations.

| Condition | Effect or alternative |
|---|---|
| Scene `eENABLE_CCD` is clear | The post-integration sweep task is bypassed. The discrete pipeline and its velocity-aware constraint rows can still run. |
| A body has `eENABLE_SPECULATIVE_CCD` | Follow its per-shape distance update, independent of whether scene sweep CCD is enabled. |
| Both the swept and speculative paths are off | Continue with ordinary contact offsets, current-pose pair testing, manifold refresh and the discrete solver’s separation-dependent rows. This is the measured V5 STICK baseline. |
| The application supplies no per-body CCD override | Check the parsed descriptor defaults and any later flag setters before classifying the run. |

**What to check**  
Use the Device diagnostics for the separate live flag capture. An early positive-gap report alone cannot distinguish these mechanisms.

- [`ovphysx/ovruntime/include/omni/physics/parse/Descriptors.h` L775–785](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/include/omni/physics/parse/Descriptors.h#L775-L785) · DynamicPhysxRigidBodyDesc defaults
- [`ovphysx/ovruntime/source/omni.physics.parse/ParseBody.cpp` L188–200](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physics.parse/ParseBody.cpp#L188-L200) · ParseBody · CCD fields
- [`ovphysx/ovruntime/source/omni.physics.parse/ParseScene.cpp` L181–193](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physics.parse/ParseScene.cpp#L181-L193) · ParseScene · authored scene CCD
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L538–563](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L538-L563) · applyPhysXRigidBodyDesc
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L2234–2243](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L2234-L2243) · Articulation link setup
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1379–1392](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1379-L1392) · After-integration CCD gate

<a id="bounds-offset"></a>

### 03 · Set the base detection distance for each shape

The contact offset establishes a distance for generating contacts before the surfaces touch.

**Reads**  
Authored offsets or defaults · Scene step rate and gravity magnitude · Smallest full dimension of the local bounds

**Writes or changes**  
Shape contact offset · Shape rest offset · Initial per-element contact distance

For the default OVPhysX path let `h = 1 / sceneRate` and let `w` be the smallest full local bounding-box dimension. The loader takes `max(2 h² max(|g|, 1), 0.02 w)` and adds any finite positive rest offset. The time in this formula is the scene setting, which may differ from a later application step or a TGS substep.

For example, 60 Hz and zero gravity give a lower bound of about 0.556 mm. For a 10 mm plate the geometric term is 0.2 mm. The lab prints about 0.55556 mm per shape. Two such offsets admit a potential contact at about 1.11111 mm, before any motion-dependent enlargement. The authored physical dimensions stay unchanged.

| Condition | Effect or alternative |
|---|---|
| `contactOffset >= 0` and exceeds the requested rest offset | Pass the explicit contact offset to the shape. |
| An explicit contact offset is no greater than the rest offset | The loader logs a problem and tries the sum of the two offsets plus 0.001 scene units. Check what the setter accepted. |
| The rest offset is nonfinite or too large | Nonfinite values request zero. For a finite value above the contact offset the loader requests zero but still calls the setter with the original value. The checked setter requires strict inequality. |

**What to check**  
Keep the reported shape offset separate from the temporary contact distance. The latter can grow without changing the public offset.

- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L312–350](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L312-L350) · Contact and rest offset setup
- [`physx/source/physx/src/NpShape.cpp` L600–633](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpShape.cpp#L600-L633) · NpShape::setContactOffset and setRestOffset
- [`physx/source/simulationcontroller/src/ScShapeSimBase.cpp` L202–215](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeSimBase.cpp#L202-L215) · Initial bounds and contact distance
- [`physx/source/simulationcontroller/src/ScShapeCore.cpp` L281–287](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeCore.cpp#L281-L287) · ShapeCore::setContactOffset

<a id="bounds-dispatch"></a>

### 04 · Select the broad phase independently of the solver

Scene creation makes separate decisions about where to manage potential overlaps and where to solve the resulting constraints.

**Reads**  
Requested broad-phase type · GPU dynamics flag · CUDA context availability and build support

**Writes or changes**  
GPU or host broad-phase object · First-pass and update task dependencies

`Sc::Scene` checks the GPU solver request separately from the GPU broad-phase request. On the host route, sweep and prune (SAP), automatic box pruning (ABP), parallel ABP and multi-box pruning are different implementations. They all receive bounds and pair-filter data, but their internal pair-search algorithms differ.

The scene schedules a first pass that assembles changed handles. On the GPU-associated route it follows with a second pass. The host-only route can schedule the update directly after the first pass. Continuation dependencies determine the execution order.

| Condition | Effect or alternative |
|---|---|
| GPU broad phase requested and usable | Create the GPU broad phase. `useGpuDynamics` is evaluated separately. |
| GPU broad phase requested but unavailable in `Sc::Scene` | Replace the local broad-phase choice with `eABP` before creating the host implementation. An application wrapper can also change the descriptor earlier. |
| `isUsingGpuDynamicsOrBp()` is true | Queue the additional broad-phase task even when only one part of the simulation uses the GPU. |

**What to check**  
Inspect the chosen runtime enum, the dynamics flag and the context independently. A GPU broad phase is not proof of a GPU collision kernel for a particular pair.

- [`physx/source/simulationcontroller/src/ScScene.cpp` L739–757](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L739-L757) · Sc::Scene · independent GPU checks
- [`physx/source/simulationcontroller/src/ScScene.cpp` L796–826](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L796-L826) · Broad-phase construction and fallback
- [`physx/source/lowlevelaabb/src/BpBroadPhase.cpp` L18–33](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevelaabb/src/BpBroadPhase.cpp#L18-L33) · Bp::BroadPhase::create
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L286–326](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L286-L326) · setupBroadPhaseFirstAndSecondPassTasks and broadPhase

<a id="bounds-host"></a>

### 05 · Refresh the host shape pose and its uninflated bounds

The scene keeps a per-shape world transform and an axis-aligned bounding box indexed by the shape element ID.

**Reads**  
Actor and shape transforms · Dirty shapes and geometry · Element IDs and shape flags

**Writes or changes**  
Transform cache · Uninflated world bounds · Changed-handle and transfer state

For this path the relevant pose belongs to the collision shape. A body’s centre-of-mass position alone does not locate its geometry. `ShapeSimBase::updateCached` computes the absolute pose at the shape’s cache slot and refreshes its bounds. The task path calls `Gu::computeBounds` with zero contact distance and inflation factor one.

The separate contact-distance array supplies the extra margin later. This matters for a rotating plate because even with a fixed centre a change of orientation can stretch its world-axis projections. The current bounds do not describe every orientation between two poses.

| Condition | Effect or alternative |
|---|---|
| `needsBounds` is false | Return without recomputing the shape’s cached bounds. |
| Updating from a worker task | Write directly into the assigned slot and let the calling path mark shared arrays dirty. |
| Updating outside that task path | Use the bounds-array update method and the ordinary change-tracking path. |

**What to check**  
Compare `getElementID()`, the absolute shape pose, the uninflated endpoints and the later distance term at the same slot. An actor can have several shapes.

- [`physx/source/simulationcontroller/src/ScShapeSimBase.cpp` L327–365](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeSimBase.cpp#L327-L365) · ShapeSimBase::updateCached · pose
- [`physx/source/simulationcontroller/src/ScShapeSimBase.cpp` L366–389](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeSimBase.cpp#L366-L389) · ShapeSimBase::updateCached · bounds
- [`physx/source/simulationcontroller/src/ScShapeSimBase.cpp` L407–428](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeSimBase.cpp#L407-L428) · BodySim and ArticulationSim cache updates
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L216–240](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L216-L240) · updateDirtyShapes and preRigidBodyNarrowPhase

<a id="bounds-gpu"></a>

### 06 · Compute GPU world bounds from the current shape pose

The GPU updates rigid and articulation shape transforms using the pose and mass-frame offset of the relevant body or link.

**Reads**  
Body-to-world and body-to-actor transforms · Local shape pose and mesh scale · Cooked vertices or local bounds

**Writes or changes**  
Device transform cache · Per-shape lower and upper coordinates · Updated element flags

The rigid branch composes the current body transform with the shape transform relative to its mass frame. The link branch first follows the articulation remap and link index. Both pass the resulting shape pose to `updateCacheAndBound`. For a native box with local half extents `e`, the world half extents are `|R| e`. The absolute matrix entries prevent cancellation between opposing corners.

A GPU convex mesh with a valid hull index follows a different calculation. Apply rotation and any mesh scaling to the cooked vertices, collect the componentwise minima and maxima and add world translation. The gripper’s rectangular plate uses a convex mesh, so the eight vertices matter even though it looks box-shaped.

| Condition | Effect or alternative |
|---|---|
| Rigid body is frozen and did not just freeze | Skip that ordinary pose and bounds refresh. A newly frozen body can still receive the last update. |
| Shape requires a transform but not a bounds update | Set the transform cache and skip `updateBounds` at this call. |
| Convex mesh lacks a valid hull index | Transform its stored local bound instead of scanning the packed GPU vertex data. |

**What to check**  
Do not infer a rigid-body trajectory forecast from the name `preIntegrateAndUpdateBound`. That GPU function stages particle, soft-body and cloth work. The shape-cache update above uses the supplied pose.

- [`physx/source/gpusimulationcontroller/src/CUDA/updateTransformAndBoundArray.cu` L129–164](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/CUDA/updateTransformAndBoundArray.cu#L129-L164) · updateTransformCacheAndBoundArrayLaunch
- [`physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh` L16–27](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh#L16-L27) · getAbsPose and setTransformCache
- [`physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh` L29–43](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh#L29-L43) · basisExtent
- [`physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh` L73–100](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh#L73-L100) · updateBounds · box and convex mesh
- [`physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh` L103–146](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/src/CUDA/updateCacheAndBound.cuh#L103-L146) · Vertex extrema and updateCacheAndBound
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L2648–2667](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L2648-L2667) · preIntegrateAndUpdateBound · other systems

<a id="bounds-sap"></a>

### 07 · Expand the intervals used to find overlapping pairs

The broad phase compares inflated world-axis intervals and updates its list of candidate pairs.

**Reads**  
World minimum and maximum on each axis · Per-element distance and group · Created, updated and removed handles

**Writes or changes**  
Encoded endpoints · Current and previous overlap state · Found and lost pairs

For a shape with distance `d`, the GPU translation kernel changes `[lo, hi]` to `[lo − d, hi + d]` along each world axis, then encodes the endpoints as integer keys. It also handles environment IDs where configured. Each shape supplies its own margin. For aligned faces, a 0.99 mm gap could survive a combined 1.11 mm margin even while the surfaces remain apart.

On the GPU SAP path, sorting provides endpoint ranks for incremental overlap work. Created and removed handles require additional processing. Old and new bound buffers then swap roles. The CPU SAP route likewise passes each contact distance to its endpoint encoders. The CPU ABP implementation also expands lower and upper coordinates but uses its own pruning logic.

| Condition | Effect or alternative |
|---|---|
| CPU manager sees no added, updated or removed handles | Skip the broad-phase update call in the host second pass. |
| GPU receives no additions, removals or state changes | Return after the permitted forced update used to finish pending buffer changes after sleep. |
| GPU state changed | Mark moved objects and perform the incremental sweep. Creation and removal have their own sorting and pair processing. |

**What to check**  
Inspect all three inflated projections, pair filters and existing overlap state. Overlap on one coordinate or membership in a broad-phase pair does not establish a collision.

- [`physx/source/lowlevelaabb/src/BpAABBManager.cpp` L1170–1189](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevelaabb/src/BpAABBManager.cpp#L1170-L1189) · AABBManager::updateBPSecondPass
- [`physx/source/lowlevelaabb/src/BpBroadPhaseSap.cpp` L908–922](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevelaabb/src/BpBroadPhaseSap.cpp#L908-L922) · BroadPhaseSap::batchCreate
- [`physx/source/lowlevelaabb/src/BpBroadPhaseABP.cpp` L1685–1705](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevelaabb/src/BpBroadPhaseABP.cpp#L1685-L1705) · ABP · contact-distance expansion
- [`physx/source/gpubroadphase/src/CUDA/broadphase.cu` L81–118](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/CUDA/broadphase.cu#L81-L118) · translateAABBsLaunch
- [`physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp` L1102–1147](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp#L1102-L1147) · PxgCudaBroadPhaseSap::update · incremental sweep
- [`physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp` L1149–1180](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp#L1149-L1180) · New pair generation and buffer swap

<a id="bounds-pair"></a>

### 08 · Pass the distance budget to contact generation

The narrow phase uses the pair’s two distance entries when deciding which candidate points to consider or retain.

**Reads**  
Contact manager and transform-cache indices · Shape distance array · Cached manifold and geometry type

**Writes or changes**  
Pair contact distance · Candidate retention decisions · Inputs to a fresh convex search

On the CPU, `PxcNpBatch` reads the two entries by transform index and sums them. In the GPU convex code the refresh path also adds the two entries and uses the resulting distance when testing stored points. The fresh-search path has an additional geometric term for primitives such as a sphere or capsule. For an ordinary convex mesh pair that extra radius term is zero.

An admitted point can have positive separation. Whether the pair needs a new geometric search is another decision, and whether that point produces a nonzero impulse belongs to the solver. The engine can retain a point, refresh its separation or replace it without a new broad-phase overlap event.

| Condition | Effect or alternative |
|---|---|
| A cached point’s tested separation is within the pair distance | It passes that retention test. Other manifold tests can still reject it or request a new search. |
| A sphere or capsule is represented by lower-dimensional support geometry | Include its radius in the expanded search margin. The convex pair uses the ordinary distance sum. |

**What to check**  
Trace the manager, transform indices, two distance entries, refresh decision and final contacts separately. Neither offset alone predicts when the plate will start moving.

- [`physx/source/lowlevel/software/src/PxsNphaseImplementationContext.cpp` L480–492](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsNphaseImplementationContext.cpp#L480-L492) · CPU narrow-phase distance binding
- [`physx/source/lowlevel/common/src/pipeline/PxcNpBatch.cpp` L330–344](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/common/src/pipeline/PxcNpBatch.cpp#L330-L344) · PxcNpBatch · pair distance
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1661–1671](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1661-L1671) · GPU contact distance sum
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1745–1757](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1745-L1757) · Cached-point retention
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2440–2468](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2440-L2468) · Geometry-dependent expandedMargin
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2552–2561](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2552-L2561) · Fresh-search distance

## CCD

<a id="ccd-flags"></a>

### 09 · Distinguish speculative margins from swept CCD

The speculative body flag changes the discrete contact envelope, while the sweep path has separate scene, body and pair gates.

**Reads**  
Scene and body flags · Pair filter result · Activation and articulation membership

**Writes or changes**  
Speculative CCD maps · Internal GPU flag · Sweep eligibility on the contact manager

The two techniques can coexist. Speculative CCD enlarges the distance used to look for contacts based on motion. Sweep-based CCD has a separate after-integration task chain. The Omni filter initializes ordinary pairs with a CCD detection bit, but this bit by itself cannot enable the scene pass.

On a body flag change, the controller can add or remove a speculative entry and update the GPU-facing internal flag. Activation and deactivation also matter. A kinematic transition can put the body to sleep and postpone registration. The word “speculative” in an island-management function is not a measurement of this CCD flag.

| Condition | Effect or alternative |
|---|---|
| Speculative flag only | Consider linear and angular inflation on the discrete route. |
| Both rigid-body CCD flags set | The inflation routine omits the linear term and leaves angular inflation. Actual sweeps still need the other gates. |
| Sweep detection disabled for a pair | The manager’s CCD test is false even if one actor was configured for sweeps. |

**What to check**  
For each actor log both rigid-body flags, activation, frozen state and the final per-pair flags. Reading only the scene CCD bit misses the speculative route.

- [`physx/include/PxRigidBody.h` L76–105](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxRigidBody.h#L76-L105) · PxRigidBodyFlag · sweep, friction and speculative modes
- [`physx/include/PxFiltering.h` L180–194](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxFiltering.h#L180-L194) · PxPairFlag::eDETECT_CCD_CONTACT
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L64–75](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L64-L75) · Omni filter defaults
- [`physx/source/simulationcontroller/src/ScShapeInteraction.cpp` L858–874](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeInteraction.cpp#L858-L874) · Contact manager CCD setting
- [`physx/source/simulationcontroller/src/ScBodyCore.cpp` L390–407](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodyCore.cpp#L390-L407) · BodyCore · speculative flag transition
- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L410–421](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L410-L421) · BodySim activation
- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L448–459](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L448-L459) · BodySim deactivation

<a id="ccd-rigid"></a>

### 10 · Estimate a conservative motion allowance per shape

An eligible rigid body contributes its speed and spin to the search distance before the discrete narrow phase.

**Reads**  
Frame duration H · Linear velocity v and angular velocity ω · Current world bounds and base contact offset

**Writes or changes**  
Per-element contact distance · Changed simulation-shape handles

The precise rule in `BodySim::updateContactDistance` is `d = contactOffset + linear + |ω| H r`, with `r` equal to the length of this shape’s world AABB half-extents vector. The radius term is a heuristic for how far rotation could shift surface features. It does not rotate the hull forward or solve for impact time.

In speculative-only mode, `linear = |v| H`. For example, at 0.1 m/s and 4 ms that term is 0.4 mm. A spin of 10 rad/s with radius 0.15 m adds 6 mm over the same interval. Those are illustrations of the enabled branch. Neither is a measured addition to the 577 run.

| Condition | Effect or alternative |
|---|---|
| The speculative flag is absent or the body is frozen | Skip the write in this routine. This is not a reset of the distance array. |
| The body also has `eENABLE_CCD` | Set the linear contribution to zero. The angular and base terms remain. |
| A body has several shape elements | Use the same body speeds but each element’s own bounds and contact offset. |

**What to check**  
Use the scene duration passed as `mDt`, not the shorter TGS interval. The linear term uses speed magnitude. It does not project onto the contact normal or test whether a pair is approaching.

- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L234–240](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L234-L240) · Sc::Scene::preRigidBodyNarrowPhase
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L42–73](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L42-L73) · BodySim::updateContactDistance
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L175–201](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L175-L201) · Speculative rigid-body iteration
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L211–239](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L211-L239) · Changed handles and batched tasks

<a id="ccd-articulation"></a>

### 11 · Evaluate moving links separately from their root

A flagged articulation is looked up by island node, then its body list is examined one link at a time.

**Reads**  
Articulation island node · Link flags, velocities and individual shape bounds · Task continuation

**Writes or changes**  
Per-link distance entries · Scene contact-distance dirty state

When a link obtains an articulation island-node index, its link ID remains distinct from the articulation’s node index. The speculative path marks an articulation bitmap. `updateLinksContactDistances` iterates over its bodies and invokes the same per-body routine on each one. Each link still needs its own flag and must pass the frozen-state test.

For the gripper, the fixed root can have zero speed while a jaw is closing. Substituting the root’s velocity would miss that motion. Conversely, one flagged link in the bitmap does not establish that all links had expanded distances.

| Condition | Effect or alternative |
|---|---|
| `isArticulationLink()` is true and the node is valid | Use the articulation map instead of the ordinary rigid-body map. |
| An articulation is found and a continuation exists | Schedule the articulation update task and attach it to the continuation. Without one, call the link loop directly. |
| The sweep route is enabled separately | The pre-solver task saves articulation transforms. The CPU controller’s `updateCCDLinks` tests each link for `eENABLE_CCD`, a different flag. |

**What to check**  
Inspect each finger’s flags, velocity, angular speed and shape element ID. A drive limit is a bound on a joint coordinate, not the link’s measured world velocity.

- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L746–755](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L746-L755) · Link island-node assignment
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L19–39](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L19-L39) · Speculative map selection
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L76–82](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L76-L82) · updateLinksContactDistances
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L258–282](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L258-L282) · Sc::Scene::updateContactDistances · articulations
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L2008–2024](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L2008-L2024) · Articulation CCD history task
- [`physx/source/simulationcontroller/src/ScSimulationController.cpp` L121–137](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScSimulationController.cpp#L121-L137) · CPU controller · updateCCDLinks call
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L733–743](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L733-L743) · updateCCDLinks

<a id="ccd-transfer"></a>

### 12 · Follow an updated distance into both GPU consumers

Broad-phase interval expansion and narrow-phase point testing have separate device buffers and update gates.

**Reads**  
mHasContactDistanceChanged · World bounds and shape count · Transform-cache size

**Writes or changes**  
Broad-phase device distances · Narrow-phase device distances · Contact-manager update state

This is the transfer behind the earlier bounds and pair tests. The scene passes a distance-change flag to the low-level contact-manager update and to the broad-phase first pass. The GPU AABB manager folds changes into its persistent state. `preBroadPhase` copies the distance and group arrays when called. The floating-point bounds upload has its own test, since the GPU can already hold current bounds.

For narrow phase, `prepareGpuNarrowphase` uploads changed distances through `updateContactDistance`. That code allocates `count × sizeof(PxReal)` and queues a host-to-device copy. The scene clears its change flag in `postNarrowPhase`. These are data transfers, not additional physics steps.

| Condition | Effect or alternative |
|---|---|
| The GPU broad-phase manager has persistent changes or changed bounds | Prepare the update record for `preBroadPhase`. Host bounds need uploading only when the nested bounds flag is set. |
| Narrow-phase distance data changed and the cache has entries | Upload distances for the transform cache. A zero count skips allocation and transfer. |
| The shape’s stored contact offset changes | The exclusive shape path updates its scene distance directly. A changed array does not by itself prove speculative CCD was enabled. |

**What to check**  
Check the active code at `preBroadPhase`. A similar-looking group of copies in `gpuDMAUp` is commented out in this revision. Compare device buffers by element ID before drawing conclusions about a stale distance.

- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L256–266](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L256-L266) · rigidBodyNarrowPhase
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L322–330](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L322-L330) · broadPhaseFirstPass
- [`physx/source/gpubroadphase/src/PxgAABBManager.cpp` L485–492](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgAABBManager.cpp#L485-L492) · PxgAABBManager::updateBPFirstPass
- [`physx/source/gpubroadphase/src/PxgAABBManager.cpp` L782–819](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgAABBManager.cpp#L782-L819) · PxgAABBManager::preBpUpdate_GPU
- [`physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp` L1197–1218](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp#L1197-L1218) · PxgCudaBroadPhaseSap::preBroadPhase
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L9311–9319](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L9311-L9319) · prepareGpuNarrowphase
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8998–9006](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8998-L9006) · updateContactDistance
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1525–1534](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1525-L1534) · postNarrowPhase

<a id="ccd-sweep"></a>

### 13 · Gate a second broad phase on actual displacement

The optional sweep pass starts after discrete integration and tests motion between saved and current poses.

**Reads**  
Scene CCD bit and eligible body list · Previous and current shape origins · Shape-specific fast-motion threshold

**Writes or changes**  
Fast-moving body marker · Start/end union bounds for fast shapes · Candidate CCD passes

This is an alternate path outside the measured V5 baseline. When enabled, the scene schedules CCD after integration. For each eligible shape the task obtains the previous shape pose from the saved body transform and offsets. The end pose comes from the transform cache. First it computes the end bounds, then tests `|pEnd − pStart|² ≥ threshold²`. The live `if(1)` branch uses the shape origins. The alternative using bounds centres is inactive.

The threshold for a native box is `0.75 × smallest half extent`. For a convex mesh it is `0.75 × cooked internal radius × smallest scale component`. A native box 10 mm thick along its shortest side would therefore use 3.75 mm. For the plate, check the cooked internal radius before assigning that number. Unioning endpoint boxes is not an exact rotational sweep.

| Condition | Effect or alternative |
|---|---|
| The scene CCD flag is clear | Continue to acceleration work or finalization. No multipass sweep is scheduled. |
| A simulation or trigger shape meets its fast-motion threshold | Include the start bounds, count that shape and flag its body. Slower shapes keep their end bounds here. |
| No fast shape or no hit from a preceding pass | Skip the next broad-phase search. When this happens on pass zero, reset the CCD managers. |

**What to check**  
This displacement test uses scene units. A speed in metres per second must be converted to motion over the interval. Passing the test still does not establish a time of impact.

- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1379–1392](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1379-L1392) · advanceStep · after-integration branch
- [`physx/source/simulationcontroller/src/ScScene.cpp` L382–402](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L382-L402) · GPU body status task · CCD body collection
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L355–370](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L355-L370) · Sc::Scene::updateCCDMultiPass
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L431–468](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L431-L468) · UpdateCCDBoundsTask::updateSweptBounds
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L479–503](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L479-L503) · UpdateCCDBoundsTask::runInternal
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L219–258](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L219-L258) · computeCCDThreshold
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L520–546](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L520-L546) · ccdBroadPhaseAABB and ccdBroadPhase
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L581–585](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L581-L585) · No first-pass work

<a id="ccd-toi"></a>

### 14 · Estimate which candidate could hit first

The sweep subsystem rejects ineligible pairs and estimates a fractional time of impact before the more expensive shape query.

**Reads**  
Active CCD contact managers · Relative translation over the pass · Shape thresholds, scene threshold and rest distance

**Writes or changes**  
CCD pair records · Estimated time fraction or no-hit sentinel · Ordering for precise tests

The low-level CCD context iterates the active managers flagged for CCD. `pairNeedsCCD` rejects disabled managers, pairs in which both sides carry articulation flags, and pairs with no qualifying fast side. That two-link guard is broader than a same-articulation test. A free plate versus one finger is not rejected on those grounds alone.

Let `d = trA − trB` and `T = min(TA + TB, sceneThreshold)`. The scene-wide test admits equality, but `sweepEstimateToi` rejects a pair at `|d|² ≤ T²`. For the generic estimate the engine expands one bound by rest distance and scales the two extents by 1.1. It intersects the entry and exit time intervals of the three projected axes over the normalized step.

| Condition | Effect or alternative |
|---|---|
| The initial projected boxes overlap on every axis | The box estimator returns 0. Actual shape contact still needs a precise test. |
| An axis is separated with negligible relative motion, or the latest entry exceeds the earliest exit | Return `PX_MAX_REAL` for no estimated hit. |
| The ordered second geometry is a triangle mesh or heightfield | Dispatch to its dedicated estimator instead of the generic box estimate. |

**What to check**  
Record the estimated fraction and the refined one separately. A swept-box entry fraction can precede actual shape contact. The large floating-point sentinel is not a timestamp.

- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L1383–1411](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L1383-L1411) · pairNeedsCCD
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L1513–1529](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L1513-L1529) · PxsCCDContext::updateCCD · active managers
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L1625–1639](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L1625-L1639) · Scene-wide needsSweep
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L573–615](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L573-L615) · PxsCCDPair::sweepEstimateToi
- [`physx/source/geomutils/src/ccd/GuCCDSweepConvexMesh.h` L76–131](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/ccd/GuCCDSweepConvexMesh.h#L76-L131) · Gu::sweepAABBAABB
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L1043–1068](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L1043-L1068) · Precise test and possible reordering

<a id="ccd-refine"></a>

### 15 · Refine the candidate with a convex shape sweep

The precise convex route casts relative translation using current orientations at the previous origin positions.

**Reads**  
Previous and current shape transforms · Ordered geometry types · Nonnegative rest distance

**Writes or changes**  
Hit fraction, normal and point · Penetration and possible post-step advance

`sweepFindToi` orders the geometry types. Here `gUseGeometryQuery` is false, so the active path calls `Gu::SweepShapeShape`. For convex mesh against convex mesh the dispatch table selects `SweepGeomGeom<ConvexHullV, ConvexHullV>`. The helper loads previous positions but current quaternions. It transforms `trB − trA` into B’s coordinates and calls the GJK raycast with initial fraction zero. It does not interpolate a rotating hull during the cast.

On a hit, `CCDSweep` transforms the point and normal back to world space. The returned fraction is then screened by relative travel along the sweep normal. Initial penetration and forward hits have different meanings. A negative query result is treated as depth, never as a time in the past.

| Condition | Effect or alternative |
|---|---|
| The returned fraction is at least 1 | Clear stored penetration, mark the pair precise and reset its stored hit to the no-hit sentinel. |
| Projected closing travel is below the combined threshold | Discard the candidate even if the shape sweep reported a hit. |
| A surviving result is zero or negative | Store penetration as the negated result and use zero hit time. When the entire step remains, compute a small allowed advance from the body coefficients. |

**What to check**  
Distinguish a translational shape cast from rotation-dependent margin expansion. Neither is the ordinary persistent convex-manifold search used to investigate the 10 mm failure.

- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L27–30](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L27-L30) · gUseGeometryQuery
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L364–383](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L364-L383) · PxsCCDPair::sweepFindToi · geometry ordering
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L415–454](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L415-L454) · SweepShapeShape and hit filters
- [`physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp` L322–329](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp#L322-L329) · Gu::SweepShapeShape
- [`physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp` L232–239](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp#L232-L239) · Convex-hull pair dispatch
- [`physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp` L104–116](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp#L104-L116) · SweepGeomGeom
- [`physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp` L46–92](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/ccd/GuCCDSweepPrimitives.cpp#L46-L92) · CCDSweep · transform and GJK raycast
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L454–488](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L454-L488) · Initial overlap and retained hit

<a id="ccd-passes"></a>

### 16 · Apply a sweep response and decide whether to search again

An accepted CCD hit can change the remaining trajectory, trigger a resweep or clip the motion at the impact pose.

**Reads**  
Earliest refined pair · Response flags, material properties and impulse cap · Pass budget and time remaining

**Writes or changes**  
Advanced poses and velocity changes · Updated CCD pairs and event state · Body changes returned to the GPU controller

The CCD response is distinct from the ordinary TGS row solve. In this source `CCD_ANGULAR_IMPULSE` is zero. Angular velocity can still enter the sampled shape-origin speed through `ω × offset`. The active impulse divisor uses the two dominance-scaled inverse masses. A sufficiently closing, penetration-adjusted normal speed triggers a response, with an optional linear CCD friction contribution.

For a movable body, `advancePrevPoseToToi` interpolates the previous pose toward the candidate pose. The clip branch stops at that pose. Otherwise the code advances the remaining interval with post-impact velocity, using `pEnd = pHit + vAfter H (1 − t)` and a rotation increment. Finalization sends CCD-modified body states back to the GPU controller when appropriate.

| Condition | Effect or alternative |
|---|---|
| Both bodies have completed the pass or neither can respond | Skip advancement for this pair. A response-disabled pair or zero maximum impulse can still return a hit without applying the response. |
| Resweeping is permitted and response is enabled with nonzero impulse budget | Re-estimate affected eligible pairs when motion changes. The disable-resweep scene flag suppresses this work. |
| The final pass is reached | Request trajectory clipping. The initial-overlap post-step allowance can prevent clipping for that pair. Update touch events and finish the pass. |

**What to check**  
Trace pass ID, remaining step fraction, sweep flags and the actual response path before attributing a reversal to CCD. The matched V5 diagnostic had scene sweeps and speculative flags off.

- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L39–43](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L39-L43) · CCD_ANGULAR_IMPULSE
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L628–648](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L628-L648) · PxsCCDPair::sweepAdvanceToToi · guards
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L680–718](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L680-L718) · Shape velocities and projected speed
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L733–768](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L733-L768) · Normal response and optional CCD friction
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L825–836](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L825-L836) · Impact advancement and clipping guard
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L1178–1209](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L1178-L1209) · Resweep conditions
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L1837–1849](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L1837-L1849) · Final-pass clipping request
- [`physx/source/lowlevel/software/include/PxsCCD.h` L15–18](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/include/PxsCCD.h#L15-L18) · CCD_ROTATION_LOCKING and CCD_MIN_TIME_LEFT
- [`physx/source/lowlevel/software/src/PxsCCD.cpp` L2035–2082](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/src/PxsCCD.cpp#L2035-L2082) · PxsRigidBody::advancePrevPoseToToi and advanceToToi
- [`physx/source/simulationcontroller/src/ScCCD.cpp` L681–710](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScCCD.cpp#L681-L710) · Sc::Scene::postCCDPass
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L2775–2798](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L2775-L2798) · Scene finalization · GPU refresh

## Contact input

<a id="np-dispatch"></a>

### 17 · Route the actual geometry pair

The contact manager chooses its narrow phase using both geometry types, pair flags and GPU compatibility.

**Reads**  
PxcNpWorkUnit::mFlags · PxsShapeCore::mGeometry · PxConvexMeshGeometryLL::gpuCompatible · mContext.getPCM()

**Writes or changes**  
GPU_BUCKET_ID · mGpuContactManagerBitMap · mNbPairCount

`registerContactManager` starts with `eFallback`. It reads the geometry actually bound to each shape and sorts the two type codes for the upper-triangular dispatch table. The shape and rigid-body labels follow that swap. Equal type codes preserve the input order.

A rectangular mesh cooked as a convex hull enters a different path from a native box. In a stack, floor contacts and block-to-block contacts can use different paths during the same step.

| Condition | Effect or alternative |
|---|---|
| PCM disabled, modifiable contact requested, GPU narrow phase disabled at compile time, or discrete detection absent | Keep the fallback bucket and register with the fallback implementation. |
| Two native boxes | Select `eBoxBox`. |
| Box plus GPU-compatible convex mesh, or two GPU-compatible convex meshes | Select `eConvex`. A required mesh that fails compatibility sends this pair to fallback. |
| Plane plus box or compatible convex mesh | Select `eConvexPlane`. Convex-core geometry and triangle meshes have additional dedicated dispatch entries. |

**What to check**  
Record both runtime geometry enums, the compatibility flags and the selected bucket. A scene reporting GPU dynamics can still have a fallback pair.

- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L1570–1638](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L1570-L1638) · PxgNphaseImplementationContext::registerContactManager
- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L924–948](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L924-L948) · cndCasePlaneConvex / cndCasePrimitiveConvex
- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L1341–1374](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L1341-L1374) · casePlaneBox / caseBoxBox / caseBoxConvex / caseConvexConvex
- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L1448–1485](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L1448-L1485) · gTable

<a id="np-manager"></a>

### 18 · Bind a pair to its contact manager and output slot

A contact manager carries persistent state across steps even when the number or order of contact points changes.

**Reads**  
PxsContactManager · workUnit.mTransformCache0 / mTransformCache1 · touching · patchCount

**Writes or changes**  
PxgContactManagerInput · PxsContactManagerOutput · workUnit.mNpIndex · mRestDistances · mTorsionalProperties

`prepGpuContactManagerOutput` seeds flags, an initial patch count, a zero point count and null streams. `registerContactManagerInternal` appends the output, CPU manager, interaction, rest distance and torsional data to parallel arrays. The new index combines a bucket-local position and `NEW_CONTACT_MANAGER_MASK`. `PrepareInputTask` records shape indices and transform-cache indices separately.

The manager identifies a pair. Point indices are local to that pair’s current contact stream and can change after refresh, clipping or reduction.

| Condition | Effect or alternative |
|---|---|
| `touching > 0` or `touching < 0` | Seed `eHAS_TOUCH` or `eHAS_NO_TOUCH` respectively. Zero leaves the touch state unknown. |
| `eOUTPUT_CONSTRAINTS` on the work unit | Seed `eREQUEST_CONSTRAINTS`. This flag is separate from whether the geometry will yield points. |
| A live pair is removed and its slot reused | The compaction kernel moves the input, output, mapping, interaction and scalar data. It copies the manifold when `copyManifold` is set. |

**What to check**  
Track a pair through its manager and shape references. An array slot alone can refer to another pair after compaction.

- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L793–825](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L793-L825) · prepGpuContactManagerOutput
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8199–8226](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8199-L8226) · registerContactManagerInternal
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8687–8713](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8687-L8713) · PrepareInputTask
- [`physx/source/gpunarrowphase/src/CUDA/pairManagement.cu` L45–83](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/pairManagement.cu#L45-L83) · removeContactManagers_Stage5

<a id="np-layout"></a>

### 19 · Read the cooked hull and simulation distances

The GPU reads planes, vertices and internal size data from a packed hull, while per-shape contact distances arrive separately.

**Reads**  
ConvexHullData · PxgShape::hullOrMeshPtr · shape.scale · contactDistances

**Writes or changes**  
Packed hull buffer · mGpuContactDistance · polygon descriptors · polygon vertex indices

The first `float4` is the hull centre. Counts occupy the next 16 bytes. Another `float4` holds the three internal extents and internal radius. Vertices and planes follow, then descriptors containing vertex-list offsets, per-polygon vertex counts and minimum indices. Edge and vertex adjacency data precede the final polygon index stream. The GPU decodes these sections with byte offsets.

The shape transform used for collision, the cooked hull centre and the rigid body’s mass-frame offset have different jobs. The direct vertex read begins after the hull header. A body-level centre-of-mass change can alter the simulated shape pose even with identical hull geometry.

| Condition | Effect or alternative |
|---|---|
| Box used as a hull | The shared box representation stores unit half-extents, radius one, eight vertices and six planes. Shape scale supplies dimensions. |
| Convex mesh | Use `hull.mInternal`, the cooked polygon planes and the cooked winding. |
| `numContactDistance` is nonzero | `updateContactDistance` uploads the simulation’s distance array. Pair tests index this by transform references, separately from material and rest data. |

**What to check**  
Compare the exact cooked plane coefficients, vertex order, scale, shape transform and distance-array values before attributing a difference to the nominal plate dimensions.

- [`physx/source/gpunarrowphase/src/PxgGeometryManager.cpp` L526–549](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgGeometryManager.cpp#L526-L549) · box hull layout
- [`physx/source/gpunarrowphase/src/PxgGeometryManager.cpp` L552–595](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgGeometryManager.cpp#L552-L595) · layOutHull
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L806–831](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L806-L831) · generateConvexContacts packed arrays
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8998–9005](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8998-L9005) · updateContactDistance

<a id="np-box"></a>

### 20 · Separate native boxes and build their contact set

The native box kernel performs separating-axis tests and face clipping with a dedicated edge fallback.

**Reads**  
Two eBOX shapes · shape.scale.scale · transformCache · contactDistance

**Writes or changes**  
World contact points · normal · contact and force pointers · patch and change flags

`boxBoxNphase_Kernel` assigns four threads to one pair, sums its contact distances and passes the two boxes to `doBoxBoxGenerateContacts`. This function tests the three face axes from each box and nine cross products. Face-axis overlap includes the contact distance. The selected face defines a local clipping frame. `calculateContacts` considers incident vertices, projected reference corners and segment intersections with the local box bounds.

The resulting set goes directly to patch registration. This path has its own point limit and bypasses the convex witness-face selector.

| Condition | Effect or alternative |
|---|---|
| Negative face-axis overlap, or a cross-axis projection beyond its expanded radius sum | Reject the pair on a separating axis. |
| No face contacts and `BOXBOX_EDGE_EDGE_FIX` enabled, the source default | Try the winning edge pair. A near-parallel cross product with squared magnitude under `1e-12` returns a sentinel. A valid result emits a single contact. |
| More than six candidates | Reduce to four using depth, spread and directional extrema. Otherwise transform and retain the candidate set. |

**What to check**  
For a native box control, log each separating axis, the winning face, the face count and the fallback result. A box-shaped convex mesh can follow the next hull-specific steps instead.

- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L1079–1153](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L1079-L1153) · boxBoxNphase_Kernel
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L536–572](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L536-L572) · face-axis tests
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L592–681](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L592-L681) · cross-axis tests
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L250–305](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L250-L305) · calculateContacts
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L314–399](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L314-L399) · calculateContacts projected corners and segment tests
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L410–442](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L410-L442) · computeEdgeEdgeContactWorld
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L894–944](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L894-L944) · edge fallback
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L960–1073](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L960-L1073) · box reduction
- [`physx/source/gpucommon/include/PxgCommonDefines.h` L10–16](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/include/PxgCommonDefines.h#L10-L16) · PXG_MAX_NUM_POINTS_PER_CONTACT_PATCH
- [`physx/source/gpunarrowphase/src/CUDA/cudaBox.cu` L1162–1189](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaBox.cu#L1162-L1189) · box stream output

<a id="np-plane"></a>

### 21 · Recognise the plane–convex branch

An infinite collision plane tests the signed coordinates of selected hull vertices in plane space.

**Reads**  
planeCacheRef · convexCacheRef · planeTransform · convexTransform · contactManifolds

**Writes or changes**  
plane-space signed distances · refreshed or rebuilt manifold · plane patch

For `eConvexPlane` the plane is ordered first. Its local normal is +X. `bToA = planeTransform.transformInv(convexTransform)` maps a hull point into plane space. The transformed normal in convex space is used for refresh, with lateral threshold `0.8 × minMargin`. Equal contact counts can still trigger invalidation using the plane-specific quaternion table.

The rebuild selects by `getPolygonIndexFromPlaneNormal`. Plane-local X is the signed separation. This is a different selector from the two-witness comparison used by a pair of convex hulls.

| Condition | Effect or alternative |
|---|---|
| A point drops or the cached transform fails the motion test | Regenerate from the chosen hull polygon. The plane path passes the convex radius for both travel tests and uses quaternion threshold 0.99996 for every count. |
| `signDist < contactDist` | Append eligible vertices. The kernel reduces large per-pass sets and caps the final manifold at four. |
| An output set survives | Write the plane patch with the transformed local plane normal. |

**What to check**  
Verify that the ground really is a plane. A thick floor slab authored as a convex mesh can use the two-hull branch. If tracing a second polygon, inspect line 2944 where the descriptor still indexes `bestPlaneBIdx`.

- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L83–92](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L83-L92) · processContactManagers plane branch
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2786–2805](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2786-L2805) · convexPlaneNphase_kernel_core
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2838–2848](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2838-L2848) · plane transform
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2879–2898](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2879-L2898) · plane refresh
- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L347–353](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L347-L353) · plane quaternion thresholds
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2924–2956](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2924-L2956) · getPolygonIndexFromPlaneNormal caller
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2963–3004](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2963-L3004) · plane reduction
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L3113–3158](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L3113-L3158) · plane output

<a id="np-launch"></a>

### 22 · Schedule refresh, conditional search and output

The convex bucket launches three kernels on one stream before compacting pair changes.

**Reads**  
mCpuContactManagerMapping.size() · mGpuShapesBuffer · mGpuTransformCache · mPersistentContactManifolds · mTempRunsumArray

**Writes or changes**  
tempKeepPairArray · mContactManagerOutputData · touch and patch change arrays

The CPU-side group count determines `numTests`. For `eConvex` the host calls `testSDKConvexConvexGjkEpaGpu`. Stage 1 assigns four lanes per pair to refresh cached contacts. Stage 2 assigns a warp per indexed pair, then checks a per-pair flag. The finish kernel still visits pairs whose search was skipped.

The first half of `mTempRunsumArray` is called `touchLostFlags` by the host. It is temporary storage for the search decision before the finish kernel writes touch changes. The second half later holds patch changes. A buffer name alone can be misleading.

| Condition | Effect or alternative |
|---|---|
| `numTests == 0` | Return before any contact kernel for this group. |
| `globalWarpIndex >= numTests` or the keep-pair entry is zero | Stage 2 exits before loading its collision scratch. A skipped search can still yield contacts from stage 1. |
| Stage 2 requested | Enter `convexConvexNphase_stage2Kernel_core`, then finish and compact regardless of the contact count. |

**What to check**  
Count pair-level search flags and kernel invocations separately. A kernel can run while an individual pair immediately exits.

- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L54–82](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L54-L82) · processContactManagers
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L831–879](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L831-L879) · testSDKConvexConvexGjkEpaGpu stage 1
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L887–905](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L887-L905) · stage 2 launch
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L914–959](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L914-L959) · finish and compact
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2621–2648](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2621-L2648) · convexConvexNphase_stage2Kernel

<a id="np-pcm"></a>

### 23 · Initialise the persistent contact manifold

A new convex pair starts with no cached points and a sentinel transform that forces the first finite pose to be reconsidered.

**Reads**  
emptyManifold · nbNewManagers · sizeof(PxgPersistentContactManifold)

**Writes or changes**  
mLocalNormal_PenW[4] · mLocalContactA[4] · mLocalContactB[4] · mRelativePos · mQuatA / mQuatB · mNbContacts / mNbWarmStartPoints

The persistent contact manifold (PCM) has four slots. Each slot joins a local anchor on each shape to a B-space normal and a signed separation in the fourth component. The remaining fields hold a reference translation, two quaternions, a point count and three words reserved for geometric warm starts.

`clear()` sets the two counts to zero, gives the translation components `PX_MAX_REAL` and sets the quaternions to identity. It need not clear every anchor byte. The core uploads this template and `initializeManifolds` replicates it for new entries.

| Condition | Effect or alternative |
|---|---|
| No new managers | No fresh cache allocation in the templated preparation function. Existing managers retain their own history. |
| New convex or convex–plane manager | Allocate a single-manifold record per entry, then copy the empty template on the GPU. |
| No active anchors | Use the count-zero motion thresholds. New and previously searched empty pairs are distinguished by their reference transforms. |

**What to check**  
Start with the prior count and the stored transform. Recreating a manager resets the history even if the poses happen to be unchanged.

- [`physx/source/gpunarrowphase/include/PxgPersistentContactManifold.h` L12–43](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/PxgPersistentContactManifold.h#L12-L43) · PxgPersistentContactManifold::clear
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L159–177](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L159-L177) · empty manifold templates
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8575–8596](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8575-L8596) · prepareTempContactManagers allocation
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8613–8628](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8613-L8628) · INITIALIZE_MANIFOLDS
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L8671–8678](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L8671-L8678) · manager specialisations
- [`physx/source/gpunarrowphase/src/CUDA/pairManagement.cu` L129–168](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/pairManagement.cu#L129-L168) · initializeManifolds

<a id="np-refresh"></a>

### 24 · Refresh each anchor in the second shape’s frame

Refresh updates the signed normal distance and removes contacts that have slid too far sideways.

**Reads**  
transformCacheRef0 / transformCacheRef1 · mLocalContactA / mLocalContactB · mLocalNormal_PenW · mNbContacts · scaled internal extents

**Writes or changes**  
compacted anchors · updated normal.w · newNbContacts · bRunNarrowphase

After sorting types, the relative pose is `aToB = t1.transformInv(t0)`. For each hull let `margin = min(0.25 × min(scaled internal extents), 0.05 × toleranceLength)`. The pair uses the smaller margin. These are cooked internal dimensions, so inferring the margin from an outer bounding box can be inaccurate.

For a cached point, compute `v = aToB.transform(localA) − localB`, `dist = v·nB` and lateral error `v − dist × nB`. Write the current signed distance into the normal’s W component. A four-bit ballot and prefix count compact surviving points in lane order.

| Condition | Effect or alternative |
|---|---|
| Active slot with squared lateral error ≤ `(0.8 × minMargin)²` | Keep both local anchors and the refreshed normal and distance. There is no normal-distance cutoff in this ballot. |
| Survivor count differs from initial count | Request a new narrow-phase search immediately, retaining the survivors as possible seeds. |
| All points survive, including zero of zero | Continue to the transform-based invalidation test. |

**What to check**  
Trace signed gap and lateral slide separately. A point can survive the lateral test yet be too far away to appear in the final stream.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2163–2218](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2163-L2218) · convexConvexNphase_stage1Kernel transform and margin
- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L315–338](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L315-L338) · calculatePCMConvexMargin
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2234–2286](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2234-L2286) · refresh and compact

<a id="np-invalidate"></a>

### 25 · Decide whether relative motion warrants a new search

Two counts, translation, orientation and rotational travel govern whether fresh witnesses are requested.

**Reads**  
newNbContacts · initialNbContacts · minMargin · mRelativePos · mQuatA / mQuatB · radiusA / radiusB

**Writes or changes**  
thresholdP · thresholdQ · tempKeepPairArray · packed mNbContacts · updated search reference pose

For surviving convex contact counts 0 through 4 the translation multipliers are `[0.5, 0.125, 0.25, 0.375, 0.375]`. Multiply by the smaller PCM margin. Translation uses the maximum absolute component of the difference between current and cached relative positions. The quaternion thresholds are 0.9998 for zero points and 0.9999 otherwise. The two dot products use each shape’s current and cached world quaternions directly.

If those tests pass, the function also checks `acos(dot) × radius`, using zero at dot ≥ 1 and the length of each scaled extent vector for radius. The code uses the quaternion half-angle as written. The reference pose advances only on a new search. Several small motions can therefore accumulate against one reference.

| Condition | Effect or alternative |
|---|---|
| `deltaP > thresholdP` or either quaternion dot is below `thresholdQ` | Request a search. Equality alone does not trip these tests. |
| Either rotational travel exceeds `thresholdP` | Request a search even if the dot products passed. |
| A search is requested | Store `survivors \| (initialCount << 8)`, set the pair flag and replace the reference pose. Otherwise write just the refreshed count. |

**What to check**  
For the experimental LOOK controls, log each predicate separately. The fractional and double variants scale only the translation cutoff in this branch. Forcing a search on each eligible step still leaves transform validity and later geometry tests in place.

- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L340–348](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L340-L348) · maxTransformPositionDelta and convex thresholds
- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L355–385](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L355-L385) · invalidate_BoxConvex
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2286–2322](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2286-L2322) · choose invalidation rule
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2325–2365](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2325-L2365) · record decision and reference pose

<a id="np-scratch"></a>

### 26 · Assemble the convex search in B space

The second stage decodes geometry and counts, then sets separate distances for contact admission and point replacement.

**Reads**  
shapeRef0 / shapeRef1 · PxgShape::scale · hullOrMeshPtr · transformCache · contactDistance[] · packed mNbContacts

**Writes or changes**  
CollideScratch::vA / vB · inSphereRadius0 / inSphereRadius1 · contactDistance · replaceBreakingThreshold · initialNbContacts

Stage 2 sorts the shapes again. A warp reads the transforms, packed hull counts and internal extents. The upper count bits preserve how many anchors were present before refresh. The low byte gives the survivors. The match radius for incremental replacement is `0.05 × minMargin`.

For the polygonal path the search distance is the sum of the two indexed contact distances. `expandedMargin` is zero there. The internal radius for witness ranking comes from `extents.w`. Both minimum-scale adjustments in the pinned code test `shape1.type == eBOX`. Trace those actual inputs when reasoning about scaled pairs.

`prepareVertices` scales vertices in the mesh scale frame. It then transforms A into B space. Both support sets now share coordinates.

| Condition | Effect or alternative |
|---|---|
| Both cached world transforms are valid | Call `collide` with the prepared pair and current survivor count. |
| A transform fails `isValid()` | Leave the intersection result false. The output suppression bit distinguishes this step from a successful search. |
| A is a sphere or capsule | Use a centre or segment and add radius to the admission distance. Later contact construction has specialised branches. |

**What to check**  
Capture the three independent lengths used for pair admission, replacement and face ranking. Changing the witness tolerance does not directly change the contact distance.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2394–2437](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2394-L2437) · convexConvexNphase_stage2Kernel_core
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2439–2475](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2439-L2475) · shape data and expandedMargin
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2505–2558](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2505-L2558) · packed geometry and radius
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2572–2611](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2572-L2611) · count unpack and validity
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1272–1275](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1272-L1275) · prepareVertices calls
- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L284–313](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L284-L313) · prepareVertices

<a id="np-simplex"></a>

### 27 · Choose the GJK seed and search direction

The kernel can reconstruct a simplex from cached support indices or start from the relative translation.

**Reads**  
mNbWarmStartPoints · mWarmStartA / mWarmStartB · vA / vB · aToB.p

**Writes or changes**  
GjkCachedData::vertices · GjkCachedData::size · initialDir · cacheMask

Gilbert–Johnson–Keerthi (GJK) distance search works on differences between support vertices. `collide` reads the simplex count from lane 13 and two packed index words from lanes 14 and 15. One byte per shape per vertex identifies the source pair. A cached vertex is reconstructed as `vA[aIndex] − vB[bIndex]` using the current coordinates.

The fresh initial direction is `aToB.p` when it has nonzero squared length and +X otherwise. Inside GJK the cached simplex can take priority. This geometric seed is distinct from cached manifold anchors and from the solver’s stored impulses.

| Condition | Effect or alternative |
|---|---|
| A cached candidate satisfies `dot(dV, simplexV) < upperBound` | Use the lowest available candidate and advance the cache mask. |
| No eligible cached candidate remains | Clear the mask and query fresh support points along opposing directions. |
| A warm-started simplex degenerates | Restart cold. A degenerate cold search instead breaks out of its iteration. |

**What to check**  
Log the actual incoming count and indices, especially across consecutive regenerations. The final store bounds described below merit a direct check before assuming any cached index was reused.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1278–1304](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1278-L1304) · collide warm-start input
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1318–1331](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1318-L1331) · initial direction
- [`physx/source/gpunarrowphase/src/CUDA/gjk.cuh` L223–250](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/gjk.cuh#L223-L250) · gjk initialisation
- [`physx/source/gpunarrowphase/src/CUDA/gjk.cuh` L262–282](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/gjk.cuh#L262-L282) · cached and fresh candidates
- [`physx/source/gpunarrowphase/src/CUDA/gjk.cuh` L315–325](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/gjk.cuh#L315-L325) · cold restart

<a id="np-gjk"></a>

### 28 · Bound separation and construct a witness pair

GJK compares distance bounds with the pair’s contact range and returns distant, close or overlapping.

**Reads**  
vA / vB · initialDir · minSep · convergenceRatio · cached simplex

**Writes or changes**  
GjkResult · lowerBound / upperBound · direction · closestPointDir · closestPointA / closestPointB

The caller uses `convergenceRatio = 1 − 0.000225`. A fresh support query chooses A along `−dV` and B along `dV`. Its projected difference can raise the lower bound. When it does, `output.direction` records `−dV`. The closest simplex point supplies the upper bound. The feature update handles a vertex, segment, triangle or tetrahedron and can restore a prior simplex when progress stalls.

For a close result, `closestPointDir` is the normalised negative closest vector. A’s witness comes from one vertex, segment interpolation or triangle barycentrics. The other witness is reconstructed as `A + upperBound × closestPointDir`. The bound direction and the closest-vector direction can differ.

| Condition | Effect or alternative |
|---|---|
| Lower bound exceeds `minSep` or reaches the convergence fraction of the upper bound | Stop the bound search when the lower bound improves past either criterion. The feature loop also ends at zero upper bound or convergence. |
| `upperBound == 0` | Return `eOVERLAP` and leave the simplex for penetration search. |
| `lowerBound > minSep` after the overlap test | Return `eDISTANT`. The outer collision routine returns false without clipping. |
| Remaining case | Return `eCLOSE` with the interpolated witnesses. A positive gap within range can generate contacts. |

**What to check**  
Log the final simplex indices and both directions with full precision. A printed world separation cannot recover the intermediate witness location or tell whether GJK stopped on convergence.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1264–1269](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1264-L1269) · convergence ratio
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L758–768](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L758-L768) · runGJK
- [`physx/source/gpunarrowphase/src/CUDA/gjk.cuh` L278–289](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/gjk.cuh#L278-L289) · support bound
- [`physx/source/gpunarrowphase/src/CUDA/gjk.cuh` L298–348](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/gjk.cuh#L298-L348) · simplex update and stopping rules
- [`physx/source/gpunarrowphase/src/CUDA/gjk.cuh` L351–397](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/gjk.cuh#L351-L397) · result and witness construction
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1330–1338](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1330-L1338) · collide result gate

<a id="np-epa"></a>

### 29 · Resolve overlap and inconsistent directions with EPA

The expanding polytope algorithm (EPA) can replace GJK’s direction and both witnesses before face selection.

**Reads**  
GjkResult · gjkOutput.direction / closestPointDir · GjkCachedData · inSphereRadius0 / inSphereRadius1

**Writes or changes**  
bestDir · bestVerts · gjkOutput.degenerate · updated witnesses and bounds

`collide` calls EPA on overlap or a close result whose two directions have dot product below 0.999. EPA initialises from a tetrahedron when the simplex has four vertices, otherwise it takes the smaller-simplex entry. Each expansion selects a nearest live triangle, obtains support in its outgoing direction and compares the support distance to the triangle distance. The absolute convergence allowance is `0.5 × (radiusA + radiusB) × (1 − convergenceRatio)`.

The loop is bounded by `EPA_MAX_VERTS = 18`. The code interpolates a witness on A using the chosen triangle and computes B by subtracting `bestDir × lowerBound`. EPA can return close when its lower bound is negative. The caller continues to shape-specific contact generation after this block.

| Condition | Effect or alternative |
|---|---|
| `eCLOSE` with direction dot ≥ 0.999 | Bypass EPA, retaining the GJK witnesses. |
| Absolute support gap ≤ `releps` | Record the current triangle and direction, then finish. A nearest-triangle distance exceeding the prior upper bound also stops expansion. |
| EPA reports a degenerate replacement | Clear the simplex count, retry GJK and EPA once and use the updated output. The source shows a single retry. |
| Type A is a sphere or capsule | Use the corresponding direct or face/edge handling. The remaining polygonal path calls `generateConvexContacts`. |

**What to check**  
Log whether EPA ran, why, and whether it retried. Compare the final normal and witnesses with the inputs to the incremental manifold, then compare those with the first GJK result.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1332–1372](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1332-L1372) · collide EPA gate and retry
- [`physx/source/gpunarrowphase/include/schlockShared.h` L124–126](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/schlockShared.h#L124-L126) · EPA_MAX_VERTS
- [`physx/source/gpunarrowphase/src/CUDA/epa.cuh` L366–406](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/epa.cuh#L366-L406) · epa initialisation
- [`physx/source/gpunarrowphase/src/CUDA/epa.cuh` L408–456](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/epa.cuh#L408-L456) · triangle and support bounds
- [`physx/source/gpunarrowphase/src/CUDA/epa.cuh` L464–503](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/epa.cuh#L464-L503) · replaceTriangle and witness output
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1422–1442](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1422-L1442) · shape dispatch

<a id="np-seed"></a>

### 30 · Insert the direct witness before clipping

The direct witness can replace a nearby cached contact, append to the set or compete for one of four slots.

**Reads**  
closestPointA / closestPointB · gjkOutput.direction · replaceBreakingThreshold · surviving anchors

**Writes or changes**  
localNor · incremental manifold · numManifoldContacts · fullContactGen

The code first combines the surviving local normals and normalises the sum, or leaves `localNor` zero for an empty set. Let `n` be the final search direction. The direct pair enters `addManifoldPoint` as A transformed back to its own frame, B in B space, local normal `−n` and signed gap `(witnessB − witnessA)·n`.

The full-generation test runs after insertion. It compares the previous normal against the new orientation and uses both the original pre-refresh count and the updated count. Later clipping may overwrite this initial set.

| Condition | Effect or alternative |
|---|---|
| The squared distance on A or B is strictly below `replaceBreakingThreshold²` | Replace the lowest matching slot. Either side suffices. |
| No match and fewer than four points | Append the witness. A full set instead runs a five-to-four reduction on the local B locations. |
| `initialNbContacts > 1`, `localNor·(−n) < 0.707106781`, or updated count below four | Try full face generation. If all three predicates are false the incremental set remains. |

**What to check**  
Capture the set before insertion, after insertion and after clipping. The V2 separated-witness and V3 signed-witness guards operate later, at the point where a nonempty clip would replace the set.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L487–521](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L487-L521) · calculateLocalNormal
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L529–578](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L529-L578) · addManifoldPoint
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L837–868](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L837-L868) · generateConvexContacts seed and fullContactGen
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2572–2589](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2572-L2589) · replacement and counts

<a id="np-selector"></a>

### 31 · Rank the hull planes around each witness

An inclusive signed-distance admission test followed by a strict distance-band test can select the opposite face.

**Reads**  
shape-space witnessPt · pPolygonPlanes · scale / rot · radius · toleranceLength · direction n

**Writes or changes**  
localWitness · minDist · bestProjection · bestPlaneAIdx / bestPlaneBIdx

The selector converts the witness to vertex space by rotating into the scale frame, dividing componentwise by scale and rotating back. Its tolerance is `T = clamp(0.01 × radius, 0.01 × toleranceLength, 0.05 × toleranceLength)`. For each outward plane, `pd = plane.distance(localWitness)`. The original code assigns the signed `pd` to accepted planes and `PX_MAX_F32` to rejected ones. It reduces the minimum over the warp.

The second pass recomputes exactly that ranking value. Only values strictly less than one tolerance above the minimum compete by normal alignment. A selects with `aToB.rotateInv(−normal)`, B with `normal`. Each chooses the smallest projection onto its own supplied direction.

For a unit-scale slab with a witness on one face, suppose the near and opposite planes give 0 and `−T`. Both pass admission. The opposite plane sets the minimum. The near plane misses the strict band by equality. At tolerance length 1 m and a sufficiently small internal radius, T is 10 mm. The equality is in the computed floats, so authored thickness alone cannot determine it.

| Condition | Effect or alternative |
|---|---|
| `pd >= −T` | Admit the plane, including equality. Otherwise use the sentinel. |
| Minimum equals `PX_MAX_F32` | Use the maximum ranked lane’s retained index and return early. The sentinel participates in this reduction, so this fallback gives no guarantee of nearest geometry. |
| `T > toleranceDist − minDist` and the projection improves the local best | Record the polygon, then reduce minimum projection and broadcast its index. |

**What to check**  
Trace both plane passes, including `pd`, the gate, ranked value, best projection and winning index. V1 through V5 rank admitted planes by `PxAbs(pd)` in both passes. They retain the signed admission gate. That change does not make the final physical separation unsigned.

- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L18–24](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L18-L24) · PCM_WITNESS_POINT_LOWER_EPS / UPPER_EPS
- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L256–265](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L256-L265) · shape2Vertex
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L588–644](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L588-L644) · getPolygonIndexFromLocalWitness first pass
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L647–674](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L647-L674) · projection pass
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L870–887](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L870-L887) · two selector calls

<a id="np-reference"></a>

### 32 · Select the reference face and orient the contact normal

The comparison of absolute face projections chooses which polygon owns the clipping axis and which normal sign reaches the cache.

**Reads**  
bestPlaneAIdx / bestPlaneBIdx · polygon planes and descriptors · normalIn0 · aToB

**Writes or changes**  
referenceProject / incidentProject · reference polygon · incident polygon · oriented clipping axis

A and B refer to the internally ordered shapes. The code initially names B the reference polygon and A the incident polygon. It transforms each normal through the mesh scale and normalises each plane. B’s score is the absolute dot of its normal with the search direction. A’s is the absolute dot with the opposite direction rotated into A. It then moves A’s plane into B space. Absolute scores do not encode whether a face was on the intended side.

The clipping call uses the selected reference plane’s own normal. A preliminary check compares the search direction with both face normals. The descriptor’s vertex-list offset and count give ordered vertices from `vA` and `vB`.

| Condition | Effect or alternative |
|---|---|
| Either absolute dot with the search normal is below `1e−6` | Skip both clipping calls and keep the incremental contact set. |
| `referenceProject > incidentProject` | Clip with B first. For a clipped B anchor `pb`, reconstruct `pa = pb + nB × sep` and store `nB`. |
| A scores higher or the scores tie | Clip with A first. Reconstruct `pb = pa + nA × sep` and store `−nA`. Both coordinates here refer to B space before conversion of the A anchor. |

**What to check**  
Save both raw scores before deciding reference side. Early geometry-type sorting, the score tie-break and the experimental reversal of two contact points are three independent kinds of ordering.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L889–915](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L889-L915) · plane transforms, projections and orthogonality
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L917–936](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L917-L936) · vertex gather and B-reference call
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L938–960](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L938-L960) · B-reference reconstruction
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L962–994](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L962-L994) · A-reference call and reconstruction

<a id="np-clip"></a>

### 33 · Construct clipped points from vertices and crossing edges

The clipper produces signed distances to the reference plane and can return zero, one or several points.

**Reads**  
plane0 / plane1 · v0 / v1 · nbVerts0 / nbVerts1 · axis · contactDist

**Writes or changes**  
in0 / out0 / in1 / out1 masks · TemporaryContacts::pos / sep · nbContacts

Inside `polyClip`, 0 is the chosen reference. For an incident vertex the gap is `s1 = plane0.distance(v1)` and its projection is `v1 − s1 × axis`. For a reference vertex the corresponding gap is `s0 = −plane1.distance(v0) / (plane1.n·axis)`. Each reference edge builds a side plane with `edge × axis`. Incident edges use the opposite cross-product order. A vertex exactly on a boundary sets neither the strictly inside nor the strictly outside bit.

The first pass adds projected incident vertices inside the reference boundary. A reciprocal pass adds reference vertices inside the incident boundary. If required, cross masks identify intersecting edges, and the code interpolates the reference-edge separation at the intersection. `addContacts` admits only `sep < contactDist` and packs active lanes by population count. It imposes no lower bound on penetration.

| Condition | Effect or alternative |
|---|---|
| All incident vertices are inside the reference | Return immediately after the first pass. The reciprocal test has a corresponding early return. |
| Both edge-crossing masks agree | Interpolate at `lambda`. A zero denominator gives the separation sentinel rather than an accepted crossing. |
| No clip candidates survive | The caller falls through with the incremental manifold. Nonempty clips take the stock replacement path, with additional guards only in experimental builds. |

**What to check**  
Capture raw gaps and counts before reduction. Storage is bounded at 32 entries but the running count adds the full ballot population. In the local variants, V2 checks whether an aligned separated witness is closer than every clip point. V3 also checks certain penetrating edge witnesses with exactly two supporting vertices on each hull.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L64–86](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L64-L86) · TemporaryContacts and addContacts
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L89–136](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L89-L136) · polyClip incident vertices
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L140–160](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L140-L160) · reciprocal vertices
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L163–190](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L163-L190) · edge crossings
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L938–959](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L938-L959) · first nonempty clip
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L970–999](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L970-L999) · second nonempty clip and fallthrough
- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L17–22](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L17-L22) · NUM_TMP_CONTACTS_PER_PAIR

<a id="np-reduce"></a>

### 34 · Reduce the contact set and commit local anchors

The stock writer uses a lane mask to store up to four contacts, replacing the incremental manifold on a successful clip.

**Reads**  
TemporaryContacts · point and separation · normal · allMask

**Writes or changes**  
selection mask · mLocalContactA / mLocalContactB · mLocalNormal_PenW · numManifoldContacts

A nonempty clip of up to four points uses every participating lane. For larger clips `reduce<false,false,4>` starts from the minimum separation and the farthest point by squared distance. It forms a transverse direction with `normal × (point1 − point0)`. The remaining candidates are scored along that direction. The active implementation is the `#else` block beginning near line 389. The other two versions above are disabled.

`writeContacts` uses an exclusive bit scan to assign dense slots in lane order. Each slot receives both local anchors and one B-space normal with separation in W. The returned count is the mask population. The clip path replaces the previous set even if just one clipped point remains.

| Condition | Effect or alternative |
|---|---|
| More than four clipped candidates, or a fifth incremental candidate | Reduce the set to four. The incremental call uses local B coordinates, while the clip uses points on its reference polygon. |
| The selected transverse maximum and remaining minimum have the same strict sign | Replace that minimum choice by the largest remaining projection. Otherwise retain the opposing extrema. |
| The selected lane bit is clear | Write nothing for that lane. With clustering disabled the selected set goes directly to the writer. |

**What to check**  
Compare support span, point order and impulses alongside the point count. Before stock replacement, V4 can preserve a supported separated witness plus a distinct single clip point. The Flip control reverses that pair. V5 attempts a tangent extension against both hulls and retains the original pair if validation fails. These branches belong to local patches, not the cited stock source.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L49–60](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L49-L60) · writeContacts
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L389–444](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L389-L444) · active reduce implementation
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L448–479](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L448-L479) · optional clustering and mask overload
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L565–578](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L565-L578) · incremental reduction
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L943–959](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L943-L959) · B clip reduction
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L977–993](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L977-L993) · A clip reduction

<a id="np-persist"></a>

### 35 · Separate cached anchors from the current output count

The search result can suppress this step’s output while retaining anchors in the persistent record.

**Reads**  
bIntersection · numManifoldContacts · GjkCachedData · mNbContacts

**Writes or changes**  
persistentContactManifoldMoreData[12] · mNbContacts high bit · warm-start index candidates

When stage 2 runs, lane 12 forms `numManifoldContacts | (bIntersection ? 0 : 0x80000000)`. A distant GJK result returns false. Invalid transforms can also leave `bIntersection` false. A true result does not guarantee emitted points, since the finish kernel still checks each separation.

There is a separate implementation detail for the GJK seed. `runGJK` packs the candidate simplex size and vertex indices into lane-local words 13–15. Stage 2 reads a header that includes a `float4` position, two aligned quaternions and four words. The final store instead computes `constantDataSize` with `sizeof(float)` for that position. With 16-byte quaternions, 4-byte floats and 4-byte words, the written range is lanes 9–12, inclusive. That includes the count word but excludes 13–15. The direct anchor writes are separate.

| Condition | Effect or alternative |
|---|---|
| `bIntersection == false` | Set the high bit on the surviving count. The finish kernel masks it off in the cache and treats the local output count as zero. |
| `bIntersection == true` | Store the new count without the suppression bit. Finish still applies the per-point contact-distance test. |
| Stage 1 reused the manifold | Stage 2 did not run for this pair. The finish kernel consumes the refreshed count directly. |

**What to check**  
Confirm struct sizes and capture words 12–15 before and after the kernel and at the next search. The source-level mismatch warrants a trace. It does not demonstrate that a particular run lost its seed or caused an ejection.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L773–796](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L773-L796) · runGJK packed index candidates
- [`physx/source/gpunarrowphase/include/PxgPersistentContactManifold.h` L19–30](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/PxgPersistentContactManifold.h#L19-L30) · persistent record layout
- [`physx/source/gpucommon/include/AlignedQuat.h` L372–380](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/include/AlignedQuat.h#L372-L380) · PxAlignedQuat storage
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2562–2570](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2562-L2570) · stage 2 header read
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2593–2618](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2593-L2618) · stage 2 write bounds
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2633–2641](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2633-L2641) · stage 2 skip
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1682–1693](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1682-L1693) · finish suppression bit

<a id="np-emit"></a>

### 36 · Filter world points and reserve contact storage

The finish kernel builds a common normal and converts accepted B anchors into the contact stream used by solver preparation.

**Reads**  
mLocalContactB · mLocalNormal_PenW · t1 · contactDistance[] · insertAveragePoint · patchAndContactCounters

**Writes or changes**  
world normal · PxContact point and separation · contactPoints · contactForces · scratch contact count

The finish pass reorders transform references as needed, but keeps the original material indices. It sums the active B-local normals before filtering by gap. At squared magnitude ≥ `1e−5` it normalises the sum. Otherwise it falls back to the individual normal, with lane zero publishing the group normal. B’s world rotation and the original flip flag establish the output sign.

Each point is `t1.transform(localB)`. Separation is `normPen.w − radius`, with zero radius correction for polygonal pairs. A ballot counts points within the sum of the two contact distances. A warp reserves point and force-index storage atomically, then uses population counts for the individual offsets. The force pointer is a destination for later writeback.

| Condition | Effect or alternative |
|---|---|
| `sep <= contactDist` | Emit the candidate. The inclusive finish comparison differs from the strict clipping admission test. A small positive separation can reach preparation. |
| Average-point creation is enabled and more than one point passes | Reserve one additional slot and write the averaged position and separation first. The averaging code selects the first count lanes, while individual records follow the keep mask. Inspect both if the mask has holes. |
| A contact or force reservation reaches or exceeds its byte limit | Set the respective overflow error. Invalid contact storage clears the group count. The force reservation has its own sentinel. Check both buffer counters. |

**What to check**  
Compare the active PCM count with the kept point mask and the optional average flag. Four cached slots can yield five stream entries. Count contacts per pair before comparing with a scene-wide report.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1635–1674](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1635-L1674) · finish pair orientation
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1695–1733](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1695-L1733) · averaged normal
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1735–1754](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1735-L1754) · world points and keep mask
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1760–1795](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1760-L1795) · reserve output storage
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1797–1850](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1797-L1850) · writeContactsToStream4threads emission

<a id="np-patch"></a>

### 37 · Build one convex patch and combine materials

The patch supplies a shared world normal, material response and point count to the next stage.

**Reads**  
shape0.materialIndex / shape1.materialIndex · PxsMaterialData · contactParams · patchBytesLimit

**Writes or changes**  
PxContactPatch · materialFlags · combined friction, restitution and damping · cmOutputs.contactPatches

`finishContactsKernel` sets the contact start index and internal flags to zero. A nonempty convex pair contributes a single patch. Each warp reserves `sizeof(PxContactPatch) × popcount(patchMask)` bytes and locates each pair’s patch by counting lower active lanes. The writer assembles 16 words, including default unit inverse mass and inertia scales, the normal, material response, contact count and both material indices.

`combineMaterials` calls the shared `PxsCombineMaterials`. Ordinary coefficients select the higher-priority combine mode for the pair. The scalar operation can be average, minimum, product or maximum. A negative restitution encodes compliance and changes the mixing rules.

| Condition | Effect or alternative |
|---|---|
| The union of material flags disables friction | Set both frictions to zero and add the disable-strong-friction flag. Otherwise clamp dynamic friction to at least zero and static friction to at least the dynamic value. |
| Exactly one restitution is negative | Choose the minimum restitution and maximum damping. If both are compliant and exactly one uses acceleration mode, use that side’s restitution and damping. |
| Patch reservation ends beyond `patchBytesLimit` | Set the patch-overflow error, clear the affected output counts and replace the touch and patch change flags to reflect no patch. The patch limit uses strict `>`. |

**What to check**  
Log the combined patch properties for each shape pair. An explicitly zero friction coefficient and a disabled-friction flag can produce the same coefficient but set different solver flags.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1870–1916](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1870-L1916) · patchConstants and patchOffsets
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1978–1983](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1978-L1983) · writePatchesToStream4threads
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2030–2037](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2030-L2037) · initialise patch fields
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2078–2116](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2078-L2116) · reserve and bound patches
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2119–2144](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2119-L2144) · material combination and stream writer
- [`physx/source/gpunarrowphase/src/CUDA/materialCombiner.cuh` L12–28](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/materialCombiner.cuh#L12-L28) · combineMaterials
- [`physx/source/lowlevel/software/include/PxsMaterialCombiner.h` L13–60](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/include/PxsMaterialCombiner.h#L13-L60) · combineScalars and restitution
- [`physx/source/lowlevel/software/include/PxsMaterialCombiner.h` L70–116](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowlevel/software/include/PxsMaterialCombiner.h#L70-L116) · damping and friction

<a id="np-events"></a>

### 38 · Distinguish touch changes from patch-count changes

A pair’s prior touch status and its emitted contact count drive one event flag, while patch-count changes drive a second.

**Reads**  
oldStatusFlags · nbContacts · prevPatches · cmOutputs · mCpuContactManagerMapping

**Writes or changes**  
eHAS_TOUCH / eHAS_NO_TOUCH · touchChangeFlags · patchChangeFlags · mLostFoundPairsOutputData · workUnit.mStatusFlags

The finish kernel reads the old packed status, clears the touch-known bits and chooses the new state from whether any contacts were emitted. It saves the old patch count as `prevPatches`. For this convex path the new patch count is zero or one. The test happens before a reaction impulse exists. A contact inside the allowed gap can therefore participate without pushing the other body.

`compactLostFoundPairs` scans a contiguous array of twice the pair count. The first half marks touch changes. The second marks patch changes. The compaction functor writes manager pointers, current and previous patch counts and status. The split offset and total count let the CPU fetch these groups separately. One pair can occur in both groups.

| Condition | Effect or alternative |
|---|---|
| Touch presence differs from the previous step or previous touch was unknown | Set the touch-change flag. A known touching pair can change every contact location and still generate no new touch event. |
| `prevPatches != numPatches` | Set the patch-change flag independently. A one-patch to one-patch transition leaves this flag clear. |
| CPU processes a changed manager with a valid pointer | Cache the new status on the work unit, mark its manager index and count it as new or lost according to whether patches remain. |

**What to check**  
Keep the point stream, touch transitions and eventual application callbacks separate. A zero-impulse contact, a sleeping pair and a lost touch require different evidence. Check old status and counts before interpreting missing reports.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2037–2076](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2037-L2076) · finishContactsKernel status fields
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2095–2110](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2095-L2110) · patch overflow override
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L621–679](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L621-L679) · compactLostFoundPairs
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1446–1459](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1446-L1459) · prepareLostFoundPairs_Stage1
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1483–1498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1483-L1498) · CompactContactManagersFunctor
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L1521–1535](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L1521-L1535) · prepareLostFoundPairs_Stage2
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L1711–1763](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L1711-L1763) · fetchLostFoundPatchData
- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L599–648](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L599-L648) · processResults manager changes
- [`physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp` L1998–2020](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNarrowphaseCore.cpp#L1998-L2020) · fetchNarrowPhaseResults touch and patch totals

<a id="np-handoff"></a>

### 39 · Resolve the patch in solver preparation

The solver maps a bucket-local contact-manager record to patch, point and writeback offsets for a contact batch.

**Reads**  
mNpOutputIndices · mCmOutputOffsets · mRestDistances · prevFrictionPatchCount · cmOutput.nbContacts / nbPatches · contactPoints / contactPatches / contactForces

**Writes or changes**  
PxgBlockContactData · PxgBlockContactPoint · mFrictionPatchIndex · mWriteback · mRestDistance

In `constraintContactBlockPrePrepLaunch` the code decodes the bucket from `npIndex` and adds the shifted pair index to the bucket’s output offset. The same slot supplies the shape interaction, rest distance and torsional data. Pointer differences against the compressed stream bases give patch, point and force indices. The previous friction patch count is addressed by edge. It serves a different purpose from the geometric PCM count.

The preparation helper reads the patch’s start index and count, normal, restitution, damping, friction, response flags and mass scales. The work unit supplies the rest distance separately. A warp allocates enough block entries for its largest contact count. The writeback index starts at the pair’s force index plus the patch’s first contact. Subsequent constraint construction and impulse solving determine the actual reaction.

| Condition | Effect or alternative |
|---|---|
| `totalContacts != 0` and `patchIndex < cmOutput.nbPatches` | Resolve available compressed patch and point streams and use the selected patch’s count. Otherwise the lane has no active contact patch to prepare. |
| `eFORCE_NO_RESPONSE` set on the patch | Bypass normal response preparation in this helper. Presence in a stream alone is insufficient to infer an active constraint. |
| The batch contains articulation contacts | Reserve articulation response entries as well as the block contact and friction storage. |

**What to check**  
Follow one manager index, patch index and point through to `mWriteback`. Preserve the signed gap and world point before applying rest-distance, velocity or impulse logic. A change of lever arm can change torque even if normal separation stays constant.

- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L723–734](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L723-L734) · constraintContactBlockPrePrepLaunch
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L936–983](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L936-L983) · resolve manager output and patch
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L991–1028](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L991-L1028) · allocate block and writeback
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L141–186](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L141-L186) · createSolverContactConstraintDescsFromPatchWithSharedMem
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L189–233](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L189-L233) · response scales, solver flags and rest distance

## Motion

<a id="motion-submit"></a>

### 40 · Start one simulation interval

Each positive step supplies the time available for forces, joint motion and constraint response.

**Reads**  
Requested duration H and simulation clock · Attached scene · Current body and joint state

**Writes or changes**  
Scene elapsed time · Collision and advance dependencies · Dynamics work for the current interval

`ovphysx_step_sync` submits the current time and requested duration, then waits for results. In the scene, `simulate` stores the nonzero duration in both the scene and its dynamics context. It connects collision work to the advance task. Kinematic setup and dirty-interaction processing belong to this preparation.

The ordinary gripper loop issues 4 ms calls. The setup and open-settle calls precede measured frame 0. Smaller application steps change how often this pipeline runs. Changing a solver iteration count instead subdivides work inside a call. The process wall clock does not supply the physical interval.

| Condition | Effect or alternative |
|---|---|
| The wrapper rejects the duration, attachment or next clock value | Exit without completing the normal step. |
| `timeStep != 0` in `Sc::Scene::simulate` | Store the time and release task dependencies. A zero duration bypasses this block. |
| The GPU dynamics or broad-phase path is active | The advance task chain includes body, dynamics, post-partition and controller updates. The host-only chain is shorter. |

**What to check**  
Label a trace with the exact application duration H, the host frame number and, separately, the solver’s position and velocity iterations. A recorded end state cannot uniquely reconstruct the incoming velocities.

- [`ovphysx/src/ovphysx/ovphysx.cpp` L2795–2834](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysx.cpp#L2795-L2834) · ovphysx_step_sync · input and submission
- [`ovphysx/src/ovphysx/ovphysx.cpp` L2838–2868](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysx.cpp#L2838-L2868) · ovphysx_step_sync · fetch and clock
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L76–99](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L76-L99) · stepSetupCollide and Sc::Scene::simulate
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1394–1415](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1394-L1415) · advanceStep · task dependencies

<a id="motion-kinematic"></a>

### 41 · Derive prescribed motion from a kinematic target

Kinematic bodies supply motion to the solver through a target pose or a surface velocity.

**Reads**  
Current mass-frame pose · Kinematic target · Inverse frame duration

**Writes or changes**  
Linear and angular velocities for the kinematic body · Static and kinematic solver entries

For a moved kinematic body, the controller computes `v = (pTarget − pNow) / H`. The positions are in the centre-of-mass frame. It forms `dq = qTarget × conjugate(qNow)` using quaternion multiplication, chooses the shorter equivalent rotation and converts its axis and angle to `ω = axis × angle / H`. A moving kinematic can therefore push a dynamic neighbour despite following a prescribed target.

The dry support probe sets its support body kinematic and targets its existing pose. A fixed articulation base has different semantics. The fingers remain links with moving joint coordinates, and the gripped plate is dynamic.

| Condition | Effect or alternative |
|---|---|
| `BF_KINEMATIC_MOVED` with a valid target | Clear the settling flags, calculate both velocities and store them on the body core. |
| The relative quaternion has negative scalar part | Negate all four components before extracting the short angle. |
| No movement and no explicit surface velocity | Set both rates to zero. A surface-velocity override bypasses that reset. |

**What to check**  
Inspect the body’s kinematic flag and target, not just its measured speed. A dynamic body at rest, a fixed articulation root and a held kinematic can all report zero velocity.

- [`physx/source/physx/src/NpRigidDynamic.cpp` L101–116](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.cpp#L101-L116) · Kinematic target in the body frame
- [`physx/source/simulationcontroller/src/ScKinematics.cpp` L37–77](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScKinematics.cpp#L37-L77) · BodySim::calculateKinematicVelocity
- [`physx/source/simulationcontroller/src/ScKinematics.cpp` L121–144](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScKinematics.cpp#L121-L144) · Sc::Scene::kinematicsSetup
- [`physx/source/gpusolver/src/PxgContext.cpp` L917–940](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L917-L940) · copyToSolverBodyStaticAndKinematic

<a id="motion-effort"></a>

### 42 · Convert accumulated forces and impulses into motion inputs

The controller distinguishes a one-step velocity change from a continuous acceleration before it prepares rigid bodies and links.

**Reads**  
Force, torque and force mode · Inverse mass and world inverse inertia · Per-step and per-second velocity modifications

**Writes or changes**  
Velocity increment or external acceleration · Changed body indices · Link accelerations and dirty flag

For force mode, linear acceleration is `F / m` and angular acceleration uses the world inverse inertia applied to torque. The body update forms `Δv = ΔvStep + H a` and the analogous angular change. An impulse contributes to the step term. The code can divide this combined increment by H when a downstream component expects acceleration.

For example, 0.10 N applied to a 1.24 kg plate for 4 ms contributes about 0.000323 m/s along the applied direction before contact effects. This force belongs to the load variant. The original close command changes a joint drive target and does not inject this force into the plate.

| Condition | Effect or alternative |
|---|---|
| Force mode is `eFORCE` or `eACCELERATION` | Accumulate an acceleration, converting force or torque where needed. The impulse and velocity-change modes contribute a one-off increment. |
| A link acceleration buffer is supplied | Write the equivalent acceleration there. The articulation raises `eDIRTY_EXT_ACCEL` if any link applied a change. |
| TGS uses per-iteration loads or GPU dynamics tracks body accelerations | Stage a nonzero external acceleration for the solver. Otherwise the ordinary rigid-body path can update core velocities directly. |

**What to check**  
Trace the force mode and chosen staging path before adding anything to the incoming velocity. Applying a recorded increment again would count the same force twice.

- [`physx/source/physx/src/NpRigidBodyTemplate.h` L509–563](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L509-L563) · NpRigidBodyTemplate::addSpatialForce
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1826–1837](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1826-L1837) · ScBeforeSolverTask::runInternal
- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L659–688](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L659-L688) · BodySim::updateForces · combine increments
- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L700–722](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L700-L722) · BodySim::updateForces · route the result
- [`physx/source/simulationcontroller/src/ScArticulationSim.cpp` L470–488](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScArticulationSim.cpp#L470-L488) · Sc::ArticulationSim::updateForces
- [`physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp` L760–789](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp#L760-L789) · PxgBodySimManager::updateBodies

<a id="motion-launch"></a>

### 43 · Dispatch the free plate and the linked fingers

GPU dynamics launches separate calculations for ordinary dynamic rigid bodies and articulated mechanisms.

**Reads**  
Active island nodes · Kinematic, rigid and articulation counts · H, gravity and the force scheduling flag

**Writes or changes**  
Packed body ranges · GPU articulation work · Rigid pre-integration launch

The GPU context reserves index 0 for the world. Kinematics follow, then the ordinary dynamic bodies. Articulation entries in the active-node list start at `1 + kinematicCount + bodyCount`. The rigid pre-integration range starts at `1 + kinematicCount`, so it excludes the world and prescribed kinematics.

`PxgGpuIntegrationTask` starts the articulation work. `PxgGpuPrePrepTask` calls rigid pre-integration and constraint preparation. The preparation path synchronizes the unconstrained articulation output before consuming it. This is a task and stream dependency graph. The function names alone do not describe one serial time integrator.

| Condition | Effect or alternative |
|---|---|
| The rigid launch has zero blocks | Skip the rigid kernel. The articulation calculation has its own count and launch conditions. |
| TGS is active | Launch `preIntegrationLaunchTGS` and pass the external-force scheduling flag to the shared kernel helper. |
| The CPU TGS path is selected instead | The CPU iterates the active bodies and calls its own `bodyCoreComputeUnconstrainedVelocity`, followed by the host solver-body copy. |

**What to check**  
Follow the island node index and the remapped solver index for each object. A finger’s articulation index is not a second copy of a free plate’s rigid-body slot.

- [`physx/source/gpusolver/src/PxgContext.cpp` L2145–2173](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2145-L2173) · PxgGpuContext::update · indexing and duration
- [`physx/source/gpusolver/src/PxgContext.cpp` L2271–2289](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2271-L2289) · Task dependencies and world entry
- [`physx/source/gpusolver/src/PxgContext.cpp` L2044–2068](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2044-L2068) · GPU integration and pre-preparation tasks
- [`physx/source/gpusolver/src/PxgContext.cpp` L1971–1990](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1971-L1990) · doPreIntegrationGPU and doArticulationGPU
- [`physx/source/gpusolver/src/PxgContext.cpp` L1631–1638](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1631-L1638) · Unconstrained articulation synchronization
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L790–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L790-L829) · PxgTGSCudaSolverCore::preIntegration
- [`physx/source/gpusolver/src/CUDA/preIntegrationTGS.cu` L14–21](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegrationTGS.cu#L14-L21) · preIntegrationLaunchTGS
- [`physx/source/lowleveldynamics/src/DyTGSDynamics.cpp` L754–770](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/src/DyTGSDynamics.cpp#L754-L770) · CPU TGS body preparation

<a id="motion-rigid"></a>

### 44 · Form the dynamic rigid body’s unconstrained velocity

The ordinary GPU path adds accelerations, damps motion, caps speed and clears locked components in that order.

**Reads**  
Incoming centre velocity and angular velocity · Gravity, acceleration scale and user accelerations · Damping, squared speed caps and axis locks

**Writes or changes**  
Trial linear velocity · Trial angular velocity before the gyroscopic adjustment

With frame duration H and the ordinary force schedule, the helper computes `v* = (v + H(a + s g)) max(0, 1 − dLin H)` and `ω* = (ω + H α) max(0, 1 − dAng H)`. The scale s belongs to gravity. The two acceleration terms can be zero, and the gravity term is separately gated. Clamping follows damping, then locked components are written as zero.

The gripper scene requests zero gravity. The separate V5 STICK capture read linear damping 0 and angular damping about 0.05 s⁻¹ on the plate. At 4 ms the angular damping multiplier alone is about 0.9998. The stack’s first gravity-only vertical velocity instead illustrates `−9.81 × 0.004 = −0.03924 m/s`. Neither example predicts the final state once impulses act.

| Condition | Effect or alternative |
|---|---|
| Body gravity is disabled | Omit the gravity term. Under the ordinary schedule the body’s own acceleration can still contribute. |
| `skipGravityApplication` is true | The caller also zeroes both external acceleration vectors for this stage. Damping and caps still run. |
| Squared speed exceeds its configured maximum | Rescale that vector by the square root of maximum squared speed divided by current squared speed. Then enforce the lock bits. |

**What to check**  
Compare the predicted velocity with the actual solver input. `STATE.velocity` is sampled after the step and includes constraints. The unforced, unlocked zero-gravity limit is a useful check on this calculation.

- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L227–262](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L227-L262) · preIntegration · body inputs
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L54–93](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L54-L93) · getGravityAcceleration and unconstrained update
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L95–118](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L95-L118) · Speed caps and axis locks
- [`physx/source/lowleveldynamics/src/DyBodyCoreIntegrator.h` L16–58](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/src/DyBodyCoreIntegrator.h#L16-L58) · CPU bodyCoreComputeUnconstrainedVelocity

<a id="motion-inertia"></a>

### 45 · Convert angular motion into solver coordinates

The rigid kernel can account for gyroscopic motion and then stores an inertia-scaled angular state for solving.

**Reads**  
Principal inverse inertia · World orientation of the mass frame · Angular velocity and gyroscopic flag

**Writes or changes**  
World square root of inverse inertia · Gyroscopically adjusted spin · Scaled angular solver state

For a dynamic plate, let R be the mass-frame rotation and I the diagonal principal inertia. The code constructs `S = R sqrt(I⁻¹) Rᵀ`. It separately builds the corresponding square root of inertia, with zero-safe reciprocals. The solver’s packed angular entry is the latter matrix applied to the world spin. To recover physical angular velocity during integration the code applies S.

If enabled, the gyroscopic update first transforms angular velocity into the local mass frame. It computes `L = I ω`, then `Ltrial = L − H (ω × L)` and rescales the trial vector to preserve the initial magnitude where possible. Transforming back changes the direction of spin even without an external torque. This adjustment occurs before packing the scaled angular velocity.

| Condition | Effect or alternative |
|---|---|
| `eENABLE_GYROSCOPIC_GPU` is clear | Skip the gyroscopic correction. The inertia scaling used by the solver remains. |
| A principal inverse inertia is zero | Use zero in the corresponding reciprocal construction rather than dividing by zero. |
| The trial momentum has zero magnitude | Use a zero scaling ratio. A nonzero trial gets the old-to-new magnitude ratio. |

**What to check**  
Compare world spin in radians per second with the physical initial or output velocity, not with the packed angular entry. The live CCD and damping fields alone do not identify the gyroscopic flag.

- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L18–35](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L18-L35) · computeSafeSqrtInertia and transformInertiaTensor
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L266–281](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L266-L281) · preIntegration · world inertia factors
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L283–309](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L283-L309) · Gyroscopic correction and angular packing
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L320–345](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L320-L345) · Unscaled initial state and flags
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L362–374](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L362-L374) · integrateCoreTGS · physical angular velocity

<a id="motion-links"></a>

### 46 · Build each finger’s incoming velocity from the joint tree

An articulation computes its link velocities from the parent motion and active joint rates.

**Reads**  
Joint configuration and parent indices · Local motion axes · Current positions, velocities and limits

**Writes or changes**  
Per-link spatial velocity · World joint axes · Initial transforms for the step

The articulation kernel initializes motion increments and calls `jcalc` to refresh joint configuration and block data. Each link has a parent and an offset into the packed active degrees of freedom. A target is a separate input from the current joint speed. Closing a gripper does not prescribe the full world trajectory of a finger.

The incoming rate check starts with a common factor of 1. Each nonzero rate contributes `vMax / |q̇|` to the running minimum. The link pass then shifts parent motion to the child and adds each rotated motion column times its scaled rate. Here a spatial motion vector stores angular velocity in the top three entries and linear velocity in the bottom three.

| Condition | Effect or alternative |
|---|---|
| Configuration changed or the block layout needs refilling | Repopulate the link and joint blocks from the articulation arrays. Sleeping and waking can change which articulations share a block. |
| A joint’s incoming rate is zero | Skip that ratio calculation. A rate beyond its limit can scale the other incoming rates in the same mechanism. |
| A link has no active degrees of freedom | There is no independent joint-rate contribution. Parent motion can still carry the child. |

**What to check**  
At 0.1 m/s an isolated slider would travel 0.4 mm in 4 ms if that rate remained constant. Read both link velocities before inferring motion from the target or limit.

- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L406–435](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L406-L435) · jcalc · block preparation
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L725–750](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L725-L750) · jcalc · actual coordinates and rates
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L781–790](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L781-L790) · jcalc · target position
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L957–994](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L957-L994) · computeUnconstrainedVelocitiesInternal1T · initialize and check rates
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1002–1062](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1002-L1062) · Parent velocity and world motion columns

<a id="motion-bias"></a>

### 47 · Assemble link inertia, damping and force terms

The articulation path converts link properties and applied accelerations into spatial force terms that can be transmitted through the tree.

**Reads**  
Mass-frame transforms and link velocities · Mass and principal inertia · Gravity, externally supplied acceleration, damping and speed limits

**Writes or changes**  
World link inertia · External and internal force terms · Articulation centre and inverse total mass

`computeSpatialInertiaW` builds the world inertia of each link and accumulates the mass-weighted centre. The motion of each nonroot link also supplies a Coriolis term. The force vectors here use linear force in their top entries and torque in their bottom entries. That order is the dual of the motion-vector layout.

The kernel uses a signed force balance. For example, enabled gravity enters the external term as `−m g` and is negated when solving acceleration. Link damping enters the force balance instead of multiplying the final velocity of a free rigid body. The kernel bounds the damping coefficients by `1/H` and adds corrective terms when a link exceeds its speed caps.

| Condition | Effect or alternative |
|---|---|
| `mDisableGravity` is true | Leave the gravity contribution at zero. Other external accelerations still have their own path. |
| External link acceleration exists and the link does not retain it | Consume its linear and angular components and clear that entry. |
| Forces are enabled at every TGS position iteration | Store the isolated external contribution separately. Keep damping in the initial solve. Otherwise combine the external term with damping immediately. |

**What to check**  
Separate a link’s linear and angular damping from the damping gain of its joint drive. They act in different calculations. A zero-gravity scene can still contain internal motion-dependent forces.

- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1160–1198](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1160-L1198) · computeSpatialInertiaW · world inertia and centre
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1216–1233](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1216-L1233) · Motion-dependent bias
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1236–1258](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1236-L1258) · Gravity, external acceleration and angular bias
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1260–1289](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1260-L1289) · Damping and speed caps
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1291–1319](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1291-L1319) · Force schedule and total centre

<a id="motion-forward"></a>

### 48 · Propagate inertia up the tree and accelerations back down

Forward dynamics determines the link and joint velocities available to constraint preparation, with the root fixed or free as configured.

**Reads**  
Spatial inertias and bias terms · World joint motion columns · Joint effort, armature and root flags

**Writes or changes**  
Articulated inertia · Unconstrained joint rates · Link velocities for constraint preparation

The reverse pass visits children before parents. For a one-axis joint with motion column S and articulated inertia A, the scalar denominator is `D = Sᵀ A S + armature`. The solver removes mobility in that coordinate from the inertia passed to the parent, translates the remaining inertia and force terms to the parent and accumulates them there.

The downward calculation uses each parent’s acceleration to resolve its children. For a single coordinate, the update has the form `q̈ = D⁻¹ (projected effort − (A S)ᵀ aParent)`. The external and internal contributions are handled in separate passes. The kernel updates rates with `q̇ ← q̇ + H q̈`, saves the unconstrained rates and writes link motion into a flat array for constraint preparation. Contact, drive and mimic rows can still change these values.

| Condition | Effect or alternative |
|---|---|
| `D > 0` for a prismatic or revolute axis | Store `1/D`. Otherwise this branch uses zero reciprocal. Multi-axis joints use the matrix path. |
| `eFIX_BASE` is set | Set the root inverse response and root motion to zero, then continue solving child coordinates. The V5 gripper diagnostic confirmed this branch condition. |
| The base is free | Invert the assembled root spatial inertia and compute root acceleration from the force balance before descending the tree. |

**What to check**  
Inspect `mJointUnconstrainedVelocities` before comparing it with the final joint rate. The fixed root rules out whole-mechanism recoil but still allows impulses to move the sliders.

- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L417–464](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L417-L464) · PxgArticulationCore::computeUnconstrainedVelocities · launch sequence
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1423–1454](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1423-L1454) · Prismatic and revolute joint terms
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1476–1505](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1476-L1505) · Multi-axis inverse
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1599–1618](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1599-L1618) · computeArticulatedSpatialInertiaW · reverse traversal
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1628–1671](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1628-L1671) · Parent accumulation and root response
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1953–1983](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1953-L1983) · computeLinkAcceleration · root branches
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2042–2092](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2042-L2092) · External contribution and link output
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2173–2205](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2173-L2205) · Internal contribution to joint rates
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2226–2235](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2226-L2235) · Updated flat velocity buffer

<a id="motion-substeps"></a>

### 49 · Decide when an external load changes velocity

The scene can apply an external acceleration once for the frame or distribute it across TGS position iterations.

**Reads**  
eENABLE_EXTERNAL_FORCES_EVERY_ITERATION_TGS · Frame duration and position iteration count · External acceleration and body references

**Writes or changes**  
Pre-integrated or deferred load · Per-copy rigid velocities · Updated articulation substep motion

The OVPhysX scene descriptor defaults this option to false. The TGS context reads the runtime flag. When it is active, the ordinary rigid helper skips gravity and both external acceleration vectors at frame start, but still computes damping and speed limits. The TGS position loop then schedules rigid and articulation updates using `h = H / positionIterations`.

For example, at H = 4 ms and 64 position iterations, h = 62.5 µs. A constant acceleration integrated over 64 such intervals has the same isolated sum as over one H. Its interaction with intervening constraints can differ. The original gripper’s gravity is zero, and changing a drive target is not a user-applied force.

| Condition | Effect or alternative |
|---|---|
| The scene uses PGS | The OVPhysX parser clears this TGS-only option. |
| The per-iteration mode is on and a dynamic rigid body has gravity enabled or a nonzero acceleration | Update remapped velocity slots and the accumulated-body slot. Angular acceleration is converted to the scaled solver representation. |
| Gravity is disabled and both acceleration vectors are zero | The rigid substep kernel skips this body. For the mixed case with nonzero user acceleration, the helper adds the supplied gravity term without rechecking `disableGravity`. |

**What to check**  
Read the actual scene flag to distinguish these branches. The original 500-step logs and the separate live banner did not print this particular setting. Do not apply both force schedules when reproducing one trajectory.

- [`ovphysx/ovruntime/include/omni/physics/parse/Descriptors.h` L409–419](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/include/omni/physics/parse/Descriptors.h#L409-L419) · Scene descriptor default
- [`ovphysx/ovruntime/source/omni.physics.parse/ParseScene.cpp` L187–194](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physics.parse/ParseScene.cpp#L187-L194) · ParseScene · authored force schedule
- [`ovphysx/ovruntime/source/omni.physics.parse/ParseScene.cpp` L245–251](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physics.parse/ParseScene.cpp#L245-L251) · PGS compatibility
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1563–1568](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1563-L1568) · Scene flag assignment
- [`physx/source/gpusolver/src/PxgTGSDynamicsContext.cpp` L82–89](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSDynamicsContext.cpp#L82-L89) · TGS context configuration
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1298–1335](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1298-L1335) · Position iteration · rigid and articulated loads
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1590–1634](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1590-L1634) · applyTGSSubstepGravity
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1528–1559](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1528-L1559) · applyAcceleration
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L805–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L805-L829) · PxgArticulationCore::applyTgsSubstepForces

<a id="motion-poses"></a>

### 50 · Accumulate the motion that advances each pose

The position passes build a displacement and rotation history before the velocity passes finish the solver state.

**Reads**  
Solved substep velocities · Position-pass duration h · Current world pose and joint frame transforms

**Writes or changes**  
Rigid delta transform · Motion-velocity snapshot · Integrated slider coordinates and link poses

After a TGS position pass, an ordinary dynamic body accumulates translation `Δp ← Δp + h v`. For nonzero world angular velocity the rigid kernel forms a quaternion increment using `sin(|ω|h/2)` and `cos(|ω|h/2)`, multiplies it onto the running rotation and normalizes the result. An axis lock can suppress part of the motion. The solver also retains motion components accumulated over time. `writeBackBodiesTGS` scales those sums by the inverse frame duration before the velocity loop.

On each prismatic jaw, `propagateLink<true>` integrates `q ← q + h q̇` and converts that coordinate into a local translation. The child’s world pose follows from its parent pose, anchor frames and this translation. The link also accumulates spatial velocity times h in `mPosMotionVelocity`. That field already contains increments of motion in the TGS path.

| Condition | Effect or alternative |
|---|---|
| This is a velocity iteration | Skip the position-update block. The final velocity may change without another equal advance of the pose. |
| The rotation rate is zero | Skip the trigonometric update and still accumulate translation. |
| The articulation root is fixed | Skip its integration. The loop over child links still calls `propagateLink` and stores their accumulated poses. |

**What to check**  
Compare the measured displacement with the sum of position-pass velocities times h. Multiplying just the final velocity by the full duration can be misleading after a mid-step impact.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L397–406](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L397-L406) · propagateAverageSolverBodyVelocityTGS · time gate
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L489–534](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L489-L534) · Convert velocities and enforce locks
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L535–561](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L535-L561) · Accumulate rigid delta pose
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1468–1471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1468-L1471) · Position iteration · stepArticulation
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2553–2564](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2553-L2564) · propagateLink · prismatic motion
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2648–2659](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2648-L2659) · Parent and child transforms
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3940–3979](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3940-L3979) · stepArticulation1TTGS · root and links
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3995–4004](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3995-L4004) · Link displacement sums
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L258–271](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L258-L271) · writeBackBodiesTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1498–1521](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1498-L1521) · Motion snapshot launch

<a id="motion-com"></a>

### 51 · Test the guard on predictedCOM

The variable named predictedCOM belongs to a floating-base momentum correction after link integration.

**Reads**  
Fixed-base flag · Previous and reconstructed articulation centres · Mass-weighted positional motion and inverse total mass

**Writes or changes**  
Floating-base centre correction · Common translation applied to link poses · Momentum-related velocity adjustment

`updateBodiesInternal` calls `conserveMomentum`, but the calculation is enclosed in `if (!fixBase)`. The fixed-base gripper bypasses it. The free plate is an ordinary dynamic actor, outside the articulation loop. This calculation cannot explain the initial finger–plate contact in the measured fixed-base setup.

For a floating root, the kernel forms `Ppos = Σ mᵢ uᵢ` from each link’s positional motion field. In the branch that integrates positions here, the target is `Cbefore + H Ppos / M`. On the GPU TGS route the field already accumulates displacements, so the target is `Cbefore + Ppos / M`. The common correction is the target minus the centre reconstructed from the link poses. It shifts all the link positions together. This operation preserves their relative placement.

| Condition | Effect or alternative |
|---|---|
| `eFIX_BASE` is true | Skip the whole momentum-correction body even though its caller is present in the trace. |
| The root is free and `doIntegrate` is true | Use the velocity-based form with an explicit multiplication by H. |
| The root is free and the GPU has already integrated its TGS position passes | Use the displacement-based form. The host Featherstone implementation has its own positional-velocity convention and explicitly multiplies by dt. |

**What to check**  
First capture the articulation flags. A source search for “predicted” can land here even though the fixed-base guard excludes the entire calculation. In a floating-base experiment check the units of the accumulated motion before applying dt.

- [`physx/source/gpusolver/src/PxgContext.cpp` L578–582](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L578-L582) · doConstraintSolveGPU · pass !mIsTGS
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3101–3109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3101-L3109) · updateBodiesLaunch1T · template choice
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2986–3019](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2986-L3019) · updateBodiesInternal · call site
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2774–2795](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2774-L2795) · conserveMomentum · fixed-base guard and sum
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2915–2936](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2915-L2936) · predictedCOM · both formulas and common shift
- [`physx/source/lowleveldynamics/src/DyFeatherstoneForwardDynamic.cpp` L2018–2035](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/src/DyFeatherstoneForwardDynamic.cpp#L2018-L2035) · CPU FeatherstoneArticulation::updateBodies · momentum
- [`physx/source/lowleveldynamics/src/DyFeatherstoneForwardDynamic.cpp` L2074–2081](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/src/DyFeatherstoneForwardDynamic.cpp#L2074-L2081) · CPU floating-base guard
- [`physx/source/lowleveldynamics/src/DyFeatherstoneForwardDynamic.cpp` L2193–2210](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/src/DyFeatherstoneForwardDynamic.cpp#L2193-L2210) · CPU predictedCOM and posCorrection

<a id="motion-publish"></a>

### 52 · Commit corrected state for the next simulation call

The next call starts from the stored mass-frame poses, final velocities and joint state unless the host changes them first.

**Reads**  
Rigid delta pose and final solver velocity · Motion-velocity snapshot and sleep data · Accumulated link motion and corrected joint rates

**Writes or changes**  
Body and link transforms · Final velocities and joint coordinates · Public actor-frame pose for the next observation

`integrateCoreTGS` converts the final angular state back to physical units. The motion snapshot supplies the sleep check. When the body is not frozen, the code adds the accumulated translation and applies the normalized product of delta rotation and previous orientation. It writes the final velocities and mass-frame pose to the GPU body representation. The host readback worker transfers the corresponding values to the body core.

The actor getter computes `actorToWorld = bodyToWorld × inverse(bodyToActor)`. Thus `pCOM = pActor + RActor cLocal` for the local mass-centre offset `cLocal`. For a rotating offset plate, the actor origin follows a different path from its centre of mass. The linear velocity is measured at the centre of mass. For a slider, read the joint coordinate separately from the finger’s world pose.

| Condition | Effect or alternative |
|---|---|
| `sleepCheck` returns a freeze decision | Skip the ordinary rigid delta-pose commit for that body. The velocity and sleep data remain separate outputs. |
| The GPU TGS solver already integrated the links | Finalize their joint state without advancing prismatic positions a second time. The joint acceleration output includes the difference between corrected and unconstrained rates divided by H. |
| The application changes a pose, velocity or target between calls | Use the new input and its dirty flags. A fresh restart does not necessarily retain a prior manifold or solver history. |

**What to check**  
In the extended gripper capture, BITS −1 is the initial sample. Within the recorded window, BITS k follows step k. Use k − 1 for the incoming pose when it exists. Do not infer a pre-step pose from the new end velocity.

- [`physx/source/gpusolver/src/CUDA/integration.cuh` L364–385](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L364-L385) · integrateCoreTGS · final and motion velocities
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L397–408](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L397-L408) · Freeze test and transform commit
- [`physx/source/gpusolver/src/CUDA/integrationTGS.cu` L92–114](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integrationTGS.cu#L92-L114) · integrateCoreParallelLaunchTGS · body state
- [`physx/source/gpusolver/src/PxgContext.cpp` L620–646](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L620-L646) · PxgPostSolveWorkerTask::runInternal
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2990–3002](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2990-L3002) · updateBodiesInternal · integration choice
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3020–3034](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3020-L3034) · Joint state and acceleration outputs
- [`physx/source/physx/src/NpRigidDynamic.h` L39–51](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.h#L39-L51) · NpRigidDynamic::getGlobalPoseFast

## TGS

<a id="pred-clocks"></a>

### 53 · Identify the interval each prediction uses

The GPU prepares two different horizons, the entire physics step and one position substep.

**Reads**  
dt from the simulation call · mCachedPositionIterations · mCachedVelocityIterations

**Writes or changes**  
sharedDesc.dt and invDtF32 · sharedDesc.stepDt and stepInvDtF32 · biasCoefficients.rigidContact

Call the outer step H, the number of position passes P and the substep h. The GPU host sets `mDt = H` and `mInvDt = 1/H`. It passes `h = H/P` and `invh = P × invH` to contact preparation. In the extended helper, the arguments named `dt` and `invDt` therefore mean h and 1/h. The outer values arrive separately as `totalDt` and `invTotalDt`.

The rigid contact gain is `β = min(0.8, 2/√P)`. With 64 passes, H = 4 ms gives h = 62.5 µs. At H = 5 µs the same 64 passes give h = 78.125 ns. In both cases β = 0.25. Additional velocity passes contribute no time to H.

| Condition | Effect or alternative |
|---|---|
| `isTGS` in `BiasCoefficientCollection::set` | Compute the contact and articulation gains from P. They have distinct maxima of 0.8 and 0.9. |
| `artiTGSContactConstraintBlockPrepareLaunch` | Pass `stepInvDtF32, stepDt, invDtF32, dt` into the template. The neighbouring non-TGS launch passes the outer pair twice. |

**What to check**  
Verify `H × invH ≈ 1` and `h × invh ≈ 1` in P577 P. The comment near the compliant branch mentions an inverse-time adjustment. This GPU assignment chain contains no velocity-iteration adjustment to `invTotalDt`.

- [`physx/source/gpusolver/src/PxgContext.cpp` L2165–2173](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2165-L2173) · PxgGpuContext::update
- [`physx/source/gpusolver/src/PxgContext.cpp` L1573–1580](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1573-L1580) · PxgGpuContext::doConstraintPrePrepGPUCommon
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L163–170](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L163-L170) · PxgTGSCudaSolverCore::constructSolverSharedDesc
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L1321–1335](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L1321-L1335) · artiTGSContactConstraintBlockPrepareLaunch
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L1120–1128](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L1120-L1128) · artiCreateFinalizeSolverContactsBlockGPU
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu` L368–377](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu#L368-L377) · contactConstraintBlockPrepareParallelLaunchTGS
- [`physx/source/lowleveldynamics/shared/DyCpuGpuBiasCoefficient.h` L25–35](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuBiasCoefficient.h#L25-L35) · BiasCoefficientCollection::set

<a id="pred-routing"></a>

### 54 · Follow a finger contact to the extended solver

A jaw attached to an articulation changes which velocity data and response equations the contact uses.

**Reads**  
batch.constraintType · bodyANodeIndex and bodyBNodeIndex · isVelocityIteration · mArticulationCount

**Writes or changes**  
rigid or extended contact rows · per-link response index · solver branch

The plate and free tip in the corner probe are ordinary rigid dynamics. The plate against a moving gripper finger is a mixed rigid and articulation contact. Both enter the GPU TGS pipeline, but the latter needs the mechanism’s response. The GPU dispatches separate preparation counts and different CUDA entry points.

Small islands without articulations can use the whole-island kernel during position passes. The partition path uses grid row zero for rigid work and an additional row for articulated batches. Both rigid routes call `solveContactBlockTGS`. Link contacts call `solveExtContactBlockTGS`. Neither contact routine searches the hull for new witnesses during its row loop.

| Condition | Effect or alternative |
|---|---|
| `!isVelocityIteration && context.mArticulationCount == 0 && bodyCount <= 944` | Allow the whole-island shortcut. The size test includes the starting body offset and the number of slabs. |
| `batch.constraintType == eARTICULATION_CONTACT` | Use the extended normal and friction path. An articulated 1D constraint takes the adjacent `solveExt1DBlockTGS` route. |
| `contactCount == 0` during row preparation | Clear both counts and invalidate the force writeback offset. There is no speculative row to advance for this descriptor. |

**What to check**  
TRACE577 N and F instrument the ordinary rigid routine. P577 P, N and F are the separate extended-path diagnostics. Use the hook’s source location to identify the path.

- [`physx/source/gpusolver/src/PxgContext.cpp` L1950–1968](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1950-L1968) · PxgGpuContext::doConstraintPrepGPU
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1101–1138](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1101-L1138) · PxgTGSCudaSolverCore::solvePartitions
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1373–1388](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1373-L1388) · solveBlockUnified
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L891–903](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L891-L903) · artiSolveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1071–1077](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1071-L1077) · solveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L663–671](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L663-L671) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L831–837](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L831-L837) · setupFinalizeSolverConstraintsBlockTGS

<a id="pred-state"></a>

### 55 · Separate the preparation state from the evolving state

The solver freezes the initial geometry but revises projected motion and velocity as impulses arrive.

**Reads**  
bodyFrames · motionVelocities · initialAngVelXYZ_penBiasClamp · linkBody2Worlds

**Writes or changes**  
PxgSolverExtBody2 · initial relative point velocity · mutable solverBodyVelPool

At preparation a link contributes its mass-frame pose, spatial response matrix, motion velocity and clamp from the articulation. A dynamic rigid endpoint contributes the initial physical velocities already prepared for the step. Static endpoints start with zero velocity. A kinematic endpoint can have a prescribed velocity despite its zero impulse response.

At solve time, the batch instead unpacks the latest linear and angular velocity plus accumulated linear and angular motion. For a dynamic rigid body the angular component is inertia-scaled. A link carries a physical spatial motion. Prepared rows store compatible angular projections for each endpoint. `P.vrel` is the preparation sample. `N.vn` is the speed immediately before a particular normal update.

| Condition | Effect or alternative |
|---|---|
| `nodeIndex.isArticulation()` | Get the articulation array index and link ID. Use the link’s response and constraint force mixing value. |
| `isStatic \|\| isKinematic` on the rigid branch | Clear the spatial response matrix. Kinematic point velocity is accounted for in the prepared target. |
| `threadIndexInWarp >= batch.mDescStride` | Return before the partition reads padded endpoint slots. |

**What to check**  
The initial physical velocity in a host log can precede force, damping and joint updates. Even within one pass, `N.vn` for a later row includes changes made by preceding rows.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L37–52](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L37-L52) · createPxgSolverExtBody
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L62–110](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L62-L110) · createPxgSolverExtBody
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L1243–1252](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L1243-L1252) · artiContactConstraintBlockPrepare
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L1289–1307](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L1289-L1307) · artiContactConstraintBlockPrepare
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L771–820](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L771-L820) · artiSolveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L685–725](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L685-L725) · initializeSolverVelocitiesTGS

<a id="pred-arms"></a>

### 56 · Project motion at the actual contact point

The closing speed includes rotation about each centre of mass and depends on which contact point reached the solver.

**Reads**  
point_separationW · world normal n · body-frame origins · angular velocities · offsetSlop

**Writes or changes**  
filtered angular levers · vrel · point-specific response

For side i set `ri = point − xi` where xi is the mass-frame origin. Before filtering, `L = n·(v0 − v1)` and `W = (r0 × n)·ω0 − (r1 × n)·ω1`. The component threshold is `max(slop0, slop1) × max(1, L == 0 ? 1 : W/L)`. The ratio is signed. Each cross-product component below this absolute threshold becomes zero.

Using the filtered cross products ci, the prepared speed is `vrel = L + c0·ω0 − c1·ω1`. Negative means closing in this row convention. The solver uses the supplied normal and point even when another hull feature is geometrically nearer. The same plate can be separating at one contact and approaching another.

| Condition | Effect or alternative |
|---|---|
| `linNorVel == 0` | Use a scale of one, avoiding division by zero. |
| `abs(component) < slop` | Zero that component before projecting angular speed and forming the unit response. Components equal to the threshold survive. |

**What to check**  
Reconstruct `v + ω × (p − xCOM)` on both sides using the same world point. A plate actor origin, a post-step local contact coordinate and a joint-centre velocity are insufficient on their own.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L717–748](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L717-L748) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L765–776](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L765-L776) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L874–913](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L874-L913) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu` L366–375](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu#L366-L375) · contactConstraintBlockPrepareParallelLaunchTGS

<a id="pred-response"></a>

### 57 · Measure how a unit impulse changes closing speed

The projected inverse mass depends on the contact arm and on the mechanism constraining the finger.

**Reads**  
scaled linear and angular impulse · spatialResponseMatrixW · sqrtInvInertia · cfmScale

**Writes or changes**  
resp0 and resp1 · deltaRALin and deltaRAAng · deltaRBLin and deltaRBAng · cfm

For a free rigid body, let `S = R diag(√invI) Rᵀ` and `a = S c`. Its response is `scaledInvMass × |n|² + angularScale × |a|²`. This expression includes rotation and mass dominance. Adding two inverse body masses alone misses the rotational term.

The extended preparation sends a signed, scaled spatial unit impulse through each side’s response matrix. Input is ordered linear impulse then angular impulse. Output is angular then linear velocity change. Dotting with the matching motion projection gives one side’s response. A free rigid endpoint uses S in both the matrix and projection. A link uses the full articulated matrix. Store the endpoint vectors for subsequent passes.

| Condition | Effect or alternative |
|---|---|
| `b.islandNodeIndex.isArticulation()` | Keep the physical angular projection. The link matrix can couple angular and linear response. |
| `unitResponse > 0` | The extended reciprocal is `1/(unitResponse + max(cfm0, cfm1))`. The ordinary rigid routine uses `1/unitResponse`. Both return zero reciprocal for a nonpositive response. |
| `computeMassMatrix1T` builds a child link response | Scale the largest of the three linear response diagonal entries to form the link’s constraint force mixing term, CFM. |

**What to check**  
`P.unit` and `P.recip` are preparation values. `N.recip` can differ after slab factors are applied. A link’s mass in kilograms cannot substitute for its spatial response.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L113–141](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L113-L141) · createImpulseResponseVector and getImpulseResponse
- [`physx/source/gpucommon/include/PxSpatialMatrix.h` L34–56](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/include/PxSpatialMatrix.h#L34-L56) · PxSpatialMatrix::operator *
- [`physx/source/gpucommon/include/PxSpatialMatrix.h` L81–103](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpucommon/include/PxSpatialMatrix.h#L81-L103) · PxSpatialMatrix::initialize
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L748–779](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L748-L779) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L831–843](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L831-L843) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L902–922](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L902-L922) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1915–1931](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1915-L1931) · computeMassMatrix1T

<a id="pred-activation"></a>

### 58 · Predict closure for a positive gap

A separated contact can acquire impulse when its current closing speed would consume the remaining gap within a substep.

**Reads**  
raw separation · restDistance · β · invh · prepared target speed

**Writes or changes**  
prepared gap g · signed row coefficient k · zero initial appliedForce

Set `g = raw − restDistance`. The contact offset already helped determine whether the narrowphase supplied a row. The solver subtracts the rest distance here. For a hard contact prepare `k = −1/h` when g is positive and `k = −β/h` otherwise. The coefficient is selected once for the prepared row. Subsequent iterations can change the sign of its projected gap without recomputing this branch.

For zero target, positive residual s, positive response and no old impulse, a positive trial requires `vn < −s/h`, equivalent to `s + h vn < 0` for the separated branch. A row prepared at +5.23 µm with H = 5 µs and P = 64 has an initial closing threshold of about 66.94 m/s. Its outer-step closing threshold is just 1.046 m/s. At 4 m/s, motion carried through later passes can make the row active even though the first pass stays at zero.

| Condition | Effect or alternative |
|---|---|
| `g > 0` with nonnegative restitution | Choose the full inverse substep slope. A positive contact report does not establish a positive impulse. |
| `g <= 0` with nonnegative restitution | Use the softened overlap slope. A negative residual can request positive separation speed, subject to the signed bias cap. |
| `restitution < 0` | Use spring coefficients in place of this hard-row test. |

**What to check**  
The example uses a rounded gap and constant illustrative speed. Contact impulses elsewhere can change vn in the same pass. This inequality does not establish a continuous time of impact.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L773–799](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L773-L799) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L824–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L824-L829) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L917–937](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L917-L937) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L482–498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L482-L498) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L267–285](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L267-L285) · solveContactBlockTGS

<a id="pred-bounce"></a>

### 59 · Gate restitution over the whole step

The bounce test asks whether incoming motion traverses the prepared gap over H, independently of the substep slope.

**Reads**  
restitution e · bounceThreshold · vrel · g/H · projected target velocity

**Writes or changes**  
isGreater2 · targetVelocity · totalError

PhysX stores a negative bounce threshold in the dynamics context. When the restitution gate passes, add `−vrel × e` to the projected target speed. With pre-kinematic target t, the stored error becomes `g + t × (H + g/vrel)`. For a closing separated point, `−g/vrel` estimates the time to traverse g and the parenthesized term is the remaining outer-step time. For an existing overlap it is an algebraic bias adjustment.

Only after this change does preparation subtract endpoint 0’s kinematic point speed or add endpoint 1’s. The prepared target, initial speed and stored separation can thus differ from the original report even before solving.

| Condition | Effect or alternative |
|---|---|
| Extended `e > 1e−5 && bounceThreshold > vrel && −vrel > g/H` | Add restitution and shift the stored gap. The freely moving rigid version tests `e > 0` instead. |
| `0 < e <= 1e−5` | The two implementations can choose different bounce branches. Exactly zero disables bounce on both. |
| `e == 0` and a contact generates a kick | Inspect overlap correction, the current residual, drive work and coupled impulses. A restitution term is unnecessary for these effects. |

**What to check**  
Check `P.bounce`, `P.target` and `P.storedK`. Despite its diagnostic name, `storedK` is the stored separation error in metres. The signed slope is `scaledBias`.

- [`physx/source/simulationcontroller/src/ScScene.cpp` L974–974](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L974-L974) · Scene bounce threshold assignment
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L802–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L802-L829) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L942–962](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L942-L962) · setupFinalizeSolverConstraintsBlockTGS

<a id="pred-compliant"></a>

### 60 · Separate a spring forecast from rigid gap correction

A negative restitution selects an implicit spring and may suppress damping while the bodies remain apart.

**Reads**  
negative restitution e · contact damping · H and h · unitResponse · eCOMPLIANT_ACCELERATION_SPRING

**Writes or changes**  
effective damping · raXn_extraCoeff.w · velMultiplier · scaledBias

The spring path tests closure over H. Denote effective damping by D and compute `a = h(D − h e)`. For a force spring let `R = unitResponse` and `m = 1`. For an acceleration spring let `R = 1` and `m = recipResponse`. With `x = 1/(1 + aR)`, the velocity multiplier is `x a m` and the signed bias coefficient is `h e x R`.

Store a in the contact row and `h e` in its header. During each pass the solver can recompute the two coefficients using the current mass-split response. It reuses the damping decision from preparation. The spring path is shared by rigid and extended GPU TGS contacts.

| Condition | Effect or alternative |
|---|---|
| `isSeparated && !collidingWithVrel` | Set D to zero. The collision test is the strict comparison `−vrel × H > g`. |
| `restitutionXdt < 0` at solve time | Recompute coefficients with the saved a. Otherwise retain the ordinary row slope and reciprocal response. |

**What to check**  
An ordinary material with restitution zero takes neither the bounce nor the contact-spring branch. Joint-drive stiffness is an independent input.

- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L154–161](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L154-L161) · computeCompliantDamping
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L328–358](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L328-L358) · computeCompliantContactCoefficientsTGS
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L787–797](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L787-L797) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L467–479](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L467-L479) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L923–935](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L923-L935) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L199–207](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L199-L207) · solveContactBlockTGS

<a id="pred-references"></a>

### 65 · Estimate which parallel copies need impulse response

The GPU makes a read-only trial of normal rows to choose the reference factors used in the real solve.

**Reads**  
batch.slabId · current body velocities and deltas · unscaled prepared responses · old row impulse

**Writes or changes**  
solverEncodedReferenceCount · ref0 and ref1 · effective response

Before the partition solve, the active-slab kernel scans to the cumulative end of the last partition. For a contact it projects the existing state and tests the clamped change without writing the impulse or stepping the pose. A linked endpoint reads the appropriate batch slot. A rigid endpoint can read the common accumulated state. Active slabs set one bit each per dynamic body or articulation.

`countActiveSlabs` counts set bits with a minimum of one. The subsequent solve uses `K = ref0 × resp0 + ref1 × resp1`. This can change both the effective inverse mass and the velocity change applied to each copy. Averaging later reconciles them. The preliminary activity threshold is separate from the actual row clamp.

| Condition | Effect or alternative |
|---|---|
| `context.mNumPartitions == 0` | No dynamic partition activity scan is needed. |
| `eARTICULATION_CONSTRAINT_1D` | Mark the slab active without testing contact closure. |
| `abs(deltaF) > 1e−8` in the activity helper | Mark the slab on the first qualifying contact. A failed activity test does not itself delete the contact row. |

**What to check**  
Match `N.ref0` and `N.ref1` to the row before reusing a preparation reciprocal. Summing unweighted endpoint responses is valid only when the effective factors allow it.

- [`physx/source/gpusolver/src/PxgSolverCore.cpp` L620–667](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgSolverCore.cpp#L620-L667) · PxgSolverCore::precomputeReferenceCount
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1242–1317](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1242-L1317) · markActiveSlab_articulationTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L748–790](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L748-L790) · checkExtActiveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L563–592](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L563-L592) · checkActiveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlock.cuh` L60–73](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlock.cuh#L60-L73) · countActiveSlabs
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L823–862](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L823-L862) · artiSolveBlockPartitionTGSInternal

<a id="pred-cap-upload"></a>

### 66 · Check whether a changed speed cap reached the GPU

A successful public setter and getter establish the host value, while row preparation uses the value actually transferred to the device.

**Reads**  
maxDepenVel · mCore.maxPenBias · mNewOrUpdatedBodySims · mNewUpdatedBodies

**Writes or changes**  
angularVelocityXYZ_maxPenBiasW.w · initialAngVelXYZ_penBiasClamp.w · clampA and clampB · maxPenBias

The public setter negates a positive speed. `Sc::BodyCore::setMaxPenetrationBias` is an inline assignment. This setter contains no direct call to `gpu_updateBodySim`. The linear and angular velocity setters normally issue that notification. A queued body can carry the new cap in the W component of the angular velocity record. The separate velocity-update buffer also packs W when its body is included.

During preparation the signed pair value is `max(−capA, −capB)`. The solver takes its negative as the ceiling on positive correction speed. A 0.1 m/s plate and a 3 m/s jaw imply a 0.1 m/s ceiling only when those values reached this step’s row. RATE also sets pose and velocities in its startup sequence. A cap-only change on a later step needs its own transfer evidence.

For the two STICK mode 3 events, host readback reported 0.100000001 m/s on the plate. The instrumented P records with right gaps of 5.22565 and 0.24284 µm both report `clampA = clampB = −3`. Their N records also show `maxBias = −3`. The earlier cap change was not reflected in those observed rows. This is evidence about those captures, not a general conclusion about every update path.

| Condition | Effect or alternative |
|---|---|
| `maxDepenVel <= 0` or the scene write is forbidden | The public setter contains rejection checks. A test that leaves the variable unset does not request a zero ceiling. |
| Body included in `mNewOrUpdatedBodySims` | `copyToGpuBodySim` packs the current signed bias. Even the direct-API branch preserving xyz can copy W. |
| `(accDirty \|\| velDirty)` with valid simulation state and an update list | `BodySim::updateForces` can include the body in the velocity-update stream. The CUDA update replaces the packed angular vector including W. |

**What to check**  
Compare the host readback, body update-list membership, uploaded W and live row header on the same step. A missing notification at the setter is a plausible link in this chain. Another pending update can still transfer the value.

- [`physx/source/physx/src/NpRigidBodyTemplate.h` L830–847](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L830-L847) · NpRigidBodyTemplate::setMaxDepenetrationVelocity
- [`physx/source/simulationcontroller/include/ScBodyCore.h` L64–65](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/include/ScBodyCore.h#L64-L65) · Sc::BodyCore::setMaxPenetrationBias
- [`physx/source/simulationcontroller/src/ScBodyCore.cpp` L91–108](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodyCore.cpp#L91-L108) · Sc::BodyCore velocity setters
- [`physx/source/simulationcontroller/src/ScScene.cpp` L3018–3023](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L3018-L3023) · Sc::Scene::gpu_updateBodySim
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L472–480](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L472-L480) · PxgSimulationController::updateDynamic
- [`physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp` L749–775](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp#L749-L775) · PxgBodySimManager body lists
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L2341–2359](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L2341-L2359) · PxgSimulationController::copyToGpuBodySim
- [`physx/source/gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu` L171–183](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu#L171-L183) · updateBodiesLaunchDirectAPI
- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L646–670](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L646-L670) · BodySim::updateForces
- [`physx/source/gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu` L915–933](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu#L915-L933) · updateBodyExternalVelocitiesLaunch
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L635–644](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L635-L644) · setupFinalizeExtSolverConstraintsBlock

- [`physx/source/gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu` L55–81](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu#L55-L81) · updateBodiesLaunch

<a id="pred-advance"></a>

### 67 · Advance the signed gap inside a solver pass

The two contact solvers project the same kind of accumulated motion, but place target travel on opposite sides of the penetration clamp.

**Reads**  
stored contact error g₀ · linear displacement D · angular displacements U0 and U1 · elapsedTime τ · minPen m

**Writes or changes**  
deltaBias · sep · biased correction speed

Use `D = Δx0 − Δx1` and the angular projections a and b prepared for the two sides. Define `y = g₀ + n·D + a·U0 − b·U1` and target speed t. The extended solver computes `s = max(m, y − tτ)`. The rigid contact solver computes `s = max(m, y) − tτ`. Each evaluates the bias speed as `min(−maxPenBias, k s)` using the row’s prepared slope k.

With m near negative infinity on a position pass, or t = 0, the two formulas are algebraically equivalent apart from floating-point ordering. On a velocity pass m is zero. For example, with y = 0.1 mm and tτ = 0.2 mm, the extended residual is zero while the rigid residual entering bias is −0.1 mm. This example illustrates a branch difference, not a measured target in the gripper.

| Condition | Effect or alternative |
|---|---|
| `minPen = −PX_MAX_F32` | Preserve the projected sign on position passes. A row prepared with the separated slope can now request positive correction if s turns negative. |
| `minPen = 0` | The extended path clamps after target travel. A rigid `TRACE577 N` record prints sep before target travel. |
| `k s > −maxPenBias` | Clip the positive bias speed. The solver does not symmetrically limit the negative branch. |

**What to check**  
`N.dv` is the normal projection of relative linear displacement in metres. `N.projected` adds angular displacement and subtracts target travel. Reconstruct `N.sep = max(minPen, stored + projected)` before evaluating the impulse.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L440–461](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L440-L461) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L482–498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L482-L498) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L269–285](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L269-L285) · solveContactBlockTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1284–1290](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1284-L1290) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1524–1536](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1524-L1536) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel

<a id="pred-project"></a>

### 68 · Determine when a prediction first produces a push

A row becomes load-bearing when its projected velocity error survives both the unilateral bound and the impulse limit.

**Reads**  
P.storedK · N.vn, N.target and N.bias · N.recip and N.multiplier · N.old and N.maxImpulse

**Writes or changes**  
N.trial · N.total · N.delta · endpoint velocity changes

Let B be the bounded bias speed, M the velocity multiplier and W the reciprocal response. Compute `trial = W B − (vn − target)M`. Then `total = min(maxImpulse, old + max(trial, −old))` and `delta = total − old`. Only delta acts on the current velocities. A negative increment can unwind an earlier estimate while total remains compressive. A separating point can still receive a positive increment when the bias term is large enough.

In the STICK mode 3 extended trace, the +5.225651 µm right row starts with `vn ≈ −4.01252 m/s`, bias −66.88834 m/s and zero total. At elapsed 1.328125 µs inside the step the projected residual is about +0.09512 µm. Bias is now −1.21752 m/s while vn is −3.90605 m/s. The new impulse is +0.06403 N·s. Contact force can begin with a positive residual.

| Condition | Effect or alternative |
|---|---|
| `old == 0 && trial <= 0` | Keep zero impulse. A contact can exist and participate in the calculation without pushing. |
| `trial < −old` | Return the stored impulse to zero. There is no net tensile normal impulse. |
| `old + max(trial,−old) > maxImpulse` | Apply the point or body impulse ceiling. In the extended preparation a link endpoint supplies `PX_MAX_F32`, while a rigid endpoint uses its body setting. |

**What to check**  
Use the change in the accumulated row value. `N.bias` has units of m/s. The older rigid diagnostic’s `biasedErr` already includes the reciprocal response and has units of N·s.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L44–52](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L44-L52) · createPxgSolverExtBody
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L100–109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L100-L109) · createPxgSolverExtBody
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L674–685](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L674-L685) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L824–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L824-L829) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L482–517](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L482-L517) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L278–301](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L278-L301) · solveContactBlockTGS

<a id="pred-friction"></a>

### 69 · Track an outer-step forecast into friction support

A link contact can obtain a friction budget from an anticipated normal load before its normal rows accumulate impulse.

**Reads**  
initial gap g · target before kinematic adjustment · vrel · prepared velMultiplier · normal row count

**Writes or changes**  
approachEstimate · minNormalForce · F.support · clamped tangent pair

For each extended row, preparation estimates `E = max((target − g/H − vrel) × velMultiplier, 0)`. It computes this before the kinematic target correction and outside the normal bias and impulse clamps. With N points the stored floor is `ΣE/(4N)`. The normal impulses themselves start at zero. During the solve, support is `max(Σ normal totals, floor)`. The ordinary rigid routine uses the normal sum directly.

The two STICK mode 3 right rows in the first push have estimates 0 and 0.07000668 N·s. Their floor is 0.008750835 N·s. At time zero both normal totals are zero. With two anchors and coefficient 0.5, each tangent pair’s static limit is `0.5 × 0.5 × floor ≈ 0.00218771 N·s`. The extended F trace records this limit and a clamp. The floor can produce tangential response while the reported normal sum remains zero.

| Condition | Effect or alternative |
|---|---|
| `numFrictionConstr != 0` | For each pair form tangent errors from the initial anchor offset, motion projection and target travel. Add bias and speed changes to the old tangent estimates. |
| `trialMag > staticLimit` | Scale the trial vector to the smaller of its magnitude and the dynamic limit. Mark the anchor patch broken. |
| `eDISABLE_STRONG_FRICTION` | Use zero tangential positional bias. The velocity term can still operate if friction rows and nonzero limits exist. |

**What to check**  
Compare `P.approachEstimate`, `N.floor` and `F.support`. The floor supplies a limit, not an extra normal impulse. Zero friction removes this tangent mechanism without disabling coupled normal rows.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L694–700](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L694-L700) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L804–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L804-L829) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L843–864](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L843-L864) · setupFinalizeExtSolverConstraintsBlock
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L515–531](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L515-L531) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L569–606](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L569-L606) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L619–632](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L619-L632) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L296–311](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L296-L311) · solveContactBlockTGS

<a id="pred-rigid-motion"></a>

### 71 · Update the plate pose and the next projected displacement

The plate retains a normalized rotation for its final pose and a separate scaled angular displacement for the next contact pass.

**Reads**  
linear velocity v · scaled angular velocity u · sqrtInvInertia S · stepDt h · axis locks

**Writes or changes**  
Δx · scaled angular displacement U · deltaBody2World · next slab inputs

After solving the partitions, the GPU reduces each body copy’s change from the common incoming velocity. It divides by the active reference count, recombines with the input and clears the count bits. Static work, when present, has its own output averaging. Propagation then uses the resulting state.

For a dynamic body, map `ω = Su` into physical angular speed for the pose update and apply axis locks. Accumulate `Δx += vh` and `U += uh`. The rotation update uses half-angle `|ω|h/2`, multiplies the incremental quaternion on the left and normalizes. The contact projection `a·U` is a linearized angular travel about a prepared lever. Transforming the original contact point by the new quaternion is a different calculation. The host advances elapsed time only after propagation.

| Condition | Effect or alternative |
|---|---|
| `!isVelocityIteration` | Update both motion accumulators and the delta transform once per position pass. |
| `w2 == 0` | Keep the current orientation while still accumulating translation. |
| A valid remapped slab index exists | Copy the updated velocity and displacement slots for the next visit. |

**What to check**  
Projected row separation, a hull distance evaluated from a sampled pose and the contact-report separation can differ. Compare quantities at the same step boundary and in the same frame before measuring a discrepancy.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L320–392](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L320-L392) · computeAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L489–560](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L489-L560) · propagateAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L592–643](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L592-L643) · propagateAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1444–1471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1444-L1471) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L269–278](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L269-L278) · solveContactBlockTGS

<a id="pred-velocity"></a>

### 72 · Remove overlap bias without rewinding the pose

The final velocity passes refine the impulse while retaining motion accumulated during the position passes.

**Reads**  
minPen · accumulatedDt · motionVelocityArray · current appliedForce · mNumVelocityIterations

**Writes or changes**  
final normal and friction totals · velocity-only changes · saved motion for integration

The contact conclusion helper contains apparent bias resets inside `#if 0`. They do not execute in this pinned GPU implementation. The host snapshots motion velocities, sets `minPen = 0`, and runs the requested velocity passes at the accumulated time. For an extended hard row with zero target this prevents a negative projected gap from creating more positive bias. It still permits a response to closing velocity.

In the STICK mode 3 +5.225651 µm right row, the final position pass ends at about 2.668971 N·s. The velocity pass adds about 0.007893 N·s. On the following +0.242842 µm row, the corresponding pass removes about 0.003548 N·s from 1.266700. In both velocity passes `sep` is clamped to zero. Neither pass reverses the motion already integrated.

| Condition | Effect or alternative |
|---|---|
| `mNumVelocityIterations == 0` | Write back the position-pass result directly. |
| `isVelocityIteration` | Set propagation time to zero, keep elapsed time fixed and use the partition solve path. |
| `normalVel > targetVel` with zero bias and positive old impulse | Reduce the accumulated impulse by at most its old value. A zero final total does not exclude a prior nonzero increment. |

**What to check**  
Locate the transition by `N.minPen` changing from the negative float sentinel to zero. A host contact value cannot distinguish a velocity-pass correction from a previously accumulated position-pass impulse.

- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L595–625](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L595-L625) · concludeContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L211–226](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L211-L226) · concludeBlocksTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L252–271](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L252-L271) · writeBackBodiesTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1524–1554](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1524-L1554) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L397–405](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L397-L405) · propagateAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L482–498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L482-L498) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1646–1672](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1646-L1672) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel

<a id="pred-report"></a>

### 73 · Connect the last row value to the next outer step

Final impulses, realized motion and the next narrowphase input are related but distinct outputs.

**Reads**  
contact appliedForce · friction patch index · deltaBody2World · link accumulated pose · sleep state

**Writes or changes**  
normal writeback slots · friction anchor impulses · rigid and link poses · final velocities

For a valid force buffer, write one final accumulated scalar per normal row. The friction helper separately reconstructs world tangent impulses for each anchor from the two stored scalars. Threshold reporting uses an additional stream. A printed normal impulse alone does not account for all the forces, torques, drives and contacts acting on a coupled body.

The rigid integration kernel converts the final scaled angular velocity and commits the stored delta pose unless the body freezes. The articulation update receives `integrate = !mIsTGS`, so TGS consumes already accumulated link poses without advancing the prismatic joints over H again. A subsequent simulation call starts a new preparation cycle. Friction anchors and the narrowphase manifold can survive, but new normal rows start at zero.

| Condition | Effect or alternative |
|---|---|
| `forceWritebackOffset == 0xFFFFFFFF` | Skip the per-point normal buffer store. A missing channel does not imply an inactive constraint. |
| `patchIndex != 0xFFFFFFFF` with tangent pairs | Write anchor impulses on the friction channel. A broken patch affects later anchor correlation. |
| `!freeze` on a rigid body | Apply the accumulated translation and rotation. The integrated pose generally cannot be reconstructed by multiplying the final velocity by H. |

**What to check**  
Use the live diagnostic stream for instruction-level decisions and the ordinary run for measured outcomes. Match rows by geometry, counts, elapsed times and order. CUDA print buffering can move records across host delimiters.

- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L648–697](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L648-L697) · writeBackContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh` L20–46](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh#L20-L46) · writeBackContactBlockFriction
- [`physx/source/gpusolver/src/PxgContext.cpp` L558–582](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L558-L582) · PxgGpuContext::doConstraintSolveGPU
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L362–408](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L362-L408) · integrateCoreTGS
- [`physx/source/gpusolver/src/CUDA/integrationTGS.cu` L78–114](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integrationTGS.cu#L78-L114) · integrateCoreParallelLaunchTGS
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2990–3019](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2990-L3019) · updateBodiesInternal
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3232–3257](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3232-L3257) · updateBodiesLaunch_Part2
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L824–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L824-L829) · setupFinalizeExtSolverConstraintsBlock

## Linked response

<a id="pred-joint"></a>

### 61 · Predict the next drive effort from relative travel

The gripper drive uses a substep spring response and the travel already produced during the current outer step.

**Reads**  
mDriveTargetPos and mDriveTargetVel · jointV · jointDeltaP · mDriveImpulse · elapsedTime

**Writes or changes**  
ArticulationImplicitDriveDesc · driveDeltaF · updated joint velocity

Joint 7 is a force-driven slider. The scene supplies stiffness 400 and damping 80. The host closes it by setting the position target to zero. Preparation computes a joint response R by applying opposite test impulses to the parent and child. It caches a drive descriptor. During the solve, project the current child and parent velocities and their accumulated motions on the two rows to obtain joint speed v and joint travel Δq.

For a TGS force drive, let `a = h(hk + d)`, `x = 1/(1 + aR)` for positive response, `B = kxh`, target speed u and initial position error E. The unclamped accumulated impulse is `λold − xa v + xhdu + B[E − (H − h)u − Δq + τu]`. For zero target speed the time-dependent target terms vanish. A zero target position still leaves the actual position error.

| Condition | Effect or alternative |
|---|---|
| `(maxForce > 0 \|\| maxEffort > 0) && (stiffness > 0 \|\| damping > 0)` | Prepare a drive. If the test fails, zero the descriptor and its maximum impulse. |
| `driveType == eACCELERATION` | Use `x = 1/(1+a)` and scale the velocity and bias terms with reciprocal response. |
| `isTGS && isVelIter` | Reuse the accumulated drive impulse for the trial instead of advancing the implicit spring again. |

**What to check**  
The position drive and contact row use different errors and impulse bounds. A large plate contact impulse cannot be compared directly with the drive’s force limit in newtons.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L252–288](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L252-L288) · setupInternalConstraints
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L300–324](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L300-L324) · setupInternalConstraints
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L77–110](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L77-L110) · computeImplicitDriveParamsForceDrive and acceleration variant
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L181–190](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L181-L190) · computeDriveImpulse
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1680–1744](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1680-L1744) · artiSolveInternalConstraints1T

<a id="pred-limits"></a>

### 62 · Test a joint limit one substep ahead

Joint travel explicitly predicts a next position and chooses a different correction for a future crossing than for an existing violation.

**Reads**  
mLimitError_LowX_highY · jointDeltaP · jointV · dt and invDt · lowImpulse and highImpulse

**Writes or changes**  
futureDeltaJointP · posLimitDeltaF · velLimitDeltaF

The helper receives the substep h. With Δq accumulated from the start of the solve, compute `futureDeltaJointP = Δq + vh`. The current signed clearances are `lo = errorLow + Δq` and `hi = errorHigh − Δq`. At the next substep they would be `lo + vh` and `hi − vh`. All tests use a strict zero tolerance.

The low-side impulse remains nonnegative and the high-side impulse nonpositive. A trial velocity correction is multiplied by the reciprocal response and projected onto that sign bound. When neither limit is actively correcting, the routine may remove an earlier impulse, bounded by what would cancel the old limit or stop the current speed. A separate speed limit acts at a configured point in the solve.

| Condition | Effect or alternative |
|---|---|
| `lo < 0 \|\| lo + vh < 0` | A future crossing requests `−lo/h`. An existing lower violation requests `−erp × lo/h` on position passes only. |
| Otherwise `hi < 0 \|\| hi − vh < 0` | A future crossing requests `hi/h`. An existing upper violation requests `erp × hi/h` on position passes only. |
| `abs(jointV) > maxJointVel` in the selected speed-limit phase | Convert the difference to the capped speed into an impulse. This does not clamp every later contact-point speed. |

**What to check**  
The joint limit forecasts `Δq + vh` explicitly. The positive-gap contact row expresses a related one-substep restriction as a speed bias. Inspect which one is active when the finger reverses.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L293–298](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L293-L298) · setupInternalConstraints
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1755–1786](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1755-L1786) · artiSolveInternalConstraints1T
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L352–411](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L352-L411) · computeLimitImpulse
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L414–471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L414-L471) · computeLimitImpulse
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1829–1856](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1829-L1856) · artiSolveInternalConstraints1T

<a id="pred-mimic"></a>

### 63 · Carry a correction across the two jaws

Mimic coupling projects a position and velocity residual onto both sliders, transferring a contact response through the articulation.

**Reads**  
qA and qB · joint speeds · gear ratio G · offset · reciprocal effective inertia r

**Writes or changes**  
jointImpDofA and jointImpDofB · deferred joint impulses · updated link motion

The mimic residual is `C = qA + G qB + offset`, and its rate is `Jv = q̇A + G q̇B`. The two joint speeds are read with pending changes included. Using the four direct and cross-responses, `r = rAA + G(rAB + rBA) + G² rBB`. The impulse is `λ = −(erp C/h + Jv)/(r + cfm)`. The joint actions are λ and Gλ. With gearing one and zero offset this drives the sum of the two signed coordinates toward zero.

These are internal joint impulses. The next contact can see a different finger velocity even if its own previous row carried no impulse. Depending on `eSOLVE_ARTICULATION_CONTACT_LAST`, the host can place mimic and drive work before the dynamic contact pass or run the single-pass internal configuration afterward.

| Condition | Effect or alternative |
|---|---|
| `naturalFrequency <= 0 \|\| dampingRatio <= 0` | Use a hard mimic row with zero CFM. The position pass uses the articulation bias coefficient. |
| Both compliance parameters are positive on a position pass | With `kp = μ²/r`, `kd = 2μζ/r`, use `cfm = 1/[h(hkp + kd)]` and `erp = hkp/(hkp + kd)`. |
| `isVelocityIteration` | Use zero position bias and zero CFM in this helper. Velocity matching remains. |

**What to check**  
Check both link velocities and both joint coordinates at the same substep. Reported per-point normal impulses alone cannot identify the mimic contribution.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L2556–2614](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L2556-L2614) · solveInternalMimicJointConstraints
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L621–625](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L621-L625) · computeRecipMimicJointEffectiveInertia
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L655–676](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L655-L676) · computeMimicJointImpulses
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L724–743](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L724-L743) · computeMimicJointImpulses
- [`physx/source/lowleveldynamics/include/DyContext.h` L181–187](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/include/DyContext.h#L181-L187) · Context::Context
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1336–1380](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1336-L1380) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L1018–1035](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L1018-L1035) · ArticulationConstraintProcessingConfigGPU

<a id="pred-joint-row"></a>

### 64 · Distinguish explicit 1D rows from contact rows

A generic 1D constraint can rotate its prepared offsets before evaluating geometric error, while an internal slider uses a separate articulation helper.

**Reads**  
rAWorld and rBWorld · deltaBody2World.q or mDeltaQ · angularErrorScale · DY_SC_FLAG_SPRING

**Writes or changes**  
raMotion and rbMotion · errorDelta · clamped row bias · 1D appliedForce

The rigid and extended 1D solvers each advance the old offset `r` with `r′ = ΔQ r` and compute `anchorMotion = Δx + r′ − r`. The shared geometric-error helper adds projected anchor motion and a scaled angular projection. Nonspring rows subtract target speed times elapsed time. Spring rows return the motion term alone because their coefficients already encode the spring target.

The rigid path refreshes angular terms using the rotated offsets and can remove components along orthogonal constraint axes. The extended path combines precomputed responses and CFM. Both clamp the bias and then the accumulated impulse. Contact rows instead use projected accumulated motion with their prepared contact levers. The internal prismatic drive uses `computeDriveImpulse`.

| Condition | Effect or alternative |
|---|---|
| `constraintType == eARTICULATION_CONSTRAINT_1D` | Fetch link or rigid delta quaternions and dispatch `solveExt1DBlockTGS`. |
| `flags & DY_SC_FLAG_INEQUALITY` | Use a lower bias bound of `−PX_MAX_F32`. Other 1D rows use `−maxBias`. |
| `!(flags & DY_SC_FLAG_KEEP_BIAS)` at conclusion | Clear the bias-scale slot. Spring rows also have their four packed coefficients cleared. |

**What to check**  
Follow the batch enum. Seeing a prismatic joint in a scene does not prove this generic 1D solver handled its internal drive or limits.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L864–903](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L864-L903) · artiSolveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L724–737](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L724-L737) · solve1DBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L790–850](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L790-L850) · solve1DBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L923–931](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L923-L931) · solveExt1DBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L959–1018](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L959-L1018) · solveExt1DBlockTGS
- [`physx/source/lowleveldynamics/shared/DyCpuGpu1dConstraint.h` L690–710](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpu1dConstraint.h#L690-L710) · computeResolvedGeometricErrorTGS
- [`physx/source/lowleveldynamics/shared/DyCpuGpu1dConstraint.h` L776–779](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpu1dConstraint.h#L776-L779) · computeMinBiasTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L1050–1071](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L1050-L1071) · conclude1DBlockTGS

<a id="pred-link-motion"></a>

### 70 · Propagate a contact response before advancing the jaw

The articulation receives deferred spatial impulses, resolves joint coupling and advances the link pose from the updated joint state.

**Reads**  
impulse0 and impulse1 · slabHasChanges · mStateDirty · mJointVelocities · mMotionVelocity

**Writes or changes**  
articulationDeferredZ · mJointPositions · mAccumulatedPose · mDeltaQ · mDeltaMotion

An extended normal update changes both endpoint velocities within the row loop. The code also accumulates opposite-signed spatial quantities for the articulation’s deferred-impulse convention. Rigid endpoints write velocity slots, while link endpoints store deferred data and mark the articulation dirty. Before later partition work, pending link changes can be averaged and propagated through the tree.

At the substep boundary `stepArticulation1TTGS` flushes dirty velocities. A prismatic child advances `qnew = qold + h q̇` and builds its child transform from the updated parent, joint axis and offsets. Separately the link accumulates `mDeltaMotion += h × mMotionVelocity` and stores the quaternion change relative to `mPreTransform`. These quantities serve different consumers. The next contact projection uses the motion vector, while a generic 1D row can use the quaternion.

| Condition | Effect or alternative |
|---|---|
| `igNodeIndex.isArticulation()` | Store a deferred impulse and flag the affected link and slab. A rigid endpoint stores its updated velocity and previous displacement. |
| `stateDirty & eHAS_IMPULSES` | Average and propagate pending impulses before flushing link and joint velocities. |
| `eFIX_BASE` | Bypass motion integration of the root. Non-root links still advance. |

**What to check**  
Do not interpret the sign of `imp0.top` as a standalone world contact report. Trace the deferred solver convention through the tree. The other jaw’s motion may change before its contact is revisited.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L501–517](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L501-L517) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L687–694](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L687-L694) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L906–957](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L906-L957) · artiSolveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1163–1184](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1163-L1184) · PxgTGSCudaSolverCore::solvePartitions
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3790–3805](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3790-L3805) · artiPropagateVelocityInternal
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3927–3969](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3927-L3969) · stepArticulation1TTGS
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3973–4003](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3973-L4003) · stepArticulation1TTGS
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2551–2564](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2551-L2564) · propagateLink
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2648–2658](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2648-L2658) · propagateLink
