# PhysX 577 · Solver field guide

Start with the first changed value shared by two matched runs. Check its producer, the decision that accepted it and the first consumer that changes the trajectory. At every handoff preserve the actor order, coordinate frame, units, timestep and build. This order is for reading. The engine uses queued tasks, parallel work and mutually exclusive paths.

## Main result

In the 10 mm run the first disagreement is visible before the impulse solve. A near-face seed at frame 135 agrees with the independently reconstructed clearance. After face selection and clipping the reported side of the contact changes. Frame 136 has a real overlap in the simulated pose. At 139 the mismatch has the opposite sign. The Mac matched device records to host poses in `jawtrace.csv`. These are associations, since the GPU print itself lacks a frame ID.

| mm | Step | Side | SAT mm | Seed mm | Clipped mm | Closest callback mm | Kept |
|---|---|---|---|---|---|---|---|
| 10 | 135 | left | 0.991421 | 0.991424 | -10.991426 | -10.991430 | 4 |
| 10 | 136 | left | -10.569250 | -10.569231 | -10.570801 | -10.570800 | 4 |
| 10 | 137 | left | -3.413015 | -3.412984 | -3.413050 | -3.413050 | 4 |
| 10 | 138 | right | -9.854591 | -9.854602 | -6.547250 | -6.547250 | 4 |
| 10 | 139 | right | -21.143266 | -21.143250 | 0.566708 | 0.566710 | 1 |
| 10 | 140 | right | -21.513532 | -21.513533 | 0.009024 | 0.009020 | 1 |
| 10 | 141 | right | -22.332244 | -22.332223 | 0.143805 | 0.143800 | 1 |
| 10 | 142 | right | -23.174983 | -23.174996 | 0.306696 | 0.306700 | 1 |
| 10 | 143 | right | -23.766256 | -23.766279 | -23.995142 | -23.995140 | 4 |
| 9.999999 | 135 | left | 0.991421 | 0.991425 | 0.991425 | 0.991430 | 4 |
| 9.999999 | 137 | right | 0.755761 | 0.755756 | 0.755756 | 0.755760 | 4 |
| 9.999999 | 140 | left | 0.419541 | 0.419544 | -10.419545 | -10.419540 | 4 |
| 9.999999 | 141 | left | -11.141417 | -11.141407 | -11.142832 | -11.142830 | 4 |
| 9.999999 | 142 | left | -3.326461 | -3.326448 | -3.326508 | -3.326510 | 4 |

The default maximum correction speed is 3 m/s in the measured CAP run. At 0.1 m/s the first separation remains −10.99143 mm and peak drift falls from 1870.41759 to 1.50799 mm. A lower correction limit changes the motion while preserving the wrong input. It is a diagnostic control. V5 matches both restored overlap depths. Its 139 restart still drifts more than a metre, so depth alone cannot validate the response.

## Which record to follow

| Question | First checks | Evidence |
|---|---|---|
| Does the input match? | Match scene, runtime mesh, drives, transforms, mass frame, executable and live GPU library. | GPU, SETUP, SHAPE, HULL, BITS, loaded-modules.csv |
| Was a search requested? | Check pair type, offsets, old and refreshed counts, threshold and orientation. | ROOT records, search.csv, threshold experiments |
| Did the feature change? | Match the seed, candidate plane, reference face, clipped points and surviving anchors. | jawtrace.csv, clipping.csv and the contact replay |
| Which solver applied it? | A finger is an articulation link. The torque fixture is an ordinary rigid pair. | Batch type, contact header, row and link responses |
| Why did motion change? | Inspect effective separation, correction bound, response, normal update, friction and integration. | TRACE577 N/F for ordinary rigid rows, REACTION, CONTACT, RATE, BITS |
| When did it change? | Compare the report with pre-step geometry and post-step velocity. | STATE, INTERVAL, LOAD, STEP, BODY and the two frame ledgers |

## Correction limit and impact timing

| Seed | Limit m/s | Min mm | Points | Loaded | Sum of point magnitudes N·s | vₓ m/s | Peak drift mm |
|---|---|---|---|---|---|---|---|
| 139 | 3.0 | -21.14327 | 4 | 1 | 0.27645307 | 0.726516 | 1314.40592 |
| 139 | 2.0 | -21.14327 | 4 | 0 | 0.00000000 | 0.522959 | 1232.90527 |
| 139 | 2.2 | -21.14327 | 4 | 0 | 0.00000000 | 0.522952 | 1227.10252 |
| 139 | 0.1 | -21.14327 | 4 | 0 | 0.00000000 | 0.522959 | 1128.29936 |
| 136 | 3.0 | -10.56925 | 1 | 1 | 1.81708357 | 0.397665 | 11.91241 |
| 136 | 0.1 | -10.56925 | 1 | 1 | 1.01931555 | -0.246150 | 38.41462 |

At seed 139 the contact is separating at about 2.09 m/s by the pre-step point-velocity estimate. At the default limit, one point still reports impulse. The lower limits give zero printed first-step normal impulses. At 2.2 m/s the post-step pose differs from the 2.0 and 0.1 runs even with zero reported impulse. Compare integrated position and final velocity separately. Seed 136 is closing at about 3.35 m/s and retains a nonzero first impulse at 0.1 m/s.

| Seed | Initial µs | Frame | Start µs | End µs | Right min mm | Sum of point magnitudes N·s | Run end µs |
|---|---|---|---|---|---|---|---|
| 137 | 4000 | 1 | 4000 | 8000 | -9.85460 | 1.710909 | 2000000 |
| 137 | 975 | 1 | 975 | 4000 | -0.44160 | 1.663830 | 1996000 |
| 137 | 1000 | 1 | 1000 | 2000 | -0.53464 | 2.824726 | 1964000 |
| 137 | 250 | 3 | 750 | 1000 | 0.29765 | 2.657488 | 1820000 |
| 137 | 125 | 6 | 750 | 875 | 0.27832 | 2.308151 | 1628000 |
| 138 | 4000 | 0 | 0 | 4000 | -9.85457 | 1.710908 | 2000000 |

The SLICE table follows the first right-side impulse. The side is inferred from X normal and checked against the geometry at the measured poses. Every run already reports a point on frame 0. Sampled frames cannot establish a unique continuous crossing time.

## Paths through the investigation

### Follow one closing step

The driven and mimic joints meet the free plate through an extended constraint. Inspect the measured pair and joint state together.

[Identify the exact run](#start) → [Attach the USD stage](#stage) → [Build the CPU and GPU scene](#scene) → [Turn mesh points into collision hulls](#cook) → [Assemble mass and inertia](#mass) → [Separate contact and rest offsets](#offsets) → [Build a fixed base and two sliding fingers](#art-links) → [Open, settle and command closure](#art-command) → [Carry the target into the GPU joint buffers](#art-upload) → [Enter the synchronous step](#sync) → [Schedule collision and advance](#task) → [Update bounds and find possible pairs](#broad) → [Filter overlaps and register interactions](#filter) → [Route the actual geometry pair](#np-dispatch) → [Schedule refresh, conditional search and output](#np-launch) → [Rank the hull planes around each witness](#np-selector) → [Filter world points and reserve contact storage](#np-emit) → [Build one convex patch and combine materials](#np-patch) → [Hand active pairs to dynamics](#islands) → [Select the GPU TGS solver](#tgs-entry) → [Set the substep duration and bias coefficient](#tgs-clock) → [Compute link motion before contact impulses](#art-unconstrained) → [Turn drive gains into a joint impulse](#art-drive-row) → [Place contact and joint work in the same TGS iteration](#art-schedule) → [Route finger–plate contact through the extended solver](#art-external) → [Follow the velocity cap into the contact header](#art-cap) → [Compute the finger–plate normal increment](#art-normal) → [Apply tangential impulses to the linked pair](#art-friction) → [Return the link impulse to the whole mechanism](#art-propagate) → [Couple the two sliders with a mimic constraint](#art-mimic) → [Clamp drive effort, joint travel and joint speed](#art-limits) → [Advance link poses through the joint tree](#art-integrate) → [Separate the final joint state from the contact report](#art-readback) → [Separate normal impulses from friction anchors](#out-extract) → [Read the current report through the C API](#out-api) → [Reconstruct the two pushes](#lab-grasp)

### A clear gap becomes a deep contact

Start before the impulse. Check the previous world poses and hulls, retained manifold and new-search decision. Compare the GJK or EPA witness with the selected face, then each clipped point.

[Reconstruct the two pushes](#lab-grasp) → [Convert actor poses into mass-frame poses](#poses) → [Separate contact and rest offsets](#offsets) → [Bind a pair to its contact manager and output slot](#np-manager) → [Read the cooked hull and simulation distances](#np-layout) → [Initialise the persistent contact manifold](#np-pcm) → [Refresh each anchor in the second shape’s frame](#np-refresh) → [Decide whether relative motion warrants a new search](#np-invalidate) → [Assemble the convex search in B space](#np-scratch) → [Choose the GJK seed and search direction](#np-simplex) → [Bound separation and construct a witness pair](#np-gjk) → [Resolve overlap and inconsistent directions with EPA](#np-epa) → [Insert the direct witness before clipping](#np-seed) → [Rank the hull planes around each witness](#np-selector) → [Select the reference face and orient the contact normal](#np-reference) → [Construct clipped points from vertices and crossing edges](#np-clip) → [Reduce the contact set and commit local anchors](#np-reduce) → [Separate cached anchors from the current output count](#np-persist) → [Filter world points and reserve contact storage](#np-emit) → [Distinguish touch changes from patch-count changes](#np-events) → [ROOT · Read the intervention without inventing frames](#exp-root) → [V1 · Change face ranking in both passes](#exp-v1)

### The same pose behaves differently

Separate cached anchors, a fresh geometric search and a fresh scene. Check the restored float words and joint state first.

[Control correction speed or restore state](#lab-restart) → [Convert actor poses into mass-frame poses](#poses) → [Initialise the persistent contact manifold](#np-pcm) → [Refresh each anchor in the second shape’s frame](#np-refresh) → [Decide whether relative motion warrants a new search](#np-invalidate) → [Choose the GJK seed and search direction](#np-simplex) → [Separate cached anchors from the current output count](#np-persist) → [Filter world points and reserve contact storage](#np-emit) → [Decide whether old friction anchors survive](#tgs-friction-cache) → [Open, settle and command closure](#art-command) → [Route finger–plate contact through the extended solver](#art-external) → [Compute the finger–plate normal increment](#art-normal) → [Interpret REACTION, CONTACT and STATE together](#out-driver) → [Isolate the first right-jaw response](#lab-slice)

### First response changes with step size

A contact inside the offset band may carry no impulse. Compare the first moving frame at fixed dt, then change dt and convert each frame to simulated time.

[Separate first contact from first response](#lab-impact) → [Isolate the first right-jaw response](#lab-slice) → [Separate contact and rest offsets](#offsets) → [Refresh each anchor in the second shape’s frame](#np-refresh) → [Decide whether relative motion warrants a new search](#np-invalidate) → [LOOK · Change how often convex motion requests a search](#exp-look) → [LOOK same · Isolate the two-point threshold](#exp-look-same) → [Bound separation and construct a witness pair](#np-gjk) → [Filter world points and reserve contact storage](#np-emit) → [Set the substep duration and bias coefficient](#tgs-clock) → [Set separation bias, bounce and impulse caps](#tgs-bias) → [Solve one unilateral normal row](#tgs-normal) → [Accumulate pose changes across position passes](#tgs-propagate) → [Map GPU body state back to the actor](#out-pose)

### Support points change the torque

A free rigid pair uses the ordinary rows. Compare the span and order, then normal impulse, friction clamps and moment arm.

[Resolve torque, support and ordering](#lab-rigid) → [Apply force, moment and wake](#loads) → [Insert the direct witness before clipping](#np-seed) → [Construct clipped points from vertices and crossing edges](#np-clip) → [Reduce the contact set and commit local anchors](#np-reduce) → [V4 · Preserve two distinct support locations](#exp-v4) → [Flip · Reverse the two point slots](#exp-flip) → [V5 · Extend the support pair to a verified endpoint](#exp-v5) → [Resolve the patch in solver preparation](#np-handoff) → [Separate conflicting constraints into partitions](#tgs-partition) → [Build each normal row from its world point](#tgs-jacobian) → [Select the whole-island or partition kernel](#tgs-launch) → [Count active slabs before applying mass scaling](#tgs-references) → [Solve one unilateral normal row](#tgs-normal) → [Read TRACE577 N at the normal update](#tgs-trace-normal) → [Solve paired friction rows and clamp their combined impulse](#tgs-friction) → [Read TRACE577 F after both tangent updates](#tgs-trace-friction) → [Average parallel outputs and solve static contacts](#tgs-reconcile) → [Snapshot motion and switch to velocity iterations](#tgs-conclude) → [Publish impulses, update wake state and commit the pose](#tgs-writeback) → [Interpret REACTION, CONTACT and STATE together](#out-driver)

### A large impulse follows a negative gap

Check public limits and inverse masses. Inspect bias and target velocity before looking at impulse clamping. Choose the response path by body class.

[Control correction speed or restore state](#lab-restart) → [Assemble mass and inertia](#mass) → [Apply acceleration, damping and velocity limits](#tgs-preintegrate) → [Transform angular velocity into solver coordinates](#tgs-coordinates) → [Build each normal row from its world point](#tgs-jacobian) → [Set separation bias, bounce and impulse caps](#tgs-bias) → [Route finger–plate contact through the extended solver](#art-external) → [Follow the velocity cap into the contact header](#art-cap) → [Compute the finger–plate normal increment](#art-normal) → [Apply tangential impulses to the linked pair](#art-friction) → [Clamp drive effort, joint travel and joint speed](#art-limits) → [Separate normal impulses from friction anchors](#out-extract) → [Map GPU body state back to the actor](#out-pose) → [Reconstruct the two pushes](#lab-grasp)

### The plate slips under load

Trace the load windows and centre of mass. Check the patch, stored anchors and their break state. Follow the external articulation response for the gripper.

[Compare closure, load, release and swaps](#lab-loads) → [Convert actor poses into mass-frame poses](#poses) → [Apply force, moment and wake](#loads) → [Build one convex patch and combine materials](#np-patch) → [Pack a contact patch into a warp batch](#tgs-pack) → [Decide whether old friction anchors survive](#tgs-friction-cache) → [Choose one or two support anchors](#tgs-anchors) → [Build the tangent basis and friction limits](#tgs-friction-rows) → [Route finger–plate contact through the extended solver](#art-external) → [Follow the velocity cap into the contact header](#art-cap) → [Compute the finger–plate normal increment](#art-normal) → [Apply tangential impulses to the linked pair](#art-friction) → [Return the link impulse to the whole mechanism](#art-propagate) → [Couple the two sliders with a mimic constraint](#art-mimic) → [Separate normal impulses from friction anchors](#out-extract) → [Assemble event headers and two independent ranges](#out-batch) → [Separate the final joint state from the contact report](#art-readback)

### An actor wakes or drifts

Compare per-body motion and scene-level reductions. Verify event flags and the native box against cooked hull dispatch.

[Check the three-body stack](#lab-stack) → [Build the CPU and GPU scene](#scene) → [Turn mesh points into collision hulls](#cook) → [Update bounds and find possible pairs](#broad) → [Filter overlaps and register interactions](#filter) → [Route the actual geometry pair](#np-dispatch) → [Read the cooked hull and simulation distances](#np-layout) → [Filter world points and reserve contact storage](#np-emit) → [Build one convex patch and combine materials](#np-patch) → [Hand active pairs to dynamics](#islands) → [Schedule active bodies and partition work](#tgs-tasks) → [Separate conflicting constraints into partitions](#tgs-partition) → [Apply acceleration, damping and velocity limits](#tgs-preintegrate) → [Accumulate pose changes across position passes](#tgs-propagate) → [Snapshot motion and switch to velocity iterations](#tgs-conclude) → [Publish impulses, update wake state and commit the pose](#tgs-writeback) → [Map GPU body state back to the actor](#out-pose) → [Finish the step and dispatch contact callbacks](#out-fetch)

### The log disagrees with motion

Establish who owns a point, which frame it represents and which impulse components were exposed. Check report eligibility and callback timing.

[Distinguish touch changes from patch-count changes](#np-events) → [Resolve the patch in solver preparation](#np-handoff) → [Publish impulses, update wake state and commit the pose](#tgs-writeback) → [Map GPU body state back to the actor](#out-pose) → [Finish the step and dispatch contact callbacks](#out-fetch) → [Check whether the pair can produce a report](#out-reporting) → [Separate normal impulses from friction anchors](#out-extract) → [Assemble event headers and two independent ranges](#out-batch) → [Read the current report through the C API](#out-api) → [Interpret REACTION, CONTACT and STATE together](#out-driver) → [Reconstruct the two pushes](#lab-grasp)

### Compare stock and changed branches

These are related experiments. Each variant has its own baseline. Read the diff against pristine source before comparing trajectories.

[Rank the hull planes around each witness](#np-selector) → [V1 · Change face ranking in both passes](#exp-v1) → [ROOT · Read the intervention without inventing frames](#exp-root) → [Guard-only · Test the distance check without V1](#exp-guard) → [V2 · Keep the closer separated witness at a corner](#exp-v2) → [V3 · Protect a supported penetrating edge witness](#exp-v3) → [V4 · Preserve two distinct support locations](#exp-v4) → [Flip · Reverse the two point slots](#exp-flip) → [V5 · Extend the support pair to a verified endpoint](#exp-v5) → [LOOK · Change how often convex motion requests a search](#exp-look) → [LOOK same · Isolate the two-point threshold](#exp-look-same) → [Control correction speed or restore state](#lab-restart)

## Confidence and boundaries

- A source reference establishes possible execution. A GPU print only exposes the operands recorded at that site. A missing print does not establish that a branch was skipped.
- Continuous GRASP, freshly restored poses, instrumented runs and controls have distinct histories. Pre-step pose means BITS at k − 1. Post-step pose means BITS at k. At constant step size, frame zero ends at dt. Use INTERVAL for variable steps.
- The plate-oriented signed normal impulse in the independent moments.csv is the negative of the raw printed sum in the local GRASP ledgers. The normal-only report omits friction anchors. Grip and torque require a moment arm and an actor convention.
- The original GPU source is pinned. Names V1 through V5 describe experiments. Controls, shipped libraries, local checked builds and instrumented builds must be distinguished by their mapped hashes.
- Function and control-flow indexes are static, syntax-based and imperfect around macros and templates. Cross-check against the unmodified code.

Source revision `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. See [scope and evidence](README.md).

## Inputs

<a id="start"></a>

### 01 · Identify the exact run

Start with the driver, the recorded mesh and the file loaded in the live process.

**Reads**  
case name · variant · USD bytes · executable · loaded-modules.csv · scene and module SHA-256

**Writes or changes**  
SDK instance · stage attachment · first synchronous step · actor and joint handles

There are several drivers. The gripper uses prismatic joints and a mimic constraint. Impact, skew and torque use two bodies. A fixed dry wall is kinematic. The independent stack has a static floor and three dynamic meshes. These distinctions determine which contact rows and mass responses exist. A flat face on a cooked convex is still a convex mesh in the API.

The checked builds run with a Release host. Compare CUDA source, scene hash, loaded module hash and initial BITS before comparing trajectories. A startup DLL search diagnostic occurred even when Windows subsequently reported the correct module. A file present on disk alone cannot identify what ran.

| Condition | Effect or alternative |
|---|---|
| Stage or required handles missing | The driver exits or jumps to cleanup before the recorded loop. Exclude this run. |
| GPU flag, kernel library or scene differs | Keep the record as a separate configuration. A CPU fallback is not a valid GPU control. |
| The same scene bytes are reused | Compare program and filename too. The impact and torque drivers choose input changes from the filename. |

**What to check**  
Use the run ledger to resolve the suite, variant and original folder. The compile-time flags and plugin digest are distinct checks.

<a id="stage"></a>

### 02 · Attach the USD stage

Resolve a scene and its physics objects before starting the measured trajectory.

**Reads**  
ovphysx_handle_t · ovstage handle and read ordinal · /World/physicsScene · /World/Object

**Writes or changes**  
attached stage · PxScene · PxRigidDynamic · articulation or tip handles

The host obtains a handle, attaches the local USD through the sample helper and performs an initial synchronous step. A gripper then opens and settles before the plate is reset. A two-body driver resets both transforms and velocities. These drivers label the first measured step after setup as frame 0. The stack labels the first SDK step as frame 0.

The wrapper checks that a stage is attached or can be attached before simulation. Contact inspection later reads this same instance. Preserve the scene file, the generated driver and the actual runtime properties together.

| Condition | Effect or alternative |
|---|---|
| No attached physics stage or a failed attachment | Return an error before dispatch. |
| Gripper scene | Find the root articulation, both link joints and the plate. Open the jaws, settle, insert the plate and issue a close target. |
| Impact or support scene | Find the plate and tip. Set their free or kinematic state in the driver before step 0. |

**What to check**  
Compare the last setup line and first measured state. Never include the settling steps in a quoted time-to-contact.

- [`ovphysx/src/ovphysx/ovphysx.cpp` L3037–3092](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysx.cpp#L3037-L3092) · ovphysx_attach_ovstage
- [`ovphysx/src/ovphysx/ovphysx.cpp` L2810–2822](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysx.cpp#L2810-L2822) · ovphysx_step_sync · attachment check

<a id="scene"></a>

### 03 · Build the CPU and GPU scene

Select the dynamics backend, broad phase and solver independently.

**Reads**  
PhysxSceneAPI · GPU dynamics request · CUDA context · broadPhaseType · solverType

**Writes or changes**  
PxSceneDesc.flags · mUseGpuDynamics · mUseGpuBp · mDynamicsContext · mSimulationController

The original gripper scene has GPU broad phase, GPU dynamics, TGS, zero gravity and CCD disabled. The SDK checks availability during construction. The simulation controller creates the active contexts and retains a CPU implementation for pairs requiring fallback. Broad-phase selection controls candidate pairs. Solver selection controls their response.

| Condition | Effect or alternative |
|---|---|
| GPU requested without a usable CUDA context | OVPhysX clears unavailable GPU functionality and warns. Inspect the runtime broad phase separately. |
| GPU broad phase selected | Use the GPU bounds manager. Dynamics uses a separate decision. |
| GPU dynamics enabled | Create the GPU dynamics, narrow-phase and simulation-controller interfaces. CPU dynamics has its own PGS/TGS fork. |

**What to check**  
Require the recorded mode line for these runs, GPU enabled=1, broadphase=4, solver=1. Then check the hull and the actual loaded DLL.

- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1442–1538](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1442-L1538) · scene configuration and CUDA fallback
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1576–1594](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1576-L1594) · solver choice
- [`physx/source/simulationcontroller/src/ScScene.cpp` L736–757](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L736-L757) · CUDA availability
- [`physx/source/simulationcontroller/src/ScScene.cpp` L802–929](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L802-L929) · scene context factories

<a id="cook"></a>

### 04 · Turn mesh points into collision hulls

The narrow phase sees the cooked hull and shape transform, not the nominal thickness string.

**Reads**  
mesh point3f · convexHull or convexDecomposition · mesh scale · cooking data

**Writes or changes**  
PxConvexMeshGeometry · hull vertices and planes · shape local pose · GPU compatibility

The fixture uses one convex hull for the plate and convex decomposition for the two rectangular fingers. A decomposition can return multiple hulls. The log must confirm each finger actually got one. Geometry and winding can change a support vertex, plane ID or incident polygon even if the visible bounding box does not change.

The GPU compatibility test includes the internal extent-to-radius ratio. A valid cooked hull can fail that check. The 1, 2 and 3 mm size trials recorded a plate flag of gpu=0. Their scene still reported GPU dynamics.

| Condition | Effect or alternative |
|---|---|
| Invalid geometry or no result | Creation can fail. Check object and finger counts before classifying motion. |
| Valid convex with missing GPU data or failed shape limits | The runtime can use CPU collision for that pair. |
| GPU-eligible hull | Pass the shape through the contact-manager eligibility test. It can still be routed elsewhere by pair settings. |

**What to check**  
Compare BITS -1 shape, vertex and face records. Type 5 alone does not prove GPU cooking. The ratio test is strictly less than 100.

- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L3085–3113](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L3085-L3113) · eConvexMeshShape
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L3114–3176](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L3114-L3176) · eConvexMeshDecompositionShape
- [`physx/source/geomutils/src/cooking/GuCookingConvexMesh.cpp` L79–107](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/cooking/GuCookingConvexMesh.cpp#L79-L107) · cooking status
- [`physx/source/geomutils/src/convex/GuConvexMesh.cpp` L81–88](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/convex/GuConvexMesh.cpp#L81-L88) · ConvexMesh::isGpuCompatible
- [`physx/source/geomutils/src/convex/GuConvexMeshData.h` L160–166](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/geomutils/src/convex/GuConvexMeshData.h#L160-L166) · checkExtentRadiusRatio

<a id="mass"></a>

### 05 · Assemble mass and inertia

An authored centre can bypass one rounding path without changing the rendered shape.

**Reads**  
density · explicit mass · local shape transform · inertia tensor · authored centre of mass

**Writes or changes**  
mass · mass-space inertia · body2Actor · mass-frame orientation

The loader gathers per-shape mass information, combines transformed centres using mass weights and assembles the parallel-axis contributions. Inspect the precision and order of the multiply, sum and divide. A positive explicit mass and an explicit centre affect different decisions. The SDK uploads mass, diagonal inertia and the centre pose separately for dynamic actors and links.

The 0.5.11 and 0.6.3 Windows 10 mm fixtures exposed the same hulls, masses and inertia, but their centre coordinates differed by one binary32 increment. Controlling the centres reproduced the same 500 printed states across each of 20 matched combinations. This isolates a trigger, not a single responsible commit.

| Condition | Effect or alternative |
|---|---|
| Body has no explicit centre | Use the combined centre when mass data can be computed. |
| Body supplies a centre | Account for translation to that centre while preparing inertia. Recheck the actual tensor after changing it. |
| Valid dynamic actor or link with positive mass | Write mass, mass-space inertia and local centre pose. Other object kinds have their own handling. |

**What to check**  
Compare float words, not just rounded decimals. Local plate Z changed from 0x3be56042 to 0x3be56043 in the 10 mm setup. Both finger X locations also matter.

- [`ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/Mass.cpp` L132–225](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/Mass.cpp#L132-L225) · parseCollisionShapeForMass
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/Mass.cpp` L281–369](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/Mass.cpp#L281-L369) · computeRigidBodyMass
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/MassProperties.h` L178–202](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/MassProperties.h#L178-L202) · MassProperties::sum
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L5659–5705](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L5659-L5705) · PhysXUsdPhysicsInterface::updateMass

<a id="offsets"></a>

### 06 · Separate contact and rest offsets

A reported contact can exist while two shapes still have positive clearance.

**Reads**  
AABB dimensions · scene gravity magnitude · scene timeStepsPerSecond · contactOffset · restOffset

**Writes or changes**  
per-shape contact offset · rest offset · pair search envelope

For the default path the local code forms a lower bound of 2 × (1 / scene rate)² × max(|gravity|, 1). It takes the larger of this value and 0.02 times the smallest full local AABB dimension. A finite positive rest offset is added in that path. Do not substitute the impact loop time step for the scene rate.

The nominal corner uses explicit offsets of 0.55556 mm per shape. Their combined 1.11112 mm envelope admits a 0.5 mm gap. Rest offset is zero. A contact report, penetration, nonzero impulse and first measurable movement can occur at different times.

| Condition | Effect or alternative |
|---|---|
| contactOffset ≥ 0 | Use the authored value, with the source’s correction path if it is no greater than restOffset. |
| No explicit nonnegative offset | Compute the dynamic and geometric lower bounds. |
| Nonfinite rest offset or greater than the contact offset | A nonfinite rest offset requests zero. For a finite rest offset above contact offset, the loader requests zero and then also calls setRestOffset with the original value. Inspect the runtime setter and the value read back. |

**What to check**  
Check SHAPE lines on both sides. The 30–100 mm controls use larger computed plate offsets than the 10 mm plate.

- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L312–350](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L312-L350) · contact/rest offset setup

- [`physx/source/physx/src/NpShape.cpp` L623–633](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpShape.cpp#L623-L633) · Rest offset validation

<a id="poses"></a>

### 07 · Convert actor poses into mass-frame poses

Follow both transforms when a sub-nanometre shift changes the selected face.

**Reads**  
actor-to-world pose · body2Actor · local shape pose · world velocity

**Writes or changes**  
body2World · pose cache · wake state · kinematic target

The actor API sets body2World = actor2World × body2Actor. The fast global-pose getter reverses this composition. The reported position is the actor origin. Linear velocity is at the centre of mass. For an offset rotating body the time derivative of that reported origin need not equal the centre velocity.

For these fixtures with a local centre (0,0,c), centre Z is actor Z + c × (1 − 2qx² − 2qy²) for a unit quaternion. Check the full rotation for a general local centre.

| Condition | Effect or alternative |
|---|---|
| setGlobalPose on an attached body | Update the mass-frame transform and query state. Honour the wake flag. |
| setKinematicTarget | Requires an attached, simulation-enabled kinematic actor. The target is transformed to the mass frame. |
| Centre frame changes on a kinematic actor | Preserve the actor target while changing mass coordinates if one was set. |

**What to check**  
In the early 10 mm comparison, the first world X difference appears on the plate at step 0 and on the fingers at 50 and 55. At BITS 134 both releases agree on joint positions and rates, while all three world X positions differ.

- [`physx/source/physx/src/NpRigidDynamic.cpp` L65–109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.cpp#L65-L109) · NpRigidDynamic::setGlobalPose
- [`physx/source/physx/src/NpRigidDynamic.cpp` L110–153](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.cpp#L110-L153) · kinematic target handling
- [`physx/source/physx/src/NpRigidDynamic.cpp` L155–183](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.cpp#L155-L183) · setCMassLocalPose
- [`physx/source/physx/src/NpRigidDynamic.h` L39–50](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.h#L39-L50) · getGlobalPoseFast
- [`physx/source/physx/src/NpRigidBodyTemplate.h` L398–417](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L398-L417) · setCMassLocalPoseInternal

<a id="loads"></a>

### 08 · Apply force, moment and wake

Separate the external push from the internal reaction that balances it.

**Reads**  
force F · moment τ · lever z · actor mass and inverse inertia · wake state

**Writes or changes**  
spatial acceleration or velocity change · external load accumulator · awake body

For dynamic_below, the force is −0.053 × (0.8, 0.6, 0) N. The moment is −0.053 × z × (−0.6, 0.8, 0) N·m, with z in metres. Frame labels 12 through 36 include 25 force applications. At 4 ms, each applies 0.212 mN·s of normal impulse before adding any collision response. A negative lever has positive torque along the tangent.

For an ordinary force the SDK converts force using inverse mass and torque using world inverse inertia. The gripper load probe instead uses +0.10 N in Z for two 50-frame windows. It also wakes the body.

| Condition | Effect or alternative |
|---|---|
| eFORCE or eACCELERATION | Convert to acceleration when required and accumulate it for the step. |
| eIMPULSE or eVELOCITY_CHANGE | Use the velocity-change path. Do not multiply a one-off impulse by the time step again. |
| Kinematic or invalid body | An ordinary force cannot drive the fixed wall. The moving tip receives the load. |

**What to check**  
Compare the signed lever and MAT, BITS and REACTION records. The initial impact overlaps the first force application. Check later steps for sustained support.

- [`physx/source/physx/src/NpRigidDynamic.cpp` L289–320](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.cpp#L289-L320) · addForce
- [`physx/source/physx/src/NpRigidDynamic.cpp` L344–378](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.cpp#L344-L378) · addTorque
- [`physx/source/physx/src/NpRigidBodyTemplate.h` L509–564](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L509-L564) · addSpatialForce
- [`physx/source/simulationcontroller/src/ScBodySim.cpp` L646–715](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScBodySim.cpp#L646-L715) · BodySim::updateForces

## Dispatch

<a id="sync"></a>

### 09 · Enter the synchronous step

A synchronous API call submits work and later waits for completion.

**Reads**  
handle · stage · step_dt · instance.sim_time

**Writes or changes**  
queued simulation · last_step_dt · sim_time · all_ops_synced

The application calls ovphysx_step_sync. The wrapper validates input, submits simulate(dt,current_time), releases its map lock while fetching results, then reacquires the instance and updates its time bookkeeping. The runtime interface points to physxSimulate and physxFetchResults. The dispatch used by this path requests a single elapsed-time step at the wrapper level. TGS substeps are a different clock.

| Condition | Effect or alternative |
|---|---|
| Negative or nonfinite dt, bad handle, missing stage, overflow | Return an error. No successful step to compare. |
| Elapsed time is positive and noStepping is true | Set one simulation step with this elapsed time before launch. The ordinary fixed-rate branch can subdivide it instead. |
| Runtime error or instance invalidated while fetching | Return failure. Do not advance the stored successful-step clock. |

**What to check**  
Use IMPACT and the observed GPU line for the actual step. Neither a host pause nor CUDA launch blocking changes the requested dt.

- [`ovphysx/src/ovphysx/ovphysx.cpp` L2795–2869](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysx.cpp#L2795-L2869) · ovphysx_step_sync
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysX.cpp` L2641–2654](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysX.cpp#L2641-L2654) · simulation interface table
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXUpdate.cpp` L445–479](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXUpdate.cpp#L445-L479) · physxSimulateSceneInternal / fetch
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXUpdate.cpp` L548–583](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXUpdate.cpp#L548-L583) · physXUpdateNonRenderDispatch

<a id="task"></a>

### 10 · Schedule collision and advance

The native scene builds a task graph. Source order alone is not execution order.

**Reads**  
PxScene · elapsedTime · simulation stage · task continuations · dirty interactions

**Writes or changes**  
collision work · advance continuation · completion task · GPU update tasks

The runtime stepper either fetches with blocking or supplies a completion task and later fetches. NpScene::simulate enters simulateOrCollide in the advance mode. Sc::Scene::simulate sets the time step, sets up kinematics and dirty interactions and connects the collision stage to the advance continuation. Removing a task reference releases a dependency. It is not a direct call to the successor.

| Condition | Effect or alternative |
|---|---|
| Simulation already processing | Reject an overlapping API step. Fetch the previous one before another launch. |
| Split collide path | Schedule collision separately. The full simulate path uses scene execution and completion. |
| GPU dynamics or GPU broad phase | Schedule shape updates before the rigid-body narrow phase. Existing-pair and new-pair work need separate attention. |

**What to check**  
Follow setContinuation and removeReference together, and record stream and event dependencies if investigating a race. The arrow order in this guide is logical.

- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1189–1282](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1189-L1282) · PhysXStepper::run
- [`physx/source/physx/src/NpScene.cpp` L2886–3003](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpScene.cpp#L2886-L3003) · NpScene::simulateOrCollide / simulate
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L57–122](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L57-L122) · stepSetupCollide / simulate / collideStep

<a id="broad"></a>

### 11 · Update bounds and find possible pairs

The broad phase proposes pairs and tracks pair lifetimes. It has no face selection result.

**Reads**  
changed bounds and transforms · contact distances · groups and environment IDs · created and removed handles

**Writes or changes**  
updated AABBs · sorted projections · found and lost overlap lists

GPU pre-integration and bounds updates precede the broad-phase passes when selected. The GPU sweep-and-prune path uploads changed state, orders endpoints and handles updates, additions and removals. A broad-phase candidate is not a contact point. An existing pair can retain a contact manager without reappearing on a new-overlap list.

| Condition | Effect or alternative |
|---|---|
| No created or removed handles and no changed state | The SAP update has an early-out path with a final update allowance after sleep. |
| Handles moved or removed | Refresh projections and mark updated or lost pairs. Newly created handles also require new candidate generation. |
| CCD broad-phase pass | The ordinary rigid pre-integration path is not repeated. The lab has CCD off. |

**What to check**  
If no pair ever reaches contact generation, inspect bounds, offsets, activation and filtering here. Do not start by changing the selector.

- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L286–403](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L286-L403) · first and second pass dependencies
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L746–787](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L746-L787) · updateBoundsAndShapes
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L2648–2692](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L2648-L2692) · preIntegrateAndUpdateBound
- [`physx/source/gpubroadphase/src/PxgAABBManager.cpp` L486–610](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgAABBManager.cpp#L486-L610) · PxgAABBManager update passes
- [`physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp` L1089–1194](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgCudaBroadPhaseSap.cpp#L1089-L1194) · PxgCudaBroadPhaseSap::update
- [`physx/source/gpubroadphase/src/PxgAABBManager.cpp` L828–858](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpubroadphase/src/PxgAABBManager.cpp#L828-L858) · postBroadPhase

<a id="filter"></a>

### 12 · Filter overlaps and register interactions

A surviving overlap still needs flags that allow contact detection and response.

**Reads**  
shape pair and filter attributes · kinematic flags · jointed-body rules · filter shader and callbacks

**Writes or changes**  
FilterInfo · pair flags · shape interaction · low-level contact manager

Filtering checks object types and kinematic policy, joint exclusions and pair-specific rules. The second stage runs the configured filter logic. Trigger and suppressed pairs have different downstream treatment. A pair can be detected without solving forces, and solving a contact does not by itself request all reporting channels.

| Condition | Effect or alternative |
|---|---|
| Kinematic policy or a joint disables collision | Suppress that interaction. Check the articulation’s own self-collision setting. |
| Filter kills or suppresses | No ordinary active shape contact is produced. Suppressed interactions can remain eligible for refiltering. |
| Pair proceeds to the contact manager | Detection, solving, modification and notification flags affect separate decisions. |

**What to check**  
Check the actual two shapes, not just actor names. A changed declaration order does not prove internal pair order changed.

- [`physx/source/simulationcontroller/src/ScFiltering.cpp` L335–393](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScFiltering.cpp#L335-L393) · filterRbCollisionPairShared
- [`physx/source/simulationcontroller/src/ScFiltering.cpp` L162–230](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScFiltering.cpp#L162-L230) · filterRbCollisionPairSecondStage
- [`physx/source/simulationcontroller/src/ScFiltering.cpp` L445–496](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScFiltering.cpp#L445-L496) · filterRbCollisionPair
- [`physx/source/simulationcontroller/src/ScFiltering.cpp` L530–580](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScFiltering.cpp#L530-L580) · runOverlapFilters
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1166–1205](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1166-L1205) · registerContactManagers
- [`physx/source/simulationcontroller/src/ScShapeInteraction.cpp` L997–1044](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScShapeInteraction.cpp#L997-L1044) · contact manager setup

## Contacts

<a id="np-dispatch"></a>

### 13 · Route the actual geometry pair

The contact manager chooses its narrow phase using both geometry types, pair flags and GPU compatibility.

**Reads**  
PxcNpWorkUnit::mFlags · PxsShapeCore::mGeometry · PxConvexMeshGeometryLL::gpuCompatible · mContext.getPCM()

**Writes or changes**  
GPU_BUCKET_ID · mGpuContactManagerBitMap · mNbPairCount

`registerContactManager` starts with `eFallback`. It reads the geometry actually bound to each shape and sorts the two type codes for the upper-triangular dispatch table. The shape and rigid-body labels follow that swap. Equal type codes preserve the input order.

A rectangular mesh cooked as a convex hull enters a different path from a native box. In this stack, the cube floor against a compatible hull and hull against hull both route to `eConvex` when eligible. Their initial geometry dispatch entries differ. Two native boxes use `eBoxBox`. The pair bucket itself was not printed.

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

### 14 · Bind a pair to its contact manager and output slot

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

### 15 · Read the cooked hull and simulation distances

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

### 16 · Separate native boxes and build their contact set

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

### 17 · Recognise the plane–convex branch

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

### 18 · Schedule refresh, conditional search and output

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

### 19 · Initialise the persistent contact manifold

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

### 20 · Refresh each anchor in the second shape’s frame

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

### 21 · Decide whether relative motion warrants a new search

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

### 22 · Assemble the convex search in B space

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

### 23 · Choose the GJK seed and search direction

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

### 24 · Bound separation and construct a witness pair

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

### 25 · Resolve overlap and inconsistent directions with EPA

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

### 26 · Insert the direct witness before clipping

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

### 27 · Rank the hull planes around each witness

An inclusive signed-distance admission test followed by a strict distance-band test can select the opposite face.

**Reads**  
shape-space witnessPt · pPolygonPlanes · scale / rot · radius · toleranceLength · direction n

**Writes or changes**  
localWitness · minDist · bestProjection · bestPlaneAIdx / bestPlaneBIdx

The selector converts the witness to vertex space by rotating into the scale frame, dividing componentwise by scale and rotating back. Its tolerance is `T = clamp(0.01 × radius, 0.01 × toleranceLength, 0.05 × toleranceLength)`. For each outward plane, `pd = plane.distance(localWitness)`. The original code assigns the signed `pd` to accepted planes and `PX_MAX_F32` to rejected ones. It reduces the minimum over the warp.

The second pass recomputes exactly that ranking value. Only values strictly less than one tolerance above the minimum compete by normal alignment. A selects with `aToB.rotateInv(−normal)`, B with `normal`. Each chooses the smallest projection onto its own supplied direction.

For a unit-scale slab with a witness on one face, suppose the near and opposite planes give 0 and `−T`. Both pass admission. The opposite plane sets the minimum. The near plane misses the strict band by equality. At tolerance length 1 m and a sufficiently small internal radius, T is 10 mm. The equality is in the computed floats, so authored thickness alone cannot determine it.

A pose match in the independent jawtrace.csv links the 10 mm stock left-jaw event at 135 to a seed of +0.991424 mm and a clipped minimum of −10.991426 mm. At 139 on the right, the seed is −21.143250 mm and the single clipped point is +0.566708 mm. In both examples the seed agrees closely with the reconstructed box depth. Inspect the face and clipping stages between those two records. The match uses geometry, not a frame number printed by CUDA.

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

### 28 · Select the reference face and orient the contact normal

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

### 29 · Construct clipped points from vertices and crossing edges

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

### 30 · Reduce the contact set and commit local anchors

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

### 31 · Separate cached anchors from the current output count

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

### 32 · Filter world points and reserve contact storage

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

### 33 · Build one convex patch and combine materials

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

### 34 · Distinguish touch changes from patch-count changes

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

### 35 · Resolve the patch in solver preparation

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

## Handoff

<a id="islands"></a>

### 36 · Hand active pairs to dynamics

After contact generation, touch state and island connectivity decide what is solved together.

**Reads**  
contact-manager output · touch events · island edges · active bodies

**Writes or changes**  
sorted contact list · active islands · body data · dynamics tasks

The advance chain runs the second narrow-phase pass, collects contact-manager outputs and updates islands. GPU and CPU scheduling differ. The GPU route proceeds via updateBodies, updateDynamics, post-partitioning and controller update before postSolver. This handoff belongs after contact generation in the reading path.

| Condition | Effect or alternative |
|---|---|
| New or reactivated contacts | Second-pass narrow phase updates managers for newly active interactions. |
| GPU dynamics or broad phase and not a CCD pass | Sort contact data as part of postNarrowPhase. |
| Time step nonzero | Build the continuation chain. With CCD enabled extra work is inserted after integration. |

**What to check**  
Check pair count and island membership before interpreting an absent solver row. The two-body torque fixture has no articulation path.

- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1371–1439](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1371-L1439) · advanceStep
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1470–1496](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1470-L1496) · secondPassNarrowPhase
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1525–1567](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1525-L1567) · postNarrowPhase / islandGen
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1763–1789](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1763-L1789) · solver
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L2030–2118](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L2030-L2118) · updateBodies / updateDynamics
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L2709–2737](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L2709-L2737) · sortContacts

## TGS

<a id="tgs-entry"></a>

### 37 · Select the GPU TGS solver

The scene chooses the dynamics backend before any contact rows are created.

**Reads**  
useGpuDynamics · desc.solverType · CUDA context and kernel manager

**Writes or changes**  
mDynamicsContext · mGpuSolverCore · world solver body

The GPU factory receives the scene’s solver type. For Temporal Gauss–Seidel (TGS), `PxgTGSDynamicsContext` creates `PxgTGSCudaSolverCore`, its streams and pinned contact, patch and force buffers. World slot 0 has zero velocity, zero inverse mass and a zero inverse-inertia factor. The dynamic body range starts after world and kinematics.

For the two-body torque probe, the log records `GPU enabled=1`, `broadphase=4`, `solver=1`. The last field corresponds to `eTGS`. The broadphase code describes pair discovery and says nothing about the row-update formula.

| Condition | Effect or alternative |
|---|---|
| `!useGpuDynamics` | The scene selects CPU dynamics. Its TGS implementation in `DyTGSDynamics.cpp` is outside this GPU path. |
| `!gpuKernelWrangler \|\| !cudaContextManager` | The GPU factory returns null. |
| `solverType == PxSolverType::eTGS` | Construct the TGS context. The other GPU branch constructs `PxgDynamicsContext` for PGS. |

**What to check**  
Pair the scene flags with the live module hash and the CUDA trace. A GPU flag alone cannot identify a contact kernel.

- [`physx/source/simulationcontroller/src/ScScene.cpp` L850–896](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L850-L896) · Scene initialization
- [`physx/source/physxgpu/src/PxgPhysXGpu.cpp` L208–225](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physxgpu/src/PxgPhysXGpu.cpp#L208-L225) · PxgPhysXGpu::createGpuDynamicsContext
- [`physx/source/gpusolver/src/PxgTGSDynamicsContext.cpp` L13–48](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSDynamicsContext.cpp#L13-L48) · PxgTGSDynamicsContext
- [`physx/include/PxSceneDesc.h` L57–69](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxSceneDesc.h#L57-L69) · PxSolverType

<a id="tgs-tasks"></a>

### 38 · Schedule active bodies and partition work

The GPU context joins the island and body preparation work before it launches the constraint solve.

**Reads**  
active island nodes · mBodyCount · mArticulationCount · narrowphase outputs

**Writes or changes**  
mIslandContextPool[0] · mPrepTask · mGpuPrePrepTask · mGpuTask

`update` wires task continuations. Body and integration tasks can start while the incremental partitioner updates active edges. `updatePostPartitioning` consumes its completed partition tables. This GPU implementation combines active work into one solver island for load balancing, while retaining island IDs and static touch counts for later sleep decisions.

`PxgGpuPrePrepTask` runs pre-integration and constraint pre-preparation. `PxgGpuTask` runs joint pre-preparation, final constraint preparation and `doConstraintSolveGPU`. These are host scheduling boundaries. CUDA launches inside them may return before the device finishes.

| Condition | Effect or alternative |
|---|---|
| `needsSolve(...)` is false | With no active bodies, articulations, particles or deformables, the context skips the solve path. An active body with zero contacts can still integrate. |
| `getNarrowphaseCore()->mCudaContext->isInAbortMode()` | Post-partition work resolves the continuation when needed and returns early. |
| `needsSolve(...)` is true | Install the solver task chain. Assign `mBodyStartIndex = 1 + kinematicCount` and one shared island context. |

**What to check**  
An empty contact report can describe a free moving body or a sleeping pair. Check the body state and wake history before inferring that the step was skipped.

- [`physx/source/gpusolver/src/PxgContext.cpp` L2108–2115](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2108-L2115) · needsSolve
- [`physx/source/gpusolver/src/PxgContext.cpp` L2252–2306](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2252-L2306) · PxgGpuContext::update
- [`physx/source/gpusolver/src/PxgContext.cpp` L2309–2356](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2309-L2356) · PxgGpuContext::updatePostPartitioning
- [`physx/source/gpusolver/src/PxgContext.cpp` L2032–2075](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2032-L2075) · PxgGpuTask and PxgGpuPrePrepTask

<a id="tgs-partition"></a>

### 39 · Separate conflicting constraints into partitions

The partitioner prevents two ordinary edges in the same partition from simultaneously writing one finite-mass body.

**Reads**  
PartitionEdge · mNodeBitmap · infinite-mass and articulation flags

**Writes or changes**  
mPartitionIndexArray · mNodeEntries · mCSlab.mPartitionArray

An edge is a solver graph entry. A geometric edge on a convex hull is a different concept. `addEdge_Stage2` scans slabs of 32 partition bits, ORs occupied bits for the two finite-mass endpoints, and selects the lowest unused bit. `addEdgeInternal` records the partition and endpoint references.

The combined partition array groups original partitions by `i & (maxPartitions−1)` with a power-of-two maximum. This permits multiple slabs of work for a body. Later stages track separate solver velocities and average their changes.

| Condition | Effect or alternative |
|---|---|
| `!edge->isArticulation0() && edge->hasInfiniteMass1()` with `RIGID_STATIC_EDGE_SOLVER` | Offer the edge to `addStaticRBContactManager`. The infinite-mass side can be a static or kinematic actor. |
| `!specialHandled && map != 0xFFFFFFFF` during insertion | Use `PxLowestSetBit(~map)` and mark that slot for each finite-mass endpoint. |
| `!success` after scanning existing slabs | Allocate a slab and use its first partition. |

**What to check**  
The gravity stack has both floor and dynamic contacts. The dynamic tip and plate can use the ordinary rigid path. Neither scene’s USD declaration order specifies its batch slot.

- [`physx/source/gpusolver/src/PxgConstraintPartition.cpp` L20–25](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgConstraintPartition.cpp#L20-L25) · RIGID_STATIC_EDGE_SOLVER
- [`physx/source/gpusolver/src/PxgConstraintPartition.cpp` L591–627](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgConstraintPartition.cpp#L591-L627) · PxgIncrementalPartition::addContactManager
- [`physx/source/gpusolver/src/PxgConstraintPartition.cpp` L898–960](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgConstraintPartition.cpp#L898-L960) · PxgIncrementalPartition::addEdge_Stage2
- [`physx/source/gpusolver/src/PxgConstraintPartition.cpp` L309–355](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgConstraintPartition.cpp#L309-L355) · PxgIncrementalPartition::addEdgeInternal
- [`physx/source/gpusolver/src/PxgConstraintPartition.cpp` L2649–2675](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgConstraintPartition.cpp#L2649-L2675) · PxgIncrementalPartition::updateIncrementalIslands_Part3

<a id="tgs-clock"></a>

### 40 · Set the substep duration and bias coefficient

TGS divides each outer step by the maximum position iteration count and runs velocity iterations separately.

**Reads**  
solverIterationCounts · mDt · mCachedPositionIterations · mCachedVelocityIterations

**Writes or changes**  
stepDt · stepInvDtF32 · biasCoefficients.rigidContact

For rigid bodies the low byte gives position iterations and the high byte gives velocity iterations. Independent maxima enter the shared solver context. Write `H` for the outer timestep, `P` for position iterations, `V` for velocity iterations and `h = H/P`. The prepared inverse substep is `P × invDtF32`.

For TGS, the rigid contact coefficient is `β = min(0.8, 2/√P)`. With the torque probe’s 64 + 1 settings and H = 4 ms, h = 62.5 µs and β = 0.25. The stack requests 16 + 2. Changing H changes the substep and the duration of a 500-frame recording. It does not force a new convex search at every solver iteration.

| Condition | Effect or alternative |
|---|---|
| `isTGS` | Compute the iteration-dependent rigid coefficient. The corresponding PGS coefficient is fixed at 0.8. |
| `b < context.mNumPositionIterations` | Run a positional solve and advance accumulated time by h. |
| `b < context.mNumVelocityIterations` | Run the velocity solve at the accumulated time. These iterations add no pose substep. |

**What to check**  
Check `TRACE577` elapsed increments within a patch. At 64 + 1 the first position pass starts at zero and the velocity pass is near H. Binary32 accumulation can differ from the nominal H.

- [`physx/source/gpusolver/src/PxgContext.cpp` L1030–1047](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1030-L1047) · PxgAtomIntegrationTask::runInternal
- [`physx/source/gpusolver/src/PxgContext.cpp` L1257–1263](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1257-L1263) · PxgGpuContext::doConstraintPrePrepCommon
- [`physx/source/gpusolver/src/PxgContext.cpp` L1971–1978](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1971-L1978) · PxgGpuContext::doPreIntegrationGPU
- [`physx/source/lowleveldynamics/shared/DyCpuGpuBiasCoefficient.h` L23–40](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuBiasCoefficient.h#L23-L40) · BiasCoefficientCollection::set
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L153–169](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L153-L169) · PxgTGSCudaSolverCore::constructSolverSharedDesc
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1245–1259](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1245-L1259) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel

<a id="tgs-preintegrate"></a>

### 41 · Apply acceleration, damping and velocity limits

Pre-integration prepares unconstrained velocities and the body data that contact preparation will sample.

**Reads**  
PxgBodySim · externalLinearAcceleration · externalAngularAcceleration · gravity · lockFlags

**Writes or changes**  
initialLinVelXYZ_invMassW · initialAngVelXYZ_penBiasClamp · outSolverVelocity

On the ordinary path, add gravity scaled by `accelScale` if enabled and add the supplied accelerations over H. Multiply linear and angular velocities independently by `max(1 − damping × H, 0)`. If a squared speed exceeds its squared maximum, scale that vector by `√(limit²/speed²)`. Locked components are zeroed. A zero gravity scene can still receive applied forces and torque.

The optional external-forces-every-iteration flag defers acceleration. The prepass then supplies zero external accelerations and suppresses gravity. The position loop can call `applyTGSSubstepGravity`, updating mapped slots and the accumulated output using h. The prepass damping and speed checks remain separate.

In `dynamic_below` the driver gives the tip an initial speed of 20 mm/s. For frames 12 through 36 inclusive it requests a force along the negative test axis and a torque along the tangent. The lever is −1.5 mm, so the scalar torque is `−lever × 0.053 N = +0.0000795 N·m`. The driver wakes the body with both calls.

| Condition | Effect or alternative |
|---|---|
| `disableGravity \|\| skipGravityApplication` | Suppress prepass gravity. `skipGravityApplication` also suppresses the two prepass acceleration inputs. |
| `externalForcesEveryTgsIterationEnabled` | Dispatch the substep acceleration path ahead of the partition solve. |
| `internalFlags & PxsRigidBody::eENABLE_GYROSCOPIC_GPU` | Update local angular momentum for the gyroscopic term, rescale its magnitude and convert the angular change back to world space. |

**What to check**  
Use the actual `MAT` damping and force schedule. `TRACE577` alone does not report the external-force flag or identify which acceleration branch ran.

- [`physx/source/gpusolver/src/CUDA/preIntegrationTGS.cu` L6–22](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegrationTGS.cu#L6-L22) · preIntegrationLaunchTGS
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L54–117](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L54-L117) · bodyCoreComputeUnconstrainedVelocity
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L248–304](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L248-L304) · preIntegration
- [`physx/source/gpusolver/src/PxgTGSDynamicsContext.cpp` L85–88](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSDynamicsContext.cpp#L85-L88) · PxgTGSDynamicsContext
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1307–1334](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1307-L1334) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1594–1635](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1594-L1635) · applyTGSSubstepGravity

<a id="tgs-coordinates"></a>

### 42 · Transform angular velocity into solver coordinates

Scaled angular velocity lets the row solver evaluate rotational response with dot products.

**Reads**  
body2World.q · inverseInertiaXYZ_contactReportThresholdW · physical angular velocity ω

**Writes or changes**  
sqrtInvInertia · solver angular velocity u · deltaBody2World

Let `R` rotate the principal inertia frame into world space. The kernel builds the symmetric matrix `S = R diag(√invI) Rᵀ` and its reciprocal factor `T` on the movable axes. It saves `u = Tω` for the solver. Recover physical angular velocity as `ω = Su` on those axes. The matrix in `PxgSolverTxIData` is S. Its delta pose starts at identity.

For a lever r and direction n, the stored angular Jacobian is `a = S(r × n)`. Thus `u·a = ω·(r × n)` for unconstrained axes and `a·a = (r × n)ᵀ I⁻¹(r × n)`. An impulse increment J gives `Δu = aJ` before dominance and reference scaling. The initial angular velocity in body data is still physical.

| Condition | Effect or alternative |
|---|---|
| `safeSqrtInvInertia[k] == 0` | Use zero for that reciprocal factor and avoid division by zero. |
| `bodyId >= bodyOffset` during propagation | Multiply the stored angular vector by S to integrate a dynamic body. The kinematic branch takes the angular velocity directly. |

**What to check**  
Use the mass-frame orientation, including the local COM rotation in the BITS mass record. A direct comparison between traced `angVel0` and world angular velocity in rad/s mixes coordinates.

- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L18–51](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L18-L51) · computeSafeSqrtInertia and transformInertiaTensor
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L266–306](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L266-L306) · preIntegration
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L320–334](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L320-L334) · preIntegration
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L397–406](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L397-L406) · preIntegration
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L503–521](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L503-L521) · propagateAverageSolverBodyVelocityTGS

<a id="tgs-pack"></a>

### 43 · Pack a contact patch into a warp batch

A warp prepares up to 32 patch descriptors, with a separate row count for each valid lane.

**Reads**  
mNpOutputIndices · cmOutput->contactPatches · cmOutput->contactPoints · work-unit flags

**Writes or changes**  
PxgBlockContactData · PxgBlockContactPoint · batch.startConstraintIndex · batch.startFrictionIndex · mWriteback

The GPU pre-preparation kernel resolves a narrowphase ID through the bucket offsets. It reads the patch index, contact stream, previous friction count and force buffer offset. Lane zero reserves as many normal-row slots as the largest contact count in the warp, plus four friction slots. Each slot holds values across lanes. A row index is local to a patch.

The shared-memory converter fills the patch normal, restitution, damping, friction coefficients, inverse mass scales, rest distance and flags. Ordinary points carry a position and separation. Their default target velocity is zero and the point impulse cap is `PX_MAX_REAL`. The writeback address includes the patch’s start contact index.

| Condition | Effect or alternative |
|---|---|
| `hasContacts && patchIndex < cmOutput->nbPatches` | Resolve this patch’s contacts. A missing patch contributes zero rows. |
| `internalFlags & eFORCE_NO_RESPONSE` | Skip response data extraction and leave the solver contact count at zero. |
| `internalFlags & eCOMPRESSED_MODIFIED_CONTACT` | Read two records per point, including the supplied target velocity and maximum impulse. |
| `flags & eDOMINANCE_0` or `eDOMINANCE_1` | Set that side’s linear and angular response scales to zero. |

**What to check**  
Check the valid lane count and patch index before comparing a contact report with a row trace. Multiple solver lanes can belong to the same pair.

- [`physx/source/gpusolver/src/PxgSolverCore.cpp` L550–567](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgSolverCore.cpp#L550-L567) · PxgSolverCore::constraintPrePrepParallel
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L936–980](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L936-L980) · constraintContactBlockPrePrepLaunch
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L990–1029](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L990-L1029) · constraintContactBlockPrePrepLaunch
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L145–232](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L145-L232) · createSolverContactConstraintDescsFromPatchWithSharedMem
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L287–301](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L287-L301) · createSolverContactConstraintDescsFromPatchWithSharedMem

<a id="tgs-friction-cache"></a>

### 44 · Decide whether old friction anchors survive

The friction cache can preserve a local point pair while the normal contact rows are rebuilt.

**Reads**  
prevFrictionIndices · prevFrictionPatches · prevFrictionAnchors · correlationDistance

**Writes or changes**  
currFrictionPatches · currFrictionAnchors · frictionIndices

Final contact preparation records an edge and patch index for the next frame. `processFrictionPatch` initializes the patch normals in both local body frames and looks for compatible anchors. It compares the previous body-0 normal to the new normal, and also to the old body-1 normal rotated into body 0. Both dot products must exceed `PXC_SAME_NORMAL = 0.999`.

For each old anchor, `pointsAreClose` tests the absolute displacement projected onto the patch normal against the correlation distance. Tangential displacement is left available for the friction error. This cache is separate from the convex narrowphase manifold. Copying the anchors does not carry the previous frame’s scalar impulses into newly prepared rows.

| Condition | Effect or alternative |
|---|---|
| `disableStrongFriction \|\| disableFriction` | Skip old-anchor lookup. A patch with target velocities also sets the strong-friction disable flag. |
| `prevFrictionStartIndex == 0xFFFFFFFF \|\| frictionPatchCount == 0 \|\| !prevFrictionIndices` | No old patch is available for reuse. |
| `!oldPatch.broken && 0 < anchorCount <= nbContacts` and both normal and proximity tests pass | Copy the local anchors, normals and count, then measure the old anchor span. Otherwise continue looking. |

**What to check**  
An old patch with two anchors cannot be copied onto a one-contact patch. The helper returns true even if no match is found, so inspect the copied anchor count.

- [`physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu` L317–339](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu#L317-L339) · contactConstraintBlockPrepareParallelLaunchTGS
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L162–166](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L162-L166) · createSolverContactConstraintDescsFromPatchWithSharedMem
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L661–690](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L661-L690) · processFrictionPatch
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L213–275](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L213-L275) · getFrictionPatches
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L31–31](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L31-L31) · PXC_SAME_NORMAL
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L145–152](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L145-L152) · pointsAreClose

<a id="tgs-anchors"></a>

### 45 · Choose one or two support anchors

The eligible point order and the span of the patch determine how many tangential lever arms are available.

**Reads**  
point_separationW · anchorSqDistance · frictionOffsetThreshold · restDistance

**Writes or changes**  
anchorCount · contactID · body0Anchors · body1Anchors

`growPatches` first computes a bounding box over the current contact positions. With one old anchor, it transforms that anchor from body 0 to seed the search. Otherwise the first eligible point seeds it. A second distinct point can establish a two-anchor patch. Later candidates can replace an endpoint if they extend the current span. This one-pass rule is order sensitive.

New world points are transformed into each body’s local frame. The two-anchor switch also executes the first-anchor case. A preserved first anchor keeps its previous local coordinates. The same normal count can therefore produce different friction geometry on successive frames.

| Condition | Effect or alternative |
|---|---|
| `disableFriction` | Skip growth. Zero friction coefficients alone need not prevent row construction. |
| `oldAnchorCount == 2 && 4 × anchorSqDistance >= frictionPatchDiagonalSq` | Keep the old pair. If the extent test fails, rebuild from the current contacts. |
| `separation < frictionOffsetThreshold + restDistance` | Admit the point for growth, even at positive separation. |
| `pointDistSq > 1e-8` for a second anchor | Accept the point. At metre scale the distance threshold is 0.1 mm. |

**What to check**  
Use the N record’s normal and friction counts together. Two normal points need not create two anchors, and two anchors do not guarantee that either carries load.

- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L52–109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L52-L109) · growPatches
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L109–148](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L109-L148) · growPatches
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L152–177](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L152-L177) · growPatches
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L682–690](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L682-L690) · processFrictionPatch

<a id="tgs-jacobian"></a>

### 46 · Build each normal row from its world point

The two centre-of-mass lever arms determine how much a normal impulse changes relative speed.

**Reads**  
bodyFrames · normal_restitutionW · point_separationW · offsetSlop · mInvMassScale

**Writes or changes**  
raXn_extraCoeff.xyz · rbXn_targetVelW.xyz · resp0 · resp1 · numNormalConstr

The TGS launch loads physical initial velocities from `PxgSolverBodyData`. For each point p it forms `rA = p − xA`, `rB = p − xB` from the dynamic mass-frame origins. Let `L = n·(vA − vB)` and `W = (rA × n)·ωA − (rB × n)·ωB`. The threshold is `max(offsetSlopA, offsetSlopB) × max(1, L == 0 ? 1 : W/L)`. The ratio is signed. Each component of each cross product below that magnitude threshold becomes zero.

Call the filtered cross products cA and cB. Store `a = SA cA` and `b = SB cB`. Each side contributes `resp = scaledInvMass × |n|² + angularScale × |S c|²`. The preparation velocity `vrel` uses the filtered products and the physical angular velocities. Moving the point along a face can change the impulse even with an identical normal and separation.

| Condition | Effect or alternative |
|---|---|
| `threadIndexInWarp >= descStride` | Skip this padded descriptor. |
| `contactCount == 0` | Clear normal and friction row counts, invalidate the force writeback offset and return. |
| `abs(component) < slop` | Drop that axis of the angular lever before computing response. Equality is retained. |

**What to check**  
Use the COM pose and its principal axes when reconstructing the response. In `dynamic_below`, the plate’s mass frame is offset and rotated relative to its actor frame.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L936–959](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L936-L959) · PxgTGSCudaSolverCore::contactConstraintPrepareParallel
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu` L317–377](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrepTGS.cu#L317-L377) · contactConstraintBlockPrepareParallelLaunchTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L1194–1205](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L1194-L1205) · createFinalizeSolverContactsBlockGPUTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L797–859](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L797-L859) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L866–913](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L866-L913) · setupFinalizeSolverConstraintsBlockTGS

<a id="tgs-bias"></a>

### 47 · Set separation bias, bounce and impulse caps

Each row gets a rest-adjusted separation, a target normal speed and an impulse bound before iteration begins.

**Reads**  
separation · restDistance · restitution · bounceThresholdF32 · targetVel_maxImpulseW

**Writes or changes**  
solverContact.separation · biasCoefficient · rbXn_targetVelW.w · maxImpulse · appliedForce

Let `g = separation − restDistance`. For an ordinary contact the stored bias coefficient is `−1/h` when g is positive and `−β/h` otherwise. This choice is made during preparation. The target starts at the contact target velocity projected onto n. The scene passes a negative bounce threshold into dynamics.

For a qualifying bounce, add `−vrel × restitution` to the target and add `target × (H + g/vrel)` to the stored separation. Then subtract side A’s normal point speed for a kinematic A and add side B’s for a kinematic B. The cap is the minimum of both body limits and the point limit. Each row’s accumulated impulse starts at zero.

| Condition | Effect or alternative |
|---|---|
| `restitution > 0 && bounceThreshold > vrel && −vrel > g/H` | Apply the restitution adjustment. Slow or nonclosing contacts keep their original target. |
| `restitution < 0` | Use compliant coefficients. Suppress damping if separated and `−vrel × H <= g`. Store `a = h × (effectiveDamping − h × restitution)` for the iterative update. |
| `restitution == 0` | Use the ordinary bias without bounce. This includes the logged dynamic_below materials. |

**What to check**  
The contact offsets govern which pairs reach this stage. To reconstruct bias, subtract the rest distance from the contact’s signed separation.

- [`physx/source/simulationcontroller/src/ScScene.cpp` L974–974](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L974-L974) · Scene bounce threshold
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L915–963](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L915-L963) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L157–161](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L157-L161) · computeCompliantDamping
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L328–358](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L328-L358) · computeCompliantContactCoefficientsTGS

<a id="tgs-friction-rows"></a>

### 48 · Build the tangent basis and friction limits

Every anchor gets two tangent rows, with a possible extra twist row for a single anchor.

**Reads**  
anchorCount · initial velocity difference · static and dynamic friction · torsionalFrictionData

**Writes or changes**  
frictionNormals · frictionHeader.biasCoefficient · numFrictionConstr · raXn_error · torsionalFrictionScale

Remove the normal component of the initial linear velocity difference. Normalize this tangent t0, using a geometric fallback for low slip, and set `t1 = n × t0`. For each local anchor pair, rotate the arms and compute world error `E = (xA + rA) − (xB + rB)`. Each row stores its projected error `t·E`, projected target, scaled angular levers and two response contributions. Tangential cross products use the pair offset slop directly.

A two-anchor patch halves both friction coefficients per anchor. One anchor uses the full coefficients. With two tangents per anchor and optional torsion, the stored row total can be 0, 2, 3 or 4. Newly prepared friction impulses start at zero.

| Condition | Effect or alternative |
|---|---|
| `\|t0\|² <= 0.0001` | Use `(0,−nz,ny)` if `\|nx\| < 0.70710678`, otherwise `(−ny,nx,0)`, then normalize. |
| `eDISABLE_STRONG_FRICTION` | The tangential positional bias rate is zero. Otherwise it is `1/h`. |
| `aCount == 1` and either torsional radius is positive | Append a pure angular row with scale `max(minRadius, √(max(0,−minGap) × patchRadius))`. |

**What to check**  
Record the tangent basis before interpreting a friction sign. A sign flip in a basis vector can reverse the stored scalar with no change to the world impulse.

- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L970–1016](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L970-L1016) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L1018–1077](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L1018-L1077) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L1082–1110](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L1082-L1110) · setupFinalizeSolverConstraintsBlockTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L1112–1146](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L1112-L1146) · setupFinalizeSolverConstraintsBlockTGS

<a id="tgs-launch"></a>

### 49 · Select the whole-island or partition kernel

The host chooses a launch geometry on each pass, and both rigid routes call the same contact-row routine.

**Reads**  
context.mBodyCount · context.mBodyStartIndex · numSlabs · mArticulationCount · isVelocityIteration

**Writes or changes**  
solverBodyVelPool · shared body velocities · per-partition output slots

`initializeSolverVelocitiesTGS` packs linear velocity, scaled angular velocity and initially zero motion deltas into three float4 values. It seeds the accumulated output and valid slab slots. The host starts with `accumulatedDt = 0`, `minPen = −PX_MAX_F32` and friction enabled. Each position pass solves partitions, handles any static work, propagates motion, then advances time by h.

A small rigid island can run all its dynamic partitions inside one 256-thread block. Its warps process batch descriptors and synchronize between partitions. The general route launches `solveBlockUnified` across partitions. Both branches call `solveContactBlockTGS` for `eCONTACT`. The general route uses a different dispatch for articulation contacts.

| Condition | Effect or alternative |
|---|---|
| `!isVelocityIteration && context.mArticulationCount == 0 && bodyCount <= 944` | Launch `solveWholeIslandTGS`. Here `bodyCount = (mBodyCount + mBodyStartIndex) × numSlabs`. |
| The whole-island guard fails | Iterate partitions. Grid row zero enters `solveBlockPartitionTGSInternal`. A second grid row handles articulation work when present. |
| `batch.constraintType == eCONSTRAINT_1D` | Use the joint-row path instead of the normal and friction row loops. |

**What to check**  
The small two-body examples fit the intended whole-island position path under the guard. The velocity pass fails that guard by design. The N and F hooks alone cannot identify the launch kernel.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L648–727](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L648-L727) · initializeSolverVelocitiesTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1254–1308](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1254-L1308) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1101–1138](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1101-L1138) · PxgTGSCudaSolverCore::solvePartitions
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1697–1785](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1697-L1785) · solveWholeIslandTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1373–1388](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1373-L1388) · solveBlockUnified
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1019–1078](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1019-L1078) · solveBlockPartitionTGSInternal

<a id="tgs-references"></a>

### 50 · Count active slabs before applying mass scaling

A preliminary normal-row calculation estimates how many independent copies of each body need to share its response.

**Reads**  
solverBodyVelPool · contacts.appliedForce · slabId · constraintsPerPartition

**Writes or changes**  
solverEncodedReferenceCount · curRef0 · curRef1

`precomputeReferenceCount` uses the cumulative batch end at the final partition to cover the island’s batches. `markActiveSlab_rigidBodyTGS` checks a row against the current velocities without committing an impulse. Each active dynamic endpoint atomically sets a bit for its slab. `countActiveSlabs` returns at least one even for an empty bitset.

The actual solve multiplies each side’s inverse mass, angular dominance and prepared response by its reference count. For side factors fA and fB, the effective inverse mass is `K = fA × resp0 + fB × resp1`. For the formulas below, `K⁻¹` means `1/K` for positive K and zero otherwise. This is the ordinary velocity multiplier. The later average reconciles the copies.

| Condition | Effect or alternative |
|---|---|
| `context.mNumPartitions == 0` | There is no dynamic partition scan. |
| `batch.constraintType == eCONSTRAINT_1D` | Mark the slab active directly. |
| `abs(deltaF) > 1e−8` in `checkActiveContactBlockTGS` | An estimated normal impulse change makes the slab active. The helper returns false if no normal row passes. |

**What to check**  
The 1e−8 threshold affects the reference-count estimate. The actual normal solver does not discard every impulse below this threshold.

- [`physx/source/gpusolver/src/PxgSolverCore.cpp` L620–668](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgSolverCore.cpp#L620-L668) · PxgSolverCore::precomputeReferenceCount
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1102–1187](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1102-L1187) · markActiveSlab_rigidBodyTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L563–593](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L563-L593) · checkActiveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlock.cuh` L60–73](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlock.cuh#L60-L73) · countActiveSlabs
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L156–166](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L156-L166) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L196–207](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L196-L207) · solveContactBlockTGS

<a id="tgs-normal"></a>

### 51 · Solve one unilateral normal row

The solver adds just enough normal impulse to satisfy the current velocity target within the separation bias and impulse limits.

**Reads**  
n · a and b scaled levers · uA and uB · linear and scaled angular deltas · appliedForce

**Writes or changes**  
newForce · deltaF · updated angular velocities · accumulatedNormalImpulse

Let `D = ΔxA − ΔxB` and `UA, UB` be the accumulated scaled angular displacements. With the prepared gap g, `sep = max(minPen, g + n·D + a·UA − b·UB)`. Relative normal speed is `vn = n·(vA − vB) + a·uA − b·uB`. The linear term already includes changes from earlier rows.

For target speed t and elapsed substep time τ, `biasedErr = K⁻¹ × min(−maxPenBias, biasCoefficient × (sep − tτ))`. The header uses the larger of two signed penetration-bias clamps. For ordinary rows, `M = K⁻¹`. Compute `trial = biasedErr − (vn − t)M`, then `new = min(maxImpulse, old + max(trial, −old))`. The applied increment is `J = new − old`.

Each increment updates relative speed by `(invMassA + invMassB)J` and angular coordinates by `+J angDom0 a` and `−J angDom1 b`. After the normal loop, apply the sum of increments to the two linear velocities along ±n. Friction uses the sum of new normal impulses instead.

| Condition | Effect or alternative |
|---|---|
| `numNormalConstr == 0` | Skip the normal and friction loops. |
| `restitutionXdt < 0` | Recompute spring coefficients with the current K. With stored aₛ and `X = 1/(1 + aₛR)`, use `M = X aₛ m` and `biasCoefficient = restitutionXdt × X × R`. For acceleration springs `(R,m) = (1,K⁻¹)`. Otherwise `(R,m) = (K,1)`. |
| `trial < −old` or `old + max(trial,−old) > maxImpulse` | Remove at most the old compressive impulse or stop at the row cap. The row cannot pull the bodies together. |

**What to check**  
Positive separation can still generate load if closing is fast enough. For t = 0, zero old impulse and a positive ordinary gap, closing speed must exceed sep/h before a positive increment appears.

- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L181–222](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L181-L222) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L264–301](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L264-L301) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L347–358](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L347-L358) · computeCompliantContactCoefficientsTGS

<a id="tgs-trace-normal"></a>

### 52 · Read TRACE577 N at the normal update

The normal diagnostic captures the before and after impulse for a single row and the angular state immediately after applying its increment.

**Reads**  
TRACE577 N · numNormalConstr · numFrictionConstrTotal · elapsedTime

**Writes or changes**  
diagnostic row values · post-normal uA and uB

The separate diagnostic patch inserts the print between the angular update and the store to `c.appliedForce`. The first three fields after N are the zero-based row, normal count and total friction-row count. Then come elapsed time, effective inverse masses A and B, sep, normalVel, biasedErr, velMultiplier, targetVel, old and new impulses, the two scaled lever vectors and the two updated scaled angular velocities. `biasedErr` is already in impulse units.

The first S-v5 `dynamic_below` N row has two normals and four friction rows. Its effective inverse masses are about 37.73585 and 0.80645 kg⁻¹, consistent with the tip and plate. With sep ≈ 0.990 mm and 62.5 µs substeps, the row would need about 15.84 m/s of closure. The recorded 0.020 m/s closure leaves the impulse at zero.

| Condition | Effect or alternative |
|---|---|
| `threadIndex == 0` in the diagnostic patch | Print one N line per visited normal row in that descriptor lane. The same hook can run in both solver phases. |
| `newForce < appliedForce` | A negative increment reduces an earlier compressive estimate. Inspect the final accumulated impulse before interpreting force direction. |

**What to check**  
The pristine header has no diagnostic prints. The linked lab patch adds them. N has no frame, patch ID or normal vector. Check the recovered stream against row counts and elapsed time. A print can perturb rounding or scheduling, so use the matching uninstrumented run for the measured trajectory.

- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L264–296](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L264-L296) · solveContactBlockTGS · TRACE577 N insertion after line 292
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1750–1766](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1750-L1766) · solveWholeIslandTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1066–1078](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1066-L1078) · solveBlockPartitionTGSInternal

<a id="tgs-friction"></a>

### 53 · Solve paired friction rows and clamp their combined impulse

The solver computes two tangential candidates from the same incoming velocity and limits the resulting vector to the patch’s friction budget.

**Reads**  
accumulatedNormalImpulse · frictionNormals · anchor errors · tangent targets · static and dynamic coefficients

**Writes or changes**  
newAppliedForce0 and 1 · updated linear and angular velocities · broken

For tangent j use the same relative-speed projection as the normal row with tangent-specific levers. The updated error is `Ej = initialErrorj − targetj τ + tj·D + aj·UA − bj·UB`. Let `B` be the anchor bias rate and `Kj` the reference-scaled tangent response. The candidate is `cj = oldj − (vj + B Ej − targetj) × β/Kj` for positive Kj. Both candidates are formed before applying either.

With `N = Σ newForce` for this patch and `C = √(c0² + c1²)`, use the stored per-anchor coefficients. Clamp both components by the same ratio. Apply each change from its old value to velocities, then continue to the next anchor. The broken flag accumulates clamp events within this call.

| Condition | Effect or alternative |
|---|---|
| `numFrictionConstrTotal & ~1` is zero | Skip paired tangent solving. |
| `C > μstatic × N` | Use `min(μdynamic × N, C)/C` and mark the patch broken. Otherwise the ratio is one. |
| `numFrictionConstr < numFrictionConstrTotal` | Solve the remaining torsional row using angular speed only. Its static and dynamic bounds also include the torsional scale. |

**What to check**  
The friction limit depends on the current accumulated normal impulse. Four available tangent rows can still all apply zero when the normal support is zero.

- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L303–347](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L303-L347) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L363–414](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L363-L414) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L417–454](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L417-L454) · solveContactBlockTGS

<a id="tgs-trace-friction"></a>

### 54 · Read TRACE577 F after both tangent updates

Each F line records one anchor’s pair of tangent impulses and the resulting scaled angular velocities.

**Reads**  
TRACE577 F · deltaF0 and deltaF1 · newAppliedForce0 and 1

**Writes or changes**  
diagnostic tangent pair · post-friction uA and uB

The F hook goes after the second tangent’s angular update and before either stored impulse is written. The fields after F are the first tangent-row index, elapsed time, two signed increments, two new accumulated impulses, then the scaled angular velocities of A and B. Row starts 0 and 2 indicate two anchor pairs. The optional twist row has no such print.

For an individual tangent, recover the prior estimate as `old = new − delta`. Compare the angular state after the last N with the first F in the same verified patch and iteration to isolate the first pair’s angular effect. The second F includes the first pair’s changes. Convert each change with S before comparing with a physical angular velocity.

In the S-v5 capture there are 28,925 N and 28,925 F records. The host reports 445 REACTION records and `445 × (64 + 1) = 28,925`. That count is a consistency check for this single-pair probe. Multi-patch scenes can put other contacts in unprinted lanes.

| Condition | Effect or alternative |
|---|---|
| `threadIndex == 0` and the pair loop executes | Emit one line per pair with `i += 2`. |
| `numFrictionConstrTotal` is odd | The separate torsional update can still alter the final angular state after the last F line. |

**What to check**  
An F record omits the tangent basis, friction levers and clamp bit. Its scalar signs alone cannot determine a world torque. Do not sum accumulated impulses over all iterations.

- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L326–340](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L326-L340) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L392–414](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L392-L414) · solveContactBlockTGS · TRACE577 F insertion after line 410
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L417–454](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L417-L454) · solveContactBlockTGS

<a id="tgs-reconcile"></a>

### 55 · Average parallel outputs and solve static contacts

The GPU combines changes from dynamic partitions before applying the separate static-contact work.

**Reads**  
solverBodyReferences · solverEncodedReferenceCount · mRigidStaticContactCounts · mRigidStaticJointCounts

**Writes or changes**  
accumulatedBodyDeltaVOffset slots · static body outputs · reset reference bits

For each valid slab remap, subtract the common incoming linear and angular velocity from the slab output. Reduce these differences, divide by the active reference count, add the original velocity and clear the count bits. A body with one participating copy simply inherits that copy’s response.

The static kernel groups work by dynamic body. It loads the dynamic state, initializes the opposite side’s velocity and deltas to zero, then visits static joints before static contacts. The per-body static solve uses reference factors of one. The propagation kernel averages any separate static-slab outputs back into the body state.

| Condition | Effect or alternative |
|---|---|
| `mRemappedBodyIndex == 0xFFFFFFFF` | Ignore an unused dynamic slab slot. |
| `nbBlocksRequired` for static work is zero | Skip the static solve and its propagation. |
| `contactCount != 0 \|\| jointCount != 0` | Solve that body’s static work. The descriptor slot is obtained with `warpScanExclusive(batch.mask, threadIndexInWarp)`. |

**What to check**  
Static work reuses the rigid contact routine. In that path a trace tests the compacted descriptor index, which need not equal the hardware lane number.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L320–391](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L320-L391) · computeAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1411–1439](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1411-L1439) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1459–1502](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1459-L1502) · solveStaticBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1841–1869](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1841-L1869) · propagateStaticSolverBodyVelocitiesTGS

<a id="tgs-propagate"></a>

### 56 · Accumulate pose changes across position passes

A position pass advances the solver’s estimated body motion by h and propagates the updated state to each valid slab.

**Reads**  
current body velocities · sqrtInvInertia · stepDt · lockFlags

**Writes or changes**  
linear and angular motion deltas · deltaBody2World · slab velocity copies

Decode the packed state. For a dynamic body, compute physical `ω = Su` and apply the angular axis locks. Mask the linear velocity by its locks. Add `vh` to accumulated translation and `uh` to the scaled angular delta used by later constraint rows. The angular delta supplied to the row projection is different from a quaternion.

For nonzero ω, form the incremental quaternion from vector `ω sin(|ω|h/2)/|ω|` and scalar `cos(|ω|h/2)`. Left-multiply the current delta orientation and normalize it. Add the translation to `deltaBody2World.p`. The host advances `accumulatedDt` only after this pass. The next normal row therefore sees a changed sep even if the patch geometry is unchanged.

| Condition | Effect or alternative |
|---|---|
| `!isVelocityIteration` | Accumulate motion and update the transform. The velocity-only branch uses zero propagation time. |
| `w2 == 0` | Keep the previous delta orientation and still accumulate translation. |
| `remappedBodyIndex != 0xFFFFFFFF` | Scatter the current velocity and motion deltas to that slab slot. |

**What to check**  
Substeps update motion estimates and the accumulated pose. They do not call the convex selector again. A new narrowphase search and a new TGS pass are separate events.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L397–405](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L397-L405) · propagateAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L489–560](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L489-L560) · propagateAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L592–643](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L592-L643) · propagateAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1444–1471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1444-L1471) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel

<a id="tgs-conclude"></a>

### 57 · Snapshot motion and switch to velocity iterations

The solver saves position-pass motion, clamps negative separation out of the next normal solve and keeps the accumulated row impulses.

**Reads**  
delta velocities and displacements · contact and joint headers · context.mNumVelocityIterations

**Writes or changes**  
motionVelocityArray · minPen = 0 · isVelocityIteration = true · final solver velocities

The host launches `concludeBlocksTGS` for prepared batches. Its contact helper has a `#if 0` around the apparent bias-clearing code in this revision. The compiled contact helper leaves the row coefficients alone. Separately, `writeBackBodiesTGS` divides the accumulated linear and scaled angular displacements by H to obtain the motion velocities used by integration.

The velocity loop uses the same accumulated time, `minPen = 0` and friction enabled. The normal solver now takes `max(0, updatedGap)` before subtracting target travel. This suppresses the negative-gap term while retaining positive separation. These passes change solver velocities without advancing the stored pose. The last velocity can therefore differ from the average velocity that produced the frame displacement.

| Condition | Effect or alternative |
|---|---|
| `eCONTACT \|\| eARTICULATION_CONTACT` in `concludeBlocksTGS` | Route to the contact conclude helper. The other branch calls `conclude1DBlockTGS`. |
| `mNumVelocityIterations == 0` | Skip the velocity loop and write back after the motion snapshot. |
| `isVelocityIteration` | Use the partition path with no whole-island shortcut. Propagation skips positional integration. |

**What to check**  
The trace may show a nonzero final impulse with no remaining penetration bias. Inspect both `sep` and `targetVel` on the pass near H before treating it as residual penetration.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1474–1536](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1474-L1536) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L211–226](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L211-L226) · concludeBlocksTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L595–625](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L595-L625) · concludeContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L252–271](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L252-L271) · writeBackBodiesTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L269–285](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L269-L285) · solveContactBlockTGS
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1646–1672](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1646-L1672) · PxgTGSCudaSolverCore::solveContactMultiBlockParallel

<a id="tgs-writeback"></a>

### 58 · Publish impulses, update wake state and commit the pose

The final contact impulses and the integrated rigid states leave the solver through separate output buffers.

**Reads**  
row appliedForce · forceWritebackOffset · frictionPatchBlock · motionVelocityArray · deltaBody2World

**Writes or changes**  
forcewritebackBuffer · frictionPatches · thresholdStream · outBody2World · outSolverVelocity · PxgBodySim

`writeBackBlock` dispatches contact writeback after the velocity loop. Each valid normal slot receives its final accumulated impulse. The friction helper combines the two tangent scalars with their axes into a world impulse per anchor when its patch index is valid. A broken patch sets a flag for subsequent friction correlation. Threshold reporting uses a separate stream.

`doConstraintSolveGPU` schedules readback and final integration. `integrateCoreTGS` converts scaled angular velocity with S and applies locks. The sleep check uses the motion velocities, accumulated energy and wake counter. Stabilization can freeze pose updates. Otherwise the COM pose advances by the stored translation and the normalized product of delta and previous orientation. The launch stores solver velocities and pose in output arrays and in `PxgBodySim`.

| Condition | Effect or alternative |
|---|---|
| `forceWritebackOffset != 0xFFFFFFFF` | Write normal impulses in row order and accumulate their sum. An invalid offset skips these stores. |
| `forceThreshold && normalForce != 0` and either threshold is finite below `PX_MAX_REAL` | Append the ordered pair and smaller threshold to the threshold stream. |
| `wc == 0` after the wake update | Set the deactivation flag. Unless `eRETAIN_ACCELERATION_GPU` is set, clear external accelerations for the next step. |
| `!freeze` | Commit `deltaBody2World` to the body pose. A freeze skips this transform change. |

**What to check**  
Compare the final row impulses with the same body pair and reporting convention. Divide an impulse in N·s by H only for a step-average force. A sleeping stack can have no fresh reports while remaining supported.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L137–152](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L137-L152) · writebackBlocksTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L648–696](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L648-L696) · writeBackContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh` L20–46](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh#L20-L46) · writeBackContactBlockFriction
- [`physx/source/gpusolver/src/PxgContext.cpp` L558–582](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L558-L582) · PxgGpuContext::doConstraintSolveGPU
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L187–251](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L187-L251) · updateWakeCounter
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L354–408](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L354-L408) · integrateCoreTGS
- [`physx/source/gpusolver/src/CUDA/integrationTGS.cu` L78–114](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integrationTGS.cu#L78-L114) · integrateCoreParallelLaunchTGS

## Articulation

<a id="art-links"></a>

### 59 · Build a fixed base and two sliding fingers

The gripper has two joint coordinates, while the plate is a separate free rigid body.

**Reads**  
USD root_joint and link6–8 · Prismatic axes, joint frames and travel · Drive and mimic attributes

**Writes or changes**  
PxArticulationReducedCoordinate · Two limited X coordinates · Joint 7 force drive and joint 8 mimic relation

The scene fixes link6 to the world. Joint 7 connects it to link7, with `0 ≤ q7 ≤ 0.05 m`. Joint 8 connects the same base to link8, with `−0.05 m ≤ q8 ≤ 0`. Both joint frames rotate the local X axis into world −X in the initial pose. Positive `q7` opens the left finger and negative `q8` opens the right. The physical world directions follow the joint frames.

Joint 7 specifies a linear force drive with stiffness 400 N/m, damping 80 N·s/m and a 100 N limit. Joint 8 references joint 7 with gearing +1. Its USD mimic instance is called `rotZ`, but the loader selects `eX` for a prismatic joint. The gripper’s opening is approximately `q7 − q8` in this geometry.

| Condition | Effect or alternative |
|---|---|
| `desc.fixBase` is true | Set `eFIX_BASE`. The root stays fixed while the two finger coordinates can move. |
| `limitData.enabled` is true for a prismatic joint | Set `eX` to `eLIMITED` and install the bounds. Otherwise `eX` is free. |
| `driveData.enabled` is true | Install the drive and target on that axis. The mimic relation is created separately. |

**What to check**  
Inspect the printed AXIS rows for the single unlocked coordinate on each joint and the drive gains on link7. A name such as rotZ does not identify the runtime prismatic axis.

- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L2266–2281](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L2266-L2281) · eArticulation setup
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L889–929](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L889-L929) · createArticulationJoint
- [`ovphysx/ovruntime/source/omni.physx/plugins/internal/InternalMimicJoint.cpp` L22–34](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/internal/InternalMimicJoint.cpp#L22-L34) · getArticulationAxis

<a id="art-command"></a>

### 60 · Open, settle and command closure

The host places the plate after settling the open jaws, then asks only the driven finger to close.

**Reads**  
Loaded scene and joint handles · Prismatic joint coordinates · Initial plate transform and zero velocities

**Writes or changes**  
Initial q7 and q8 · Maximum joint speeds · Joint 7 target of zero

The first 4 ms step initializes the attached scene. The driver scans the six axis slots, selects a nonlocked axis for each finger, sets both speed limits to 0.1 m/s and writes the starting positions to +50 and −50 mm. It zeroes joint velocities, commands +50 mm on joint 7, refreshes link kinematics and waits five simulation steps.

The plate is then placed at `(0.007, 0, 0.25) m` with its local thickness axis rotated toward world −X. The driver clears its velocities and wakes it. `setDriveTarget(axis7, 0)` changes the drive goal. Neither finger is teleported shut. The closing loop then advances 500 steps at 4 ms.

| Condition | Effect or alternative |
|---|---|
| `getMotion(axis) != eLOCKED` | The scan remembers that axis. With multiple free axes the last one would win, so this selection is specific to this fixture. |
| The scene is already simulating or has the direct GPU API enabled | Check the API restrictions in the joint setter before assuming a host target was accepted. |
| `autowake && npScene` | Wake the articulation before forwarding the new target to the scene core. |

**What to check**  
Use JOINTS open as the measured starting pair. Frame 0 is the first step after closure was commanded. The initial attach and settling steps precede that clock.

- [`physx/source/physx/src/NpArticulationReducedCoordinate.cpp` L695–710](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpArticulationReducedCoordinate.cpp#L695-L710) · NpArticulationReducedCoordinate::updateKinematic
- [`physx/source/physx/src/NpArticulationJointReducedCoordinate.cpp` L365–385](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpArticulationJointReducedCoordinate.cpp#L365-L385) · NpArticulationJointReducedCoordinate::setDriveTarget

<a id="art-upload"></a>

### 61 · Carry the target into the GPU joint buffers

The requested target, actual position and actual joint speed occupy separate fields.

**Reads**  
Scene joint core and axis index · Dirty flags for positions, velocities and targets · Per-joint drive and limit parameters

**Writes or changes**  
Per-degree-of-freedom state · mDriveTargetPos and mDriveTargetVel · GPU joint motion data

`Sc::ArticulationJointCore::setTargetP` maps the public joint axis to a degree-of-freedom index and updates the low-level target. The GPU-side `jcalc` path fills articulation blocks and can refresh selected arrays. A target edit need not overwrite a joint’s measured position or speed.

Each articulation has link indices, and each joint has an offset and one or more active coordinates. The local axis enum, link index and packed coordinate index are different quantities. For joint 7, the target can already be zero while the physical opening is still close to 50 mm.

| Condition | Effect or alternative |
|---|---|
| `artiSim` is initialized and `dofId != 0xff` | Update its target entry and mark `eDIRTY_JOINT_TARGET_POS` for the articulation. |
| `eDIRTY_POSITIONS` or `eDIRTY_VELOCITIES` is set | Copy the corresponding measured state arrays into the GPU blocks. |
| `eDIRTY_JOINT_TARGET_POS` or `eDIRTY_JOINT_TARGET_VEL` is set | Refresh the corresponding target array independently. |

**What to check**  
Trace the joint offset and mapped axis from the scene core into the same articulation and lane on the GPU. A zero target alone says nothing about the instantaneous jaw gap.

- [`physx/source/simulationcontroller/src/ScArticulationJointCore.cpp` L63–91](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScArticulationJointCore.cpp#L63-L91) · Sc::ArticulationJointCore::setTargetP
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L677–700](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L677-L700) · jcalc · drive fields
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L725–751](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L725-L751) · jcalc · measured state
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L770–790](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L770-L790) · jcalc · target state

<a id="art-unconstrained"></a>

### 62 · Compute link motion before contact impulses

The GPU combines parent motion with each joint’s permitted motion and prepares the response to later impulses.

**Reads**  
Link topology and fixed-base flag · Joint velocities and speed limits · Mass, inertia, gravity and external forces

**Writes or changes**  
World motion axes · Unconstrained link velocities · Articulated inertia and impulse response data

The articulation core launches kernels for initial velocities, spatial inertia, the mass matrix and accelerations. The GPU rotates local joint motion axes into world space. It combines the inherited parent velocity with the contribution from each moving coordinate. The gripper has zero scene gravity, but its drive and contact constraints still matter.

The initial velocity preparation computes a common scale starting at 1. Each nonzero joint speed contributes `vMax / |q̇|` to a running minimum. A joint exceeding its speed bound can therefore scale the incoming speeds of other coordinates in the same articulation. The iterative solver also enforces speed limits later.

| Condition | Effect or alternative |
|---|---|
| Incoming joint speed is zero | Skip the division for that coordinate. |
| The minimum speed scale drops below 1 | Apply that common scale when forming link velocities and storing joint speeds. |
| `mIsTGS` is true | Prepare unconstrained motion now and defer internal constraint setup until the position iteration count is known. PGS sets up those constraints immediately. |

**What to check**  
Compare joint rates before velocity preparation and after constraint solving. The 0.1 m/s input is a joint-speed bound. It is not a cap on the free plate’s speed.

- [`physx/source/gpusolver/src/PxgContext.cpp` L1980–1990](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L1980-L1990) · PxgGpuContext::doArticulationGPU
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L412–465](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L412-L465) · PxgArticulationCore::computeUnconstrainedVelocities
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L957–994](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L957-L994) · computeUnconstrainedVelocitiesInternal1T · speed scale
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1045–1062](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1045-L1062) · computeUnconstrainedVelocitiesInternal1T · world motion

<a id="art-drive-row"></a>

### 63 · Turn drive gains into a joint impulse

The spring and damper use the response of the coupled links and the solver’s integration interval.

**Reads**  
Target and current position · Stiffness, damping and target speed · Joint response and TGS substep duration

**Writes or changes**  
Implicit drive coefficients · Drive impulse budget · Parent and child velocity responses

For TGS, the setup uses `h = frameDt / positionIterations`. If the island uses the requested 64 position iterations, a 4 ms step gives `h = 62.5 µs`. A linear joint row combines the motion axis with the two lever arms from the joint frames. The parent and child response vectors determine the scalar velocity change per unit impulse, `R`.

For the force drive with zero target speed, define `a = h(hk + d)` and `x = 1/(1 + aR)` for positive `R`. Here `k` is stiffness and `d` is damping. Before clamping, the TGS position-pass update simplifies to `λtrial = λold + x[h k (qtarget − qstart − Δq) − a q̇]`. The solver projects relative link motion to obtain `Δq` and `q̇`. With finite gains the target can remain unmet under load.

| Condition | Effect or alternative |
|---|---|
| The maximum force or effort is positive, and stiffness or damping is positive | Build the implicit coefficients. Otherwise zero the descriptor and impulse budget. |
| The drive type is `eACCELERATION` | Use the acceleration-drive coefficients with reciprocal response scaling. |
| `eDRIVE_LIMITS_ARE_FORCES` is set | Convert the force bound with the full frame duration. At 100 N and 4 ms this gives a 0.4 N·s drive budget before any separate effort treatment. |

**What to check**  
Read the island iteration count, drive type, response and active impulse limit. The 100 N drive setting does not bound the contact impulse on the plate.

- [`physx/source/gpusolver/src/PxgContext.cpp` L2012–2021](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L2012-L2021) · PxgGpuContext::doConstraintPrePrepGPU
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L99–109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L99-L109) · setupInternalConstraints · force scaling
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L252–288](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L252-L288) · setupInternalConstraints · linear response
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L300–321](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L300-L321) · setupInternalConstraints · implicit drive
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L77–110](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L77-L110) · computeImplicitDriveParamsForceDrive and computeImplicitDriveParamsAccelerationDrive
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L181–191](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L181-L191) · computeDriveImpulse

<a id="art-schedule"></a>

### 64 · Place contact and joint work in the same TGS iteration

The GPU scheduler can solve the internal joint rows before or after the dynamic finger–plate contacts.

**Reads**  
Island position and velocity iteration counts · Rigid and articulation partitions · eSOLVE_ARTICULATION_CONTACT_LAST

**Writes or changes**  
Ordered GPU launches · Pass-specific constraint flags · Accumulated substep time

The solver and articulation core use a shared solver stream. The GPU context synchronizes the articulation work before entering `solveContactMultiBlockParallel`. The solver iterates over contact partitions and articulation constraints within a physics step. It also repeats the choice of order in its velocity loop.

The ordinary single pass solves dynamic contact first, then propagates the resulting impulses, processes self constraints, tendons and mimic joints, solves friction, drives and position limits, applies speed limits and handles static constraints. The alternate order splits that work into two passes around dynamic contact. “Contact last” refers to the position of contact relative to internal drive work. Some articulation processing still follows the contact.

| Condition | Effect or alternative |
|---|---|
| `solveArticulationContactLast` is false | Call `solvePartitions`, then use `getSinglePassConfig` to propagate and solve the articulation. |
| `solveArticulationContactLast` is true | Run mimic and drive work in the first pass, solve dynamic partitions, then propagate, handle static constraints and apply speed limits in the second pass. |
| External forces are enabled every TGS iteration | Apply the articulation substep forces before the position-pass solve. |

**What to check**  
Capture the scene flag, pass config, partition index and iteration type. The gripper’s GPU and solver banner does not expose the order flag.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L107–109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L107-L109) · setSolverStream
- [`physx/source/gpusolver/src/PxgContext.cpp` L549–562](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L549-L562) · PxgGpuContext::doConstraintSolveGPU
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L995–1036](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L995-L1036) · ArticulationConstraintProcessingConfigGPU
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1329–1379](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1329-L1379) · solveContactMultiBlockParallel · position iteration
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1542–1583](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1542-L1583) · solveContactMultiBlockParallel · velocity iteration
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1514–1521](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1514-L1521) · eSOLVE_ARTICULATION_CONTACT_LAST

<a id="art-external"></a>

### 65 · Route finger–plate contact through the extended solver

A dynamic plate touching a finger link requires the articulation response for that link.

**Reads**  
Contact batch type and body indices · Link indices and remapped rigid-body slots · Contact points, normal and response vectors

**Writes or changes**  
Accumulated normal impulse · Velocity changes at both endpoints · Spatial impulse for each linked endpoint

Both jaws are links even though their base is fixed. For an articulation contact batch, the solver loads the two endpoint velocities and accumulated motions, then calls `solveExtContactBlockTGS`. The ordinary rigid pair uses a separate `solveContactBlockTGS` function. A trace placed only in that ordinary function can miss a gripper contact.

For a normal row, the extended solver combines the two scaled responses. It projects relative linear and angular motion into the row, adjusts separation for motion and target velocity, and computes a trial impulse from bias and relative normal speed. The accumulated impulse is bounded below by zero and above by the row maximum. Its increment scales the stored linear and angular response vectors. The angular effect depends on where the force acts and on the mobility of the linked body.

| Condition | Effect or alternative |
|---|---|
| `batch.constraintType == eARTICULATION_CONTACT` | Use the extended contact rows and the articulation response buffer. The other articulation batch branch handles one-dimensional constraints. |
| A rigid partition batch has `eCONTACT` | Use the ordinary rigid-body TGS kernel path. |
| `unitResponse <= 0` | Set the reciprocal response to zero. A positive response uses the reciprocal of response plus constraint force mixing. |

**What to check**  
Record the batch type, link ID, separation, projected velocity, response and impulse increment on this path. Ordinary two-body torque traces alone cannot establish the finger–plate branch.

- [`physx/source/gpusolver/src/PxgContext.cpp` L286–299](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L286-L299) · PxgCpuArtiConstraintPrePrepTask::runInternal
- [`physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu` L1008–1020](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintBlockPrePrep.cu#L1008-L1020) · mArticulationResponseIndex
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L889–903](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L889-L903) · artiSolveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1070–1078](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1070-L1078) · solveBlockPartitionTGSInternal
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L445–493](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L445-L493) · solveExtContactBlockTGS · normal row
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L494–518](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L494-L518) · solveExtContactBlockTGS · response update

<a id="art-cap"></a>

### 66 · Follow the velocity cap into the contact header

The API takes a positive correction speed. The stored value is negative. This sign explains the maximum operation in preparation and the minimum operation inside the row.

**Reads**  
plate maxDepenetrationVelocity · link maxDepenetrationVelocity · angular velocity W lane · solver body or articulation link

**Writes or changes**  
BodyCore.maxPenBias · initialAngVelXYZ_penBiasClamp.w · blockContactHeader.maxPenBias · upper bound on the row bias speed

The public setter checks the value and scene write state. It stores `−maxDepenVel`. The getter reverses the sign. The rigid body update packs that value in the W component alongside angular velocity. Pre-integration carries it through to the solver body data. The link route uses the link’s penetration clamp. The extended preparation gathers either kind of endpoint.

Preparation takes `max(−capA, −capB)`. With a 0.1 m/s plate and 3 m/s jaw, the header stores −0.1. The solve applies `min(−maxPenBias, biasCoefficient × sep)`. That limits the positive correction term to 0.1 m/s. Relative point speed, target velocity, effective response and the impulse cap are separate terms. This is neither a cap on plate speed nor a geometric correction.

At the original frame 135, all three CAP settings report −10.99143 mm. The scale of the kick changes markedly. A change to the bias ceiling acts downstream of the manifold that supplied the gap.

| Condition | Effect or alternative |
|---|---|
| Setter argument nonpositive or write forbidden | The API contains rejection checks. The lab host only calls the setter for positive requests, between steps. |
| Endpoint is a link | Read the articulation link data. For the free plate use the rigid solver body. Check kinematic and world handling for other fixtures. |
| Both caps finite and positive | The smaller public limit supplies the bound. Changing only the larger one can leave the header unchanged. |
| Contact impulse limit active | Clamp the accumulated impulse separately in impulse units. LIMIT reports the two public settings independently. |

**What to check**  
Trace the signed value at the setter, each endpoint, the header and the row. Compare the first gap before comparing velocities. The header values here follow from source and public readback. The extended device values have not been printed.

- [`physx/source/physx/src/NpRigidBodyTemplate.h` L830–847](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidBodyTemplate.h#L830-L847) · Public setter and getter
- [`physx/source/simulationcontroller/include/ScBodyCore.h` L61–68](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/include/ScBodyCore.h#L61-L68) · Store signed bias
- [`physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp` L766–781](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgBodySimManager.cpp#L766-L781) · Pack updated rigid body
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L2352–2365](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L2352-L2365) · Pack angular velocity and clamp
- [`physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp` L1461–1471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusimulationcontroller/src/PxgSimulationController.cpp#L1461-L1471) · Copy the articulation link bias
- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L300–328](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L300-L328) · Preserve W through pre-integration
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L37–104](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L37-L104) · Read link and rigid endpoint clamps
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L632–643](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L632-L643) · Combine signed limits
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L674–685](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L674-L685) · Write extended contact header
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L485–499](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L485-L499) · Limit the correction term
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L794–800](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L794-L800) · Rigid-pair equivalent

<a id="art-normal"></a>

### 67 · Compute the finger–plate normal increment

A separating point can still receive a push if the corrected velocity target exceeds the relative point velocity. Follow the current accumulated impulse across passes.

**Reads**  
point · normal · rest distance · relative linear and angular response · elapsed time · minPen · targetVel · CFM · compliance · cap · appliedForce from earlier passes

**Writes or changes**  
prepared response vectors · newForce and signed increment · endpoint linear and angular velocity · imp0 and imp1 · normal sum available to friction

For each point, preparation projects angular velocity at the lever arms and adds the linear terms to form `vrel`. It computes each endpoint’s response to a unit impulse. The signed gap starts at separation minus rest distance. For ordinary material a positive gap gets `−1/h` and an overlapping point gets `−β/h`, where h is the position substep. Compliance and bounce have their own branches. The row starts with zero accumulated impulse.

During an extended solve, weight the two responses by the active reference factors. With positive total response R, the reciprocal is `1/(R + cfm)`. Add accumulated motion projected onto the contact row and subtract target velocity times elapsed time. Apply the current minimum penetration bound to obtain the effective separation. Set `b = min(−maxPenBias, biasCoefficient × sep)`. The trial change is `b × recipResponse − (normalVel − targetVel) × velMultiplier`.

The new accumulated value is `min(maxImpulse, old + max(trial, −old))`. Only `new − old` changes the two endpoint velocities and spatial impulse accumulators. A later pass can remove an earlier increment. Position passes can already have contributed motion. A final zero reported impulse therefore leaves open what happened inside the step.

RATE at seed 139 has a deepest pre-step point separating near 2.09 m/s. At the default 3 m/s cap the first printed normal impulse magnitude is 0.27645 N·s. It falls to zero at 2.2, 2.0 and 0.1. The first COM travel at 2.2 is 2.175365 mm versus 2.129339 mm at 2.0 and 0.1. That difference is compatible with different within-step motion. The host samples cannot establish the pass that produced it.

| Condition | Effect or alternative |
|---|---|
| Combined response ≤ 0 | Set the reciprocal to zero. Otherwise include the constraint force mixing term cfm in the denominator. |
| Restitution negative | Prepare compliant coefficients and update the velocity multiplier through the compliant branch. |
| Eligible positive restitution and closing speed | Apply the bounce target only if all speed and gap tests pass. Check the separate kinematic adjustments. |
| Trial would make total impulse negative | Remove at most the previously applied value. Positive changes also stop at maxImpulse. |
| Final normal impulse is zero but poses differ | Inspect position and velocity passes separately. Compare integrated motion, both slider states, other contact rows and friction. |

**What to check**  
The next decisive measurement would pair the row ID and phase with old, trial, new, normalVel, bias, minPen and the integrated displacement. The rigid TRACE577 print is in another function.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L716–780](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L716-L780) · Load contact and build unit responses
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L785–831](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L785-L831) · Compliance, bias, restitution and caps
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L831–847](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L831-L847) · Save response vectors and normal floor
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L398–445](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L398-L445) · Extended block and input velocities
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L446–480](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L446-L480) · Scaled response and compliance
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L481–520](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L481-L520) · Trial, unilateral update and endpoint writes

<a id="art-friction"></a>

### 68 · Apply tangential impulses to the linked pair

The extended solver uses paired tangent rows, stored response vectors and a friction limit derived from the patch’s normal support.

**Reads**  
anchor count and tangent directions · static and dynamic coefficients · normal impulse sum and floor · target velocities · accumulated motion · optional torsional scale

**Writes or changes**  
two accumulated tangent impulses · linear and angular velocity changes · link spatial impulse changes · broken flag for the patch

Preparation builds a floor equal to one quarter of the mean estimated normal impulse across the contact rows in the patch. Two anchors halve the coefficients for each anchor. In the extended solve the normal sum is raised to at least the stored floor. Multiplying by the prepared friction coefficients gives the static and dynamic limits.

For each pair, project the relative motion and angular displacement on each tangent. Subtract target travel and include the initial error. The two trial accumulated values include the velocity error and the bias. Compare the Euclidean length of the pair with the static bound. Outside it, scale the vector to the lesser of its length and the dynamic limit. Each change acts through both stored endpoint responses and feeds the spatial impulse accumulators.

A single anchor with a nonzero torsional setting can add a separate angular row. The torsional branch uses a scaled limit and applies the angular response. The header receives the combined broken flag. Normal CONTACT rows alone do not expose the tangential or torsional history.

| Condition | Effect or alternative |
|---|---|
| No paired friction rows | Check the outer count and preparation flags before interpreting the skipped section. |
| Length at or below the static bound | Keep both trial values. Strictly above the bound rescales both components together and sets the broken flag. |
| One anchor and torsional settings enabled | Check the extra angular row and distance scale. Verify that the kernel enters its enclosing friction block. |
| Printed normal sum zero | Check the stored floor, row timing and available report channels before inferring zero tangential interaction. |

**What to check**  
For load and release, log both tangent values and the broken flag with the corresponding normal rows. Match the pair header and the patch before interpreting slip.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L646–662](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L646-L662) · Anchor and torsional gates
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L843–861](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L843-L861) · Normal floor and coefficient scaling
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L1037–1047](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L1037-L1047) · Torsional scale
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L514–548](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L514-L548) · Normal sum, floor and tangent limits
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L549–606](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L549-L606) · Tangent trial and combined clamp
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L607–632](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L607-L632) · Apply increments and store impulses
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L634–688](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L634-L688) · Torsion, broken flag and velocity output

<a id="art-propagate"></a>

### 69 · Return the link impulse to the whole mechanism

The rigid endpoint receives updated velocity data while the link endpoint queues a spatial impulse for propagation.

**Reads**  
Updated endpoint velocities · Spatial impulses from the extended row · Articulation, link and slab indices

**Writes or changes**  
Rigid solver velocity pool · Deferred link impulses and dirty flags · Updated link and joint motion

The endpoint test is independent on each side. The solver writes the ordinary rigid endpoint into `solverBodyVelPool`. For a link, it stores the impulse in `articulationDeferredZ` at a location determined by the articulation, link and work slab. The slab tracks which link changed. The articulation is marked as having impulses and dirty velocities.

Partition processing can average and propagate contributions before another partition consumes the updated motion. The articulation pass also handles remaining impulses at the boundary between contact and internal constraints. Treating a finger as a freely translating mass here would discard the restrictions imposed by its parent and prismatic axis.

| Condition | Effect or alternative |
|---|---|
| `igNodeIndexA.isArticulation()` or its B equivalent | Write the deferred impulse and mark the affected link. The two endpoints can appear in either order. |
| An articulation partition has work, or the special first-partition condition holds | Invoke `averageDeltaV` on the solver stream. |
| The pass requests propagation and self constraints | Launch the appropriate articulation propagation kernel before the remaining enabled internal work. |

**What to check**  
Track the same articulation and link through the partition and the following propagation pass. A per-contact impulse is not the final speed of a finger.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L906–934](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L906-L934) · artiSolveBlockPartitionTGSInternal · endpoint A
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L936–958](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L936-L958) · artiSolveBlockPartitionTGSInternal · endpoint B
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1151–1167](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1151-L1167) · PxgTGSCudaSolverCore::solvePartitions
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L625–656](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L625-L656) · propagateRigidBodyImpulsesAndSolveInternalConstraints
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L834–876](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L834-L876) · PxgArticulationCore::averageDeltaV

<a id="art-mimic"></a>

### 70 · Couple the two sliders with a mimic constraint

The follower and reference receive related joint impulses based on the combined response of both links.

**Reads**  
Follower and reference coordinates and rates · Gearing, offset, natural frequency and damping ratio · Self and cross responses

**Writes or changes**  
Mimic residual and effective response · Two generalized impulses · Updated joint and link motion

The loader resolves the follower and reference within the same articulation, accounting for any joint whose body order reverses the parent relationship. For this USD setup the follower is joint 8 and its reference is joint 7. In their joint coordinates the residual is `C = q8 + G q7 + offset`. With gearing +1 and zero offset, `q8 + q7` measures mismatch, whereas `q7 − q8` measures opening.

Let A denote the follower and B the reference. The response is `r = rAA + G(rAB + rBA) + G² rBB`. A cross term measures how an impulse at one coordinate changes speed at the other. The solver samples both current speeds, computes `λ = −(q̇A + G q̇B + ERP C / h)/(r + CFM)` and applies `λ` to A and `G λ` to B. ERP sets the position correction fraction and CFM adds compliance to the denominator.

| Condition | Effect or alternative |
|---|---|
| The links do not belong to the same articulation | The nested creation path cannot install this mimic pair. |
| Frequency or damping ratio is nonpositive | Use the hard constraint parameters with zero CFM. A velocity iteration also sets ERP to zero. |
| Both compliance parameters are positive during a position iteration | Derive the spring and damping coefficients from the supplied natural frequency, damping ratio and response. |

**What to check**  
Log the mapped axes, effective gearing, offset and `q8 + q7` at each iteration. The two written coordinates remain separate. The mimic constraint is solved iteratively and does not simply assign one position from the other.

- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L6655–6674](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L6655-L6674) · PhysXUsdPhysicsInterface::createMimicJoint
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L6695–6709](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L6695-L6709) · Mimic sign conversion
- [`ovphysx/ovruntime/source/omni.physx/plugins/internal/InternalMimicJoint.cpp` L111–125](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/internal/InternalMimicJoint.cpp#L111-L125) · InternalMimicJoint · target and reference
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L612–636](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L612-L636) · setupInternalMimicJointConstraints
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L621–625](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L621-L625) · computeRecipMimicJointEffectiveInertia
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L669–676](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L669-L676) · computeMimicJointImpulses · hard branch
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L724–744](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L724-L744) · computeMimicJointImpulses · compliance and impulses
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L2571–2614](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L2571-L2614) · solveInternalMimicJointConstraints

<a id="art-limits"></a>

### 71 · Clamp drive effort, joint travel and joint speed

Each active joint row can receive separate increments from friction, the actuator, travel stops and the speed bound.

**Reads**  
Projected joint rate and accumulated displacement · Drive impulse, external effort and friction parameters · Travel bounds and maximum joint speed

**Writes or changes**  
Updated drive and stop accumulators · Parent and child spatial impulse changes · Limited relative motion

A linear joint uses metres and metres per second. An angular joint uses radians and radians per second. A one-axis angular drive uses the difference between target and current angle. For a multi-axis angular drive the kernel builds a target quaternion from the requested axes, chooses the nearer quaternion sign and takes the vector part of the orientation error. No such angular drive is required for these two sliders.

A limited coordinate stores signed distances `q − lower` and `upper − q`. The solver adjusts them for motion so far and predicts another `h q̇` of travel. A negative distance signals a crossing. A stop can oppose the motion, and an impulse accumulated on an earlier iteration can be reduced to avoid overshoot. Speed limits are handled separately by projecting back toward `clamp(q̇, −vMax, vMax)`.

| Condition | Effect or alternative |
|---|---|
| `maxImpulse > 0` in the actuator branch | Use `clampDriveImpulse` with the external joint impulse and speed-dependent limits. Otherwise clamp the accumulated drive impulse to its symmetric bound. On TGS velocity passes the trial uses the applied impulse. |
| `motion == eLIMITED` | Call `computeLimitImpulse` for low and high travel. A free axis skips position limits, and a locked axis skips the moving-coordinate row. |
| Speed exceeds the cap in the configured limit pass | Convert the correction into a joint impulse using reciprocal response. The after-static path recomputes the relative velocity including parent motion. |

**What to check**  
Compare the individual impulse increments. A stopped finger might be balancing contact or its own travel limit. A near-zero final speed cannot distinguish those cases.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L140–166](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L140-L166) · setupInternalConstraints · angular motion
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L182–207](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L182-L207) · Angular drive error
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L293–298](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L293-L298) · Travel errors
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1651–1685](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1651-L1685) · artiSolveInternalConstraints1T · row inputs
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1709–1743](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1709-L1743) · Actuator and symmetric clamps
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L364–401](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L364-L401) · computeLimitImpulse · predicted crossing
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L425–463](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L425-L463) · computeLimitImpulse · upper stop and pullback
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1755–1787](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1755-L1787) · Position and pre-static speed limits
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1799–1809](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1799-L1809) · Static constraint order
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1845–1861](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1845-L1861) · Post-static speed limit

<a id="art-integrate"></a>

### 72 · Advance link poses through the joint tree

Each TGS position iteration updates joint coordinates and reconstructs the links from their parent transforms.

**Reads**  
Current joint speeds · Deferred articulation impulses and dirty state · Substep duration, joint frames and parent pose

**Writes or changes**  
Joint positions · Accumulated link poses · Rotation and motion increments for the next row solve

At the end of a position iteration the solver calls `stepArticulation(stepDt)` and increments its accumulated time. The GPU resolves outstanding velocity work before advancing the tree. A fixed base skips root integration. The children still move.

For a prismatic link, `q ← q + h q̇`. The motion axis multiplied by `q` supplies the translation in the joint construction. The parent pose and the two anchor offsets determine the child transform. A revolute link instead composes a rotation around the joint axis. The kernel tracks the rotation relative to the pre-step transform and accumulates `velocity × h` separately for subsequent constraint calculations. Reconstructing that motion by subtracting printed poses need not give the same least significant bits.

| Condition | Effect or alternative |
|---|---|
| `mStateDirty` includes `eHAS_IMPULSES` | Average and propagate remaining link impulses. Flush the resulting velocities and clear the dirty state. |
| `eFIX_BASE` is clear | Integrate the root as well. The fixed-base branch leaves its root pose in place. |
| The joint is `ePRISMATIC` | Update the coordinate and translate along the local motion axis. The bounded revolute case instead wraps the angle and composes a joint quaternion. |

**What to check**  
Compare the same link’s pose and motion increment before and after one position iteration. Sampling only once every 4 ms combines many possible substeps.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1468–1471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1468-L1471) · solveContactMultiBlockParallel · position loop
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3927–3948](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3927-L3948) · stepArticulation1TTGS · flush and root
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2551–2586](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2551-L2586) · propagateLink · prismatic and revolute
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2650–2660](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2650-L2660) · propagateLink · child transform
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3973–4004](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3973-L4004) · stepArticulation1TTGS · accumulated motion

<a id="art-readback"></a>

### 73 · Separate the final joint state from the contact report

The post-solve transfer makes the new joint coordinates available to the host, while the contact report describes constraints encountered during the step.

**Reads**  
Integrated link state and corrected joint velocities · GPU output and sleep buffers · Contact event and point arrays

**Writes or changes**  
Host joint positions, velocities and accelerations · Plate pose, speed and per-step contact counts · STATE, CONTACT and SUMMARY records

The GPU writes the packed joint positions and velocities back to the articulation. The acceleration includes the change from unconstrained speed divided by the frame duration. For TGS, `updateBodies` receives `integrate = false` because the position passes have already integrated the tree. The readback path copies link and joint state into the scene’s articulation data.

After the synchronous step, the lab driver reads the plate state and contact report, then retrieves `q7` and `q8` for the STATE record. For diagnostic output it transforms a reported world contact into the plate’s local coordinates using the pose just read. If a large impulse has moved the plate, that local coordinate can differ from the one that generated the contact. Preserve the previous state when reconstructing the gap.

| Condition | Effect or alternative |
|---|---|
| The direct GPU API is disabled or OmniPVD requests readback | Schedule the articulation state transfer to the host. Otherwise this ordinary transfer can be skipped. |
| An articulation is deactivated for sleep | The host-side task zeros the returned link and joint velocities. |
| A frame has no reported contact points | Exclude the driver’s default separation sentinel from geometric interpretation. Detailed CONTACT rows are printed only through twelve frames after first contact. |

**What to check**  
Align step numbers before comparing joint positions, contact separations and plate velocity. A first contact and a first nonzero response can occur on different frames. Neither one identifies which internal row generated the impulse.

- [`physx/source/gpusolver/src/PxgContext.cpp` L578–590](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L578-L590) · PxgGpuContext::doConstraintSolveGPU · integration and readback
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3020–3035](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3020-L3035) · updateBodiesInternal · joint output
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3868–3886](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3868-L3886) · dmaBackArticulationDataLaunch
- [`physx/source/gpusolver/src/PxgContext.cpp` L750–771](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L750-L771) · PxgPostSolveArticulationTask::runInternal · sleep
- [`physx/source/gpusolver/src/PxgContext.cpp` L777–805](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L777-L805) · PxgPostSolveArticulationTask::runInternal · link and joint state
- [`physx/source/physx/src/NpArticulationJointReducedCoordinate.cpp` L542–548](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpArticulationJointReducedCoordinate.cpp#L542-L548) · NpArticulationJointReducedCoordinate::getJointPosition

## Readback

<a id="out-pose"></a>

### 74 · Map GPU body state back to the actor

PhysX transfers pose, velocity and sleep state separately from contact reports.

**Reads**  
GPU solver outputs · Island node indices · Body-to-actor transform

**Writes or changes**  
Previous and current body poses · Linear and angular velocity · Wake counter and sleeping flags

The ordinary readback path uses an island node index to find each rigid body. The post-solve worker preserves the previous transform, copies the new centre-of-mass pose and unpacks linear and angular velocity from separate ranges in the output array. It replaces the sleeping bits while preserving unrelated body flags.

`getGlobalPose()` returns the actor frame. Its fast path computes `bodyToWorld × inverse(bodyToActor)`. To reconstruct a contact arm, first locate the world centre of mass with `actorToWorld × bodyToActor`. A point relative to the actor origin is generally a different vector.

| Condition | Effect or alternative |
|---|---|
| Direct GPU access suppresses ordinary readback | Check the separate OmniPVD readback switches before relying on host buffers. |
| The body goes to sleep | Inspect the sleeping flags and wake counter. A sleeping pair can remain supported without fresh touch-persist reports. |

**What to check**  
Compare body and actor transforms in the same frame. A change in the local centre of mass can alter the world actor coordinates returned to the driver.

- [`physx/source/gpusolver/src/PxgContext.cpp` L558–590](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L558-L590) · PxgGpuContext::doConstraintSolveGPU
- [`physx/source/gpusolver/src/PxgContext.cpp` L612–648](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L612-L648) · PxgPostSolveWorkerTask::runInternal
- [`physx/source/physx/src/NpRigidDynamic.h` L39–51](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.h#L39-L51) · NpRigidDynamic::getGlobalPoseFast
- [`physx/include/PxFiltering.h` L66–79](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxFiltering.h#L66-L79) · eNOTIFY_TOUCH_PERSISTS

<a id="out-fetch"></a>

### 75 · Finish the step and dispatch contact callbacks

After integration, the scene completes any enabled extra passes before the normal fetch path dispatches queued contacts.

**Reads**  
Scene CCD flag · Completion event · Queued contact pair headers

**Writes or changes**  
Contact callbacks · Scene query synchronization · Wake and sleep notifications

The original gripper requests discrete collision detection with continuous collision detection (CCD) disabled. The simulation task graph checks the runtime scene flag after integration. Without CCD it continues to optional body acceleration work or finalization. A negative separation in this fixture is not by itself evidence of a swept collision.

In the ordinary fetch path, `checkResultsInternal` waits or polls for completion. `fetchResultsPreContactCallbacks` runs first. The scene then dispatches queued pair headers to `onContact`. The post-contact stage synchronizes scene queries, sends wake and sleep events and performs report cleanup.

| Condition | Effect or alternative |
|---|---|
| `mPublicFlags & eENABLE_CCD` | Insert the multipass CCD task after integration. With the flag clear, skip that task. |
| Omni has no valid task context | Simulate and call `fetchResults(true)`. The task-aware route suspends for the completion task, then calls `fetchResults(false)`. |
| A nonblocking check finds incomplete work | Return before dispatching the queued callbacks. |

**What to check**  
Trace the runtime scene flags and completion event. The order of a host callback tells you when a result became visible, not the exact solver iteration that generated it.

- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1429–1436](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1429-L1436) · Scene flag configuration
- [`physx/source/simulationcontroller/src/ScPipeline.cpp` L1379–1404](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScPipeline.cpp#L1379-L1404) · After-integration task chain
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L1254–1269](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L1254-L1269) · Simulation and fetch
- [`physx/source/physx/src/NpSceneFetchResults.cpp` L484–523](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpSceneFetchResults.cpp#L484-L523) · NpScene::fetchResults
- [`physx/source/simulationcontroller/src/ScScene.cpp` L1969–1998](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/simulationcontroller/src/ScScene.cpp#L1969-L1998) · Sc::Scene::fireQueuedContactCallbacks
- [`physx/source/physx/src/NpSceneFetchResults.cpp` L121–144](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpSceneFetchResults.cpp#L121-L144) · NpScene::fetchResultsPostContactCallbacks

<a id="out-reporting"></a>

### 76 · Check whether the pair can produce a report

Pair flags request contact data, then the Omni callback applies its own reporting threshold.

**Reads**  
Actor registration and targets · Pair flags and event type · Normal impulse scalars and step duration

**Writes or changes**  
Touch notification flags · Force estimate for the threshold check · Accepted pairs or skipped events

The registration check works in either actor order. A registered actor can select a specific partner or accept any partner. At pair creation, the callback requests found, lost, persists and contact points for matching pairs. These flags govern what can be reported even when the underlying collision solver has run.

For a non-kinematic report with contact points, `onContact` adds the available scalar normal impulses across the actor pair and divides by `mStepSize`. The result is compared with the reporting threshold of either registered actor. In SI units it is a step-average scalar force estimate in newtons. It is not a vector sum and contains no tangential impulse. With a zero threshold even a zero sum can pass.

| Condition | Effect or alternative |
|---|---|
| `disableContactProcessing` is set or an actor has been removed | Exit the callback. Removed shapes have their own notification path. |
| Both endpoints are static or kinematic | The filter requests discrete detection without solving for this registered pair. The callback skips the dynamic threshold check. |
| There are points and neither registered threshold accepts the pair | Skip this report. A zero-point event can bypass that test. |

**What to check**  
If a report is empty, inspect registration, pair flags, sleeping state, threshold and event type before concluding that the solver saw no constraint.

- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L158–181](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L158-L181) · OmniFilterCallback::pairFound
- [`ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.h` L170–178](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.h#L170-L178) · ContactReport::checkPair and checkThreshold
- [`ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.h` L273–296](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.h#L273-L296) · Pair matching and threshold comparison
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L294–328](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L294-L328) · OmniContactReportCallback::onContact · accumulated impulses
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L330–346](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L330-L346) · Kinematic and threshold branches

<a id="out-extract"></a>

### 77 · Separate normal impulses from friction anchors

The point extractor reconstructs a world vector from one normal impulse scalar, while friction has a separate anchor stream.

**Reads**  
Contact patches and points · Pair flags and normal impulse buffer · Friction patches

**Writes or changes**  
PxContactPairPoint records · PxContactPairFrictionAnchor records

`PxContactPair::extractContacts` walks patches and then contacts. Each output contains a world position, signed separation, world normal and two internal face indices. The documented normal points from the second shape toward the first. A negative reported separation denotes penetration in the contact model. It is not an independent measurement of the actual hull overlap.

For a reported point the code computes `Jpoint = λn n`, where the multiplication is scalar scaling of the unit normal. The result has units N·s in these scenes. Friction writeback combines tangent components at an anchor. `extractFrictionAnchors` reads that anchor’s own position and impulse separately. There is no general one-to-one correspondence between anchors and normal points.

| Condition | Effect or alternative |
|---|---|
| `eINTERNAL_HAS_IMPULSES` is absent | Write a zero point impulse. The output alone cannot distinguish an unavailable impulse from a solved zero. |
| `eINTERNAL_CONTACTS_ARE_FLIPPED` is set | Swap the internal face-index assignments during extraction. Check pair order before assigning a sign to the force on either body. |
| Contact and friction patch streams exist | Extract the friction anchors independently of the point records. |

**What to check**  
Test whether the printed impulse is parallel to the reported normal. That checks the extraction convention, not whether the full contact force has zero friction.

- [`physx/include/PxSimulationEventCallback.h` L435–461](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxSimulationEventCallback.h#L435-L461) · PxContactPairPoint
- [`physx/include/PxSimulationEventCallback.h` L629–677](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxSimulationEventCallback.h#L629-L677) · PxContactPair::extractContacts
- [`physx/include/PxSimulationEventCallback.h` L680–704](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxSimulationEventCallback.h#L680-L704) · PxContactPair::extractFrictionAnchors
- [`physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh` L20–46](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh#L20-L46) · writeBackContactBlockFriction
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L359–371](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L359-L371) · OmniContactReportCallback::onContact · friction anchors

<a id="out-batch"></a>

### 78 · Assemble event headers and two independent ranges

Omni stores each pair’s identities alongside separate slices of the contact-point and friction-anchor arrays.

**Reads**  
Touch flags and actor identities · Extracted points and anchors · Face indices and material lookup

**Writes or changes**  
Event headers · ContactData vector · FrictionAnchor vector

The callback selects found, lost or persists from the event bits. It passes the pair and any anchors to `reportContact`. Where point streams are available it extracts contacts, resolves the two face and material identifiers and forwards the point position, normal, impulse and separation.

The batch header stores the starting offsets and counts for both arrays. A consumer associates points with an actor pair by iterating `contactDataOffset` through `contactDataOffset + numContactData` with the upper endpoint excluded. Anchor data have their own offsets and counts. Header count, contact count and anchor count can all differ.

| Condition | Effect or alternative |
|---|---|
| The touch event is lost | Keep the event identity even if there are no new contact points. |
| `contactCount` is nonzero and both contact streams exist | Extract the points and resolve their face and material fields before appending them. |
| The report uses buffered data | Retain the point in the current report data. The batch path collects records for later access. |

**What to check**  
Check each range against its own array size. A flat list of positions without event headers cannot tell you which body was first in each pair.

- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp` L373–401](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXScene.cpp#L373-L401) · OmniContactReportCallback::onContact · event and point forwarding
- [`ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.cpp` L439–454](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.cpp#L439-L454) · ContactReport::reportContact · header offsets
- [`ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.cpp` L555–579](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/ContactReport.cpp#L555-L579) · ContactReport::reportContactPoint
- [`ovphysx/include/ovphysx/ovphysx_types.h` L1572–1595](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/include/ovphysx/ovphysx_types.h#L1572-L1595) · ovphysx_contact_event_header_t

<a id="out-api"></a>

### 79 · Read the current report through the C API

The C entry point waits for pending work and returns borrowed views of the current Omni buffers.

**Reads**  
Attached instance handle · Header and point output pointers · Optional friction output pointers

**Writes or changes**  
Header pointer and count · Point pointer and count · Optional anchor pointer and count

The full-report operation is named `getFullContactReport` in this runtime interface. The interface table binds it to `physxFullGetContactReport`. That implementation looks up scene 0, obtains the three vectors and returns their data pointers and counts. The C wrapper `ovphysx_get_contact_report` reinterprets the layout-checked records. It does not run collision detection again.

The views are read-only. Copy anything needed for comparison before advancing or tearing down the simulation. The wrapper obtains the anchor data internally even when the caller omits those output pointers.

| Condition | Effect or alternative |
|---|---|
| The required header or point outputs are null | Return an invalid-argument error. Both friction outputs are optional. |
| The stage is detached or the simulation interface is unavailable | Return an error after clearing the output slots. |
| The underlying scene or its header vector is absent | The runtime returns zero headers. Check the returned counts before indexing. |

**What to check**  
Check the return status separately from the number of reports. An error and a successful step with no reported pairs have different meanings.

- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysX.cpp` L2646–2652](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysX.cpp#L2646-L2652) · getFullContactReport interface binding
- [`ovphysx/ovruntime/source/omni.physx/plugins/PhysXSimulationCallbacks.cpp` L137–167](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/PhysXSimulationCallbacks.cpp#L137-L167) · physxFullGetContactReport
- [`ovphysx/src/ovphysx/ovphysxContactReport.cpp` L34–55](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysxContactReport.cpp#L34-L55) · Contact record layout checks
- [`ovphysx/src/ovphysx/ovphysxContactReport.cpp` L57–88](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysxContactReport.cpp#L57-L88) · ovphysx_get_contact_report · wait and validation
- [`ovphysx/src/ovphysx/ovphysxContactReport.cpp` L90–109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/src/ovphysx/ovphysxContactReport.cpp#L90-L109) · ovphysx_get_contact_report · views
- [`ovphysx/include/ovphysx/ovphysx.h` L2947–2962](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/include/ovphysx/ovphysx.h#L2947-L2962) · Report ownership and lifetime

<a id="out-driver"></a>

### 80 · Interpret REACTION, CONTACT and STATE together

The torque probe prints the point’s world normal impulse, while its signed input torque acts about a separate tangent axis.

**Reads**  
Post-step body poses and velocities · Per-point contact records · Commanded axis, lever and force

**Writes or changes**  
REACTION rows per reported point · Plate STATE and body BITS · Early CONTACT samples and SUMMARY

For frames 12–36 the torque probe applies `−0.053 a` N and `−0.053 lever t` N·m to the tip, with `a = (0.8, 0.6, 0)` and `t = (−0.6, 0.8, 0)` in world coordinates. After each step it prints one REACTION row per point in the order frame, world position XYZ in metres, normal XYZ, `point.impulse` XYZ in N·s and separation in metres. It passes null for both friction outputs. The row contains neither the anchor impulse nor a torque measurement.

To estimate the reported normal contribution to angular impulse about a body’s centre, use `t · ((p − c) × Jbody)` in N·m·s, accounting for actor order, contact time and world centre `c`. Divide by the step duration for an average torque. A full balance also needs friction anchors and external inputs. The printed STATE angular speed is a magnitude. For signed rotation use the body’s BITS angular velocity projected on `t`.

| Condition | Effect or alternative |
|---|---|
| `np == 0` | The driver leaves the minimum separation sentinel at 1 m. Do not interpret it as an observed gap. |
| The frame is within the first thirteen contact-window steps | CONTACT includes a position transformed by the current plate pose. Its normal and impulse stay in world coordinates. REACTION continues outside that window. |
| The gripper driver is used instead | Its STATE `q` contains joint 7 and 8 positions. The torque driver writes two components of the plate quaternion in that field. |

**What to check**  
Compare integrated impulses with the corresponding step, keeping the plate and tip distinct. The driver reads the header array but does not print pair identities in REACTION. Establish actor order separately before signing a moment.

## Experiments

<a id="exp-v1"></a>

### 81 · V1 · Change face ranking in both passes

The 10 mm case separates the effect of a face’s rank from the signed separation that drives contact response.

**Reads**  
pd · eps = −tolerance · minDist · planeN·n

**Writes or changes**  
toleranceDist in both passes · chosen polygon index

Stock ranks an admitted plane by its signed distance `pd`. In V1 both the minimum search and the distance-band pass use `PxAbs(pd)`. The code still admits a plane when `pd >= eps`. The final signed gap, clipping geometry and solver equations retain their usual signs.

At the lower tolerance limit a witness on the near plane can give distances 0 and −10 mm. Stock’s minimum is then −10 mm. The near plane misses the strictly smaller-than-10 mm band by equality. V1 instead gives the near plane rank zero. This example requires the distances computed in binary32 to land on the boundary.

| Condition | Effect or alternative |
|---|---|
| `pd < eps` | Both builds assign the same sentinel and leave the plane out of the normal competition. |
| `pd >= eps` and `pd < 0` | V1 reverses this rank’s sign. A large negative distance no longer wins solely by being more negative. |
| Two planes survive the strict band | The original normal-projection comparison still decides between them. |

**What to check**  
In the uninstrumented 41-scene comparison the locally built control reproduced the shipped trajectories. V1 removed the nine deep-contact events and left 32 printed motion and contact sequences unchanged. At 10 mm peak drift fell from 1,870.41759 to 0.00088 mm. The rotated corner is an important counterexample to wider claims.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L618–637](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L618-L637) · Stock minimum rank
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L647–674](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L647-L674) · Stock projection pass

<a id="exp-root"></a>

### 82 · ROOT · Read the intervention without inventing frames

The diagnostic build exposes face selection, clipping and cache decisions but does not assign those device messages to simulation frames.

**Reads**  
threadIdx.x · pd / minDist · witnessA / witnessB · temporary clip set · old and refreshed counts

**Writes or changes**  
ROOT SELECT · ROOT PLANE · ROOT CLIP · ROOT CACHE

`trace-stock.patch` adds logging to the signed build. `trace-abs.patch` also contains the two V1 changes. Both report signed `pd`. Their `PLANE diff` values use the corresponding rank minus the minimum. The printed `admitted` field records only the first cutoff. The plane logger includes a band 1% wider than the admission threshold, so a rejected plane may still be visible.

In `original_10` the first printed Stock clip starts at +0.99142 mm and produces four contacts with minimum −10.99143 mm. V1’s first print shows the same seed and relative translation, a different B face and a positive clipped minimum. In `nominal_125_moving` the first Stock clip is empty while V1 changes a +0.50000 mm seed into a +0.85894 mm clipped point.

| Condition | Effect or alternative |
|---|---|
| `threadIdx.x == 0` in the instrumented selector and clip branches | Emit a winning-plane record and nearby plane rows, or a clip record with both face IDs, prior count and current gap. The selector’s earlier sentinel return bypasses that print. |
| `CLIP count == 0` | The minimum field retains the maximum-float sentinel. Read the direct witness and the existing anchors instead of converting that value into a gap. |
| `tidInGroup == 3` at refresh | Emit the pair slot, old and surviving counts, search flag and relative translation. A request to search does not guarantee a clip record. |

**What to check**  
Use the separated ROOT and recovered host logs in Contact Replay. Concurrent CUDA prints can interleave. Device ordinals, adjacent host lines and equal row numbers across builds do not establish frame correspondence. The Stock 9.999999 mm trajectory changes under logging. Use matched uninstrumented runs for effect sizes.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L637–645](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L637-L645) · Early selector return

<a id="exp-guard"></a>

### 83 · Guard-only · Test the distance check without V1

This control leaves the original signed face selection intact and changes only the decision to replace a separated witness.

**Reads**  
manifoldSize · count · delta = witnessB − witnessA · normal · contactDistance

**Writes or changes**  
keepSeparatedWitness return · incremental anchors or replacement set

In both nonempty clip branches the experiment checks `d = delta·normal`, with `ε = 8 × PX_EPS_F32 × toleranceLength`. A lone, separated, nearly axial witness already inside the contact distance can be preferable to an oblique projection that moves every point farther away.

The guard compares distances after clipping. It cannot correct a selected plane that has already created a spurious, much more negative separation.

| Condition | Effect or alternative |
|---|---|
| The incremental count differs from one, or the clip count exceeds the temporary capacity | Decline the guard. The ordinary clip path proceeds. |
| `ε < d < contactDistance` and `abs(length(delta) − d) ≤ ε` | Require every active clip lane to report `sep > d + ε`. Inactive lanes pass the warp vote. |
| Every clipped point passes | Return from contact generation with the incremental point intact. A single nearer or equally close clipped point blocks this early return. |

**What to check**  
Compare guard-only with Stock before attributing an improvement to the face changes. The guard alone still allowed the 10 mm ejection and the false contact at the −0.1 mm X offset. A negative clipped gap cannot satisfy the farther-than-a-positive-witness test.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L938–959](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L938-L959) · B-reference write path
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L972–993](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L972-L993) · A-reference write path

<a id="exp-v2"></a>

### 84 · V2 · Keep the closer separated witness at a corner

Combining the absolute face rank with the separated-witness guard restores the tested nominal impact timing.

**Reads**  
V1 face ranks · fresh witness distance d · clip separations · warp-wide vote

**Writes or changes**  
accepted incremental point or clipped contacts · downstream time of first plate motion

V2 includes the two ranking substitutions and the same guard as the isolated control. The guard runs after either reference polygon’s clip has returned and before reduction and contact writeback. A return here preserves the geometry already written by `addManifoldPoint`. It does not manufacture a point at the clipped distance.

In the nominal rotated-corner geometry the projected V1 gap exceeded the witness gap by about 0.359 mm. At 125 µs steps, the first simulated step ending with nonzero plate velocity moved from 31.625 ms on V1 back to 25.125 ms on V2. The Stock run also measured 25.125 ms. The first 60 ms of sampled geometric overlap fell from 114.956 µm on V1 to 0.313 µm on V2.

| Condition | Effect or alternative |
|---|---|
| Single aligned positive witness, every clip farther than `d + ε` | Preserve the closer witness. The nominal first gap returns to +0.50000 mm. |
| Overlapping witness or multiple current manifold points | Bypass this protection and retain the existing clip and reduction logic. |
| Clip set is empty | The caller already keeps its incremental result. Neither reference branch needs the new check. |

**What to check**  
Use the first nonzero plate velocity from BITS and compare equal time windows. First contact can precede response. At +0.1 mm X and 250 µs steps, sampled overlap still reached 3.54 µm versus 1.66 µm in Stock. V2 also left a missing support point in skew2.

<a id="exp-v3"></a>

### 85 · V3 · Protect a supported penetrating edge witness

The replacement rule now distinguishes an edge-supported overlap from a separated witness or a wider face patch.

**Reads**  
gjkOutput.degenerate · d = delta·normal · clipped.sep · vA / vB · closestPointA / closestPointB

**Writes or changes**  
keepConvexWitness return · hitsA / hitsB · retained or replaced overlap anchor

`keepConvexWitness` keeps the single-manifold-point requirement. It accepts either sign for the alignment check by comparing the distance magnitude with `abs(d)`. For a negative witness it looks for at least one clip deeper than `d − ε` and rejects degenerate search output.

For A, each projected vertex offset is `(vA − witnessA)·n`. For B use `(witnessB − vB)·n`. No vertex may exceed half ε. Vertices within half ε of the supporting plane count as hits. The warp adds the counts and requires exactly two on each hull. This deliberately excludes broad, coplanar face patches.

| Condition | Effect or alternative |
|---|---|
| Positive witness passes the shared preconditions | Apply V2’s all-clips-farther rule. |
| Penetrating witness is degenerate, lacks a deeper clip, or fails the two-by-two support test | Allow the normal clipped manifold. |
| Both support tests pass for the penetrating witness | Retain the direct witness instead of replacing it with a deeper projection. |

**What to check**  
For 15713, 19169 and 15905, both declaration orders yielded one initial V3 point within 0.04 µm of the independent box calculation. Residual overlaps were about 0, 0 and 0.014 µm. V3 still lost a second point on skew2. Test angular support separately from penetration depth.

<a id="exp-v4"></a>

### 86 · V4 · Preserve two distinct support locations

A single clipped point can agree with the witness gap yet leave too little leverage to resist an eccentric force.

**Reads**  
nbContacts · wa / wb witnesses · pa / pb reconstructed clip anchors · d / s gaps · replaceBreakingThreshold

**Writes or changes**  
buildWitnessPair return · two anchor pairs · mask 3

V4 inserts `buildWitnessPair` before V3’s guard in both reference branches. It tests for one clipped point. That count differs from the surviving manifold count. The code reconstructs the two anchors of the clipped point in B space and compares them with the direct witness anchors.

Both gaps must be positive, greater than ε, below the pair contact distance and within ε of one another. Both anchor displacements must be almost normal. Corresponding witness and clipped anchors must lie at matching normal depths but farther apart than `max(ε, replaceBreakingThreshold)`. The support-plane checks then examine every vertex on both hulls.

| Condition | Effect or alternative |
|---|---|
| Degenerate output, poor normal alignment, insufficient span or failed support check | Decline the paired write. The V3 guard still gets a chance before the normal clip result is used. |
| One clipped point and both support pairs pass | Write two slots with the witness first and the clipped point second. Both carry the shared normal `−n`. Return immediately. |

**What to check**  
At −1.5 mm on the fixed edge, V3 reached about 49.54° and V4 about 0.00015° at frame 36. V4’s projected impulses of 0.13965 and 0.07235 mN·s sum to the 0.212 mN·s applied over one 4 ms step. Verify both locations and nonzero impulses. Two reported points alone do not establish support.

<a id="exp-flip"></a>

### 87 · Flip · Reverse the two point slots

The order control tests whether the solver’s response changes when the same two geometric points exchange positions in the contact array.

**Reads**  
V4’s accepted witness and clip · threadIdx.x · mask 3

**Writes or changes**  
slot 0 and slot 1 order · local A / B coordinates · per-slot separation

The only source change from V4 is the predicate assigning the witness. V4 uses `threadIdx.x == 0`. Flip uses `threadIdx.x == 1`. With write mask 3 the clipped point now precedes the witness. The normal and the physical point set stay the same at that write. Later motion can still diverge.

This experiment keeps the body declarations, geometry and load fixed. Reversing which body is declared first tests a different operation.

| Condition | Effect or alternative |
|---|---|
| The paired write is reached | Swap which lane supplies the witness and its gap. Keep each gap attached to its own anchors. |
| The paired write is bypassed | The modified predicate cannot affect that invocation. Earlier changes in pair history may still affect the current result. |

**What to check**  
The centred fixed-edge angle fell from 0.01835° to about 0.00013° at frame 36. Both point orders still tipped at −2.75 and −2.40 mm. Compare frame 12 and frame 36 REACTION vectors by position before comparing array slots. Reordering changed sensitivity but could not extend the support region.

- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L49–60](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L49-L60) · Mask to packed slot mapping

<a id="exp-v5"></a>

### 88 · V5 · Extend the support pair to a verified endpoint

V5 keeps the clip first and tries to move the other pair of anchors along the tangent until either hull ends.

**Reads**  
V4 eligibility checks · planesA / planesB · wa / wb · pa / pb · scale and rotation · span

**Writes or changes**  
dir · reach · verified endpoint pair · clip-first contact order

After the V4 checks, V5 removes the normal component from `wa − pa` and normalises the tangent. It casts a ray from each witness, transforming the A ray and origin into A space. For each plane, `denom = axis·ray` and `dist = axis·origin + plane.w`. The minimum positive-facing exit distance over both hulls sets the available reach.

A second pass checks both proposed endpoints against every plane, including those almost parallel to the ray. Moving both anchors together leaves their relative gap unchanged. Flip is the useful order-matched comparison because V5 also writes the clip first.

| Condition | Effect or alternative |
|---|---|
| `denom > 0.0001 × length(axis)` | Include `−dist / denom` in the minimum reach. Every origin must also pass the support tolerance. |
| All origins pass, `span < reach < PX_MAX_F32` and both proposed endpoints pass every plane test | Move both witness anchors by `dir × reach`. |
| Extension is unverified after the base pair passes | Keep the two unextended points in clip-first order. If the base pair itself failed, continue to V3’s guard. |

**What to check**  
The lower contact moved from roughly −2.277 to −3 mm. At −2.75 mm the frame 36 angle fell from 46.73° on V4 to 0.00012° on V5. V5 still tipped at −3.50 mm. In the finer V5-only sweep, −3.00 mm reached 0.00942° and −3.01 mm reached 0.26785°. Follow angular velocity and later motion too. These samples bracket the response without proving a universal threshold.

<a id="exp-look"></a>

### 89 · LOOK · Change how often convex motion requests a search

These independent diagnostics keep V1’s face rule and vary search requests while preserving the nominal impact driver and solver.

**Reads**  
newNbContacts · minMargin · local_invalidateThresholdsConvex · aToB.p / relativePos · orientation and travel tests

**Writes or changes**  
bRunNarrowphase · search reference transform · downstream contact timing

Each LOOK patch starts from pristine source and includes V1. The ordinary refreshed-count loss still requests a search. In the equal-count polygonal branch, `look-each` overwrites the invalidation decision with true. The other variants pass the cached translation twice to the original invalidation helper. That removes its translation delta while retaining the quaternion and radius-based travel checks. A separate OR then compares the real translation with a scaled distance.

For `D = minMargin × ratio[newNbContacts]` the new translation bounds are `D/2`, `D/4` or `2D`. These are distance multipliers. A half-distance setting need not double the number of searches.

| Condition | Effect or alternative |
|---|---|
| `look-each` on an eligible active polygon pair | Request a new search at every such visit. The flag does not bypass later validity or geometry checks. |
| Half, quarter or double and `maxTransformPositionDelta(aToB.p, relativePos) > scaled D` | Request a search. Equality alone does not trigger the translation branch. |
| Translation stays inside the modified bound | The original rotation and rotational-travel tests can still request a search. |

**What to check**  
At 125 µs steps, first nonzero plate velocity occurred at 31.625 ms on V1, 25.125 ms with each visit, 27.75 ms at half, 26 ms at quarter and 31.625 ms at double. These are simulated step ends. The runs did not count searches directly. At 4 ms, halving the distance actually delayed motion from 28 to 32 ms.

- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L347–385](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L347-L385) · Invalidation ratios and travel tests

<a id="exp-look-same"></a>

### 90 · LOOK same · Isolate the two-point threshold

This variant tests the specific jump in translation tolerance when a refreshed manifold grows from one point to two.

**Reads**  
newNbContacts · convex ratio table · relative translation delta

**Writes or changes**  
two-point threshold · bRunNarrowphase

The original translation ratio is 0.125 at one surviving point and 0.25 at two. `look-same` halves only the two-point ratio. Both counts therefore use `0.125 × minMargin` for translation. The table itself remains unchanged, so rotational travel at two points still uses the original ratio.

Compare the six nominal impact step sizes against earlier uninstrumented V1. At 125 µs the first nonzero plate velocity moved from zero-based frame 252 to 219, corresponding to 31.625 and 27.5 ms. At 500 µs the response moved from 31 to 29 ms. At 1, 2 and 4 ms the first moving step was unchanged.

| Condition | Effect or alternative |
|---|---|
| Exactly two refreshed points in this branch | Apply the 0.5 multiplier to the external translation test. |
| Zero, one, three or four refreshed points | Use the V1 translation multiplier of 1. Rotation and travel checks retain the original per-count settings throughout. |

**What to check**  
At 125 µs the reported minimum separation was −0.04045 mm for this setting. The double-distance test reported only −0.00046 mm yet responded later. Track first motion, reported gap and independently reconstructed overlap separately. The earlier V1 run was reused as the reference.

- [`physx/source/gpunarrowphase/include/cudaNpCommon.h` L347–348](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L347-L348) · Convex count tables
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2271–2287](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2271-L2287) · Count loss precedes invalidation
- [`physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu` L2317–2332](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2317-L2332) · Search flag and count packing

## Measurements

<a id="lab-grasp"></a>

### 91 · Reconstruct the two pushes

Work from the poses on either side of the step. A positive gap can legitimately yield a contact inside the offset band. A large negative value while both jaws are clear needs investigation.

**Reads**  
GRASP · original_10 · previous BITS · pose and velocities · mass · local hulls · shape poses · current CONTACT and STATE

**Writes or changes**  
signed gap for each finger · plate Δp in world X · normal impulse sum · frame of first mismatch

At frame 135 of the 10 mm stock run, pre-step box gaps are +0.99142 mm on both sides. The deepest printed separation is −10.99143 mm. Plate X velocity goes from rest to −1.06823 m/s. At frame 136 the left box already overlaps by 10.56925 mm. The minimum is now −10.57080 mm and the velocity reverses to +0.52349 m/s. The first discrepancy precedes the second, physically plausible reaction. The latter cannot validate the former.

At frame 139 a world point (20, 0, 120) mm lies inside the reconstructed plate and link8. Whole-box overlap measures 21.14327 mm along the least penetrating separating axis. The reported minimum is +0.56671 mm. A retained point can describe a different part of the pair. Follow witness selection, refresh, clipping and output together to distinguish them.

In original_9p999999, the corresponding kicks occur at 140 and 141. At 159 the minimum is −14.27010 mm despite pre-step overlaps under 0.002 mm on either side. Examine more than the first event when comparing final drift.

The companion jawtrace.csv links GPU event candidates to the host using poses. At 135 the candidate’s pose error is 0.0093 µm and the next is 121.4 µm. At 139 those errors are 0.0214 µm and 228.5 µm. This supplies evidence across the seed-to-clip interval without assigning every device record a host step.

| Condition | Effect or alternative |
|---|---|
| Sample at frame k exists | Pair the previous pose at k − 1 with impulses from k. Use pose k for post-step state and to undo the printed local transform. |
| Both gaps positive | Compare the smallest gap against the summed contact offsets and inspect the magnitude and sign of the reported separation. |
| Any gap negative | Record the involved body and compare the penetration axis with each contact normal. An individual point need not equal the most penetrating feature. |
| No pose sample | Leave geometry blank. STATE can still show velocity and counts. Its q field is the two slider positions here. |

**What to check**  
Inspect both 500-frame ledgers. Plate Δpₓ + ΣJₓ is within 0.0000005 N·s of zero at the first two pushes in both runs. Pair order and friction data are missing. An exact branch attribution needs a paired device capture.

<a id="lab-restart"></a>

### 92 · Control correction speed or restore state

Separate a velocity clamp applied to an existing scene from a fresh simulation seeded with recorded poses.

**Reads**  
PX577_CAP · m/s · PX577_START · source step · position · orientation · twist · two slider positions and rates

**Writes or changes**  
LIMIT before and after · CAP_REQUEST · RESTART · starting label · new frame origin · BITS −1

CAP reads maximum depenetration velocity and maximum contact impulse on the plate before and after the optional change, plus one reading for each link afterward. Only the plate receives a new depenetration setting. Compare initial separation and motion independently. Less resulting speed does not repair the input geometry. The public setting passes through solver preparation and per-row limits.

RESTART sets joint positions and rates, updates link kinematics, sets the plate transform and both velocities, then wakes it. The first recorded step in the new trajectory is frame 0. Align it with the source frame specified by RESTART. Only the initial comparison has matched state by design. Fresh scenes have their own cached contacts, solver history, ordering and drive state.

The two restart arms agree on their recorded initial BITS. Compared with the continuous GRASP source, two plate quaternion words at 135 and four at 136 and 139 differ by one binary32 step. The other measured pose and velocity components agree. Small rounding differences and missing history both matter here.

In continuous CAP runs the first 10 mm report stays at −10.99143 mm for all three settings. Peak drift falls from 1870.41759 mm at the default 3 m/s to 1.50799 mm at 0.1 m/s. Fresh 135 runs give a positive first gap on both builds. In the two overlapping restarts, V5 closely matches the geometric depth. The controls isolate the observed response and leave the exact failing history transition open.

At seed 139 the contact is separating at about 2.09 m/s by the pre-step point-velocity estimate. At the default limit, one point still reports impulse. The lower limits give zero printed first-step normal impulses. At 2.2 m/s the post-step pose differs from the 2.0 and 0.1 runs even with zero reported impulse. Compare integrated position and final velocity separately. Seed 136 is closing at about 3.35 m/s and retains a nonzero first impulse at 0.1 m/s.

| Condition | Effect or alternative |
|---|---|
| CAP unset or ≤ 0 | Record the existing public limits. A printed request of zero means no setter call. |
| CAP 0.1 or 1.0 | Set the plate limit once. Verify LIMIT for the plate and both jaws. Keep geometry and drive settings fixed. |
| START 135, 136 or 139 | Decode the corresponding binary32 words. Compare BITS at −1 with source BITS at 134, 135 or 138 respectively. |
| Other restart value | The host exits before the measured loop. |
| RATE combines a seed and plate cap | Hold the seed fixed. Compare the same V5 host across caps. Check first-step BITS, STATE and all CONTACT rows, including zero impulses. |

**What to check**  
Use the live GPU DLL hash and the same binary for both sides of each stock/V5 restart. Compare the full first contact set and the velocity increment from the restored velocity.

<a id="lab-loads"></a>

### 93 · Compare closure, load, release and swaps

The same printed label can mean different sampling times across these hosts.

**Reads**  
local centre of mass and actor pose · joint target · force · 0.10 N along +Z · contact normals and impulse vectors

**Writes or changes**  
BITS joints qv · LOAD · sum, peak, counts, quaternion · STATE · slider positions · plate response during release

The load test applies a force before stepping on frames 250–299 and 440–489. Each 4 ms application contributes 0.0004 N·s in Z before other effects. The jaw reopens at 310. LOAD stores the sum and peak of point impulse magnitudes, counts by normal direction, then the plate quaternion. The subsequent STATE q array holds joint positions. These two records answer different questions.

For swapped local centres of mass, compare world-space geometry using actor, shape and vertex transforms. Compare centre-of-mass pose and inertia separately. A raw change in local centre of mass or a different order of cooked vertices alone is insufficient to demonstrate changed physical shape.

| Condition | Effect or alternative |
|---|---|
| Normal X > 0.5 or < −0.5 | Increment the corresponding bucket. Neither bucket guarantees actor identity. |
| Between thresholds | Include the point in the sum and maximum. Skip both directional buckets. |
| Release window | Use the second force window to compare free response with the first loaded response. |

**What to check**  
Check force mode, number of applications, signed change of COM momentum and pair identity before interpreting any load as grip strength.

<a id="lab-impact"></a>

### 94 · Separate first contact from first response

The impact and pacing drivers share the moving-tip experiment. Compare simulated step ends in milliseconds.

**Reads**  
IMPACT · step size and tip offset · MATERIAL · friction, restitution, damping · BITS · body states · PACED · optional wall time

**Writes or changes**  
first reported point · first moving plate frame · physical time of that step end · record digest per channel

IMPACT prints microseconds and relative placement alongside scene parameters. MATERIAL reports the two materials and damping. A contact may be reported before any effective impulse. At 125 µs, V1 first responds at the end of frame 252, or 31.625 ms. LOOK each responds at frame 200, or 25.125 ms. A threshold change can move the timing. The experiment does not count successful searches or isolate one individual branch.

In PACE, adding about 1.3 seconds of host waiting leaves V1 at 30 ms for 1 ms steps and 28 ms for 4 ms steps. All compared record channels match the corresponding baseline at each step size. Timing the host and changing simulation dt test different questions.

| Condition | Effect or alternative |
|---|---|
| Positive separation with zero impulse | Inspect offsets, refresh age and the row target. Preserve the first response test separately. |
| Different step sizes | Use (frame + 1) × step_us / 1000. An integer frame count alone is ambiguous. |
| PX577_PAUSE present | The host sleeps before early steps. PACED records the flag and accumulated waiting time. |

**What to check**  
Read the timing table beside the ROOT replay. Keep instrumented and clean trajectories separate if any channel changes.

<a id="lab-rigid"></a>

### 95 · Resolve torque, support and ordering

A moment depends on the support point, its impulse and the current centre of mass. Two points can carry very different loads.

**Reads**  
world position and normal · COM and lever arm · solver iteration settings · contact vector per point

**Writes or changes**  
REACTION · world point, normal, impulse, separation · ITER · old and new counts · resultant impulse and moment · rotation and drift

For each REACTION row use the world-space point and printed impulse. Sum J and (point − COM) × J in the same frame and actor convention. Include applied torque, force, inertia, damping and omitted tangential contributions before comparing angular velocity. A local CONTACT entry is transformed with the returned pose. The corresponding REACTION position is already in world coordinates.

Compare corner, skew and overlap trials with the moving-edge torque fixture. Track signed gap, chosen feature, support span, row order, accumulated impulse and friction. A changed order can redistribute loads even if the two support points are identical. Use ITER to distinguish requested counts from the values read back on each actor.

| Condition | Effect or alternative |
|---|---|
| One loaded support point | A second geometric point may remain at zero impulse. Check normal clamp and remaining velocity at its row. |
| Two loaded points | Compare moments before and after flipping row order. Hold initial state, geometry and dt fixed. |
| Same supports but different drift | Inspect friction anchors, iteration schedule, mass scaling, residual angular velocity and integration. |

**What to check**  
The instrumented rigid row replay cannot establish the extended articulation impulse path. Compare a clean twin of the same scene before transferring conclusions.

<a id="lab-stack"></a>

### 96 · Check the three-body stack

A separate regression fixture exercises sustained contacts across multiple actors and the floor.

**Reads**  
SETUP · GPU, broadphase, solver, gravity · HULL · geometry and mass data · 750 synchronous steps

**Writes or changes**  
STEP · event and point counts · minimum separation and peak impulse · BODY · transforms, velocities, sleep · elapsed time excluding step 0

The host steps at 4 ms and then obtains the scene and Lower, Middle and Top actors on step zero. First verify which shapes are convex and which route the floor uses. Follow each body’s vertical motion and sleep flag. STEP reduces all the points in the report to one minimum and one peak. Two different pairs may supply those extrema.

Gravity here is 9.81 m/s² along −Z. The USD Ground cube parses as a native box. The three dynamic colliders request convex hulls. Box–convex and convex–convex reach the common convex GPU bucket if compatibility and pair flags permit.

| Condition | Effect or alternative |
|---|---|
| GPU dynamics disabled or actor unavailable | The fixture exits before a complete trajectory. Reject the run as a matched control. |
| No reported points | Check point count before using the minimum sentinel. Inspect body motion and report flags. |
| One actor wakes or drifts | Trace the first changed BODY record and the preceding frame. Preserve per-pair points on a rerun to attribute the cause. |

**What to check**  
Use the same simulated interval, shape types and actor names. A 750-step pass is narrow regression evidence for this setup.

- [`ovphysx/ovruntime/source/omni.physics.ovstage/OvstageWalker.cpp` L3287–3295](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physics.ovstage/OvstageWalker.cpp#L3287-L3295) · Read cube geometry
- [`ovphysx/ovruntime/source/omni.physics.parse/ParseShape.cpp` L121–127](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physics.parse/ParseShape.cpp#L121-L127) · Select box shape
- [`ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp` L2885–2892](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/ovphysx/ovruntime/source/omni.physx/plugins/usdInterface/UsdInterface.cpp#L2885-L2892) · Build the box collider
- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L1359–1375](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L1359-L1375) · Box–convex and convex–convex entries
- [`physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp` L935–948](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/PxgNphaseImplementationContext.cpp#L935-L948) · Compatible primitive and convex path

<a id="lab-slice"></a>

### 97 · Isolate the first right-jaw response

SLICE changes the early integration intervals in a restored scene. Time comes from INTERVAL, and each jaw needs a separate point history.

**Reads**  
PX577_START · 137 or 138 · PX577_SLICE · µs · BITS −1 and 0–100 · per-point normals and impulses

**Writes or changes**  
INTERVAL · frame, start µs, dt µs · step-end pose and velocity · first right-side report and impulse · total simulated duration

At restored 137 the left jaw already overlaps by 3.4130 mm. The right jaw is 2.9289 mm clear. Every run has points at frame 0. To track right-jaw entry, filter this fixture’s early samples by positive normal X above 0.5 and check the inferred side against the reconstructed boxes. The raw report does not include the actor IDs.

The first inferred right-side impulse in the 4 ms baseline is in the interval starting at 4000 µs, with −9.85460 mm minimum separation. With the split step it starts at 975 µs with −0.44160 mm. At 250 and 125 µs initial steps the first such reports start at 750 µs, with positive gaps. These results reflect discrete contacts, offset and relative motion. They do not measure a unique continuous time of impact.

Each step ends at (elapsed + us) / 1,000,000 seconds. The 500-step recordings cover different total durations. For matched early trajectories compare common simulated times and the actual recorded starting state.

| Condition | Effect or alternative |
|---|---|
| Slice is 975 | Use 975 µs, then 3025 µs. Return to 4000 µs from the third interval. |
| Other supplied slice and elapsed < 12000 µs | Use the requested early step. After 12 ms continue at 4000 µs. |
| Both jaws report in one interval | Keep all rows. Find the earliest row for the intended side with nonzero printed impulse. A frame-wide minimum can belong to the other jaw. |

**What to check**  
Compare case 137/4000 at frame 1 with the separate 138/4000 restart at frame 0. Use BITS to verify both initial states before attributing differences to dt.
