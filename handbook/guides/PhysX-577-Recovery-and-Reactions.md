# PhysX 577 · Position recovery, momentum and joint reactions

**Position is accumulated over the position passes. Momentum follows the velocity that survives the final passes.** A normal row combines its gap correction and relative speed before limiting the impulse. Friction acts tangentially. The drive, mimic and joint limits act on the jaws, and their effects reach the plate through contact.

This guide follows the experimental V5 gripper on an RTX 3090. The two focal 5 µs steps are in a fresh restart from the recorded state before original frame 137. They are later than the stock false penetration at frame 135. The original bad geometry and the response to a later, real overlap are separate questions.

## A discriminating experiment

At 835 µs, the plate centre was travelling at +0.547866 m/s along X. Only the requested number of velocity iterations was changed for this one step. Every compared endpoint contains exactly the same seven recorded pose words for each of the three bodies. The plate centre moved +3.497097 µm, giving mean X speed +0.699419 m/s. Its change in momentum reverses sign between the eight- and sixteen-pass requests.

| Requested | GPU verified | Travel µm | End vₓ m/s | Δpₓ N·s | Spin rad/s |
|---|---|---|---|---|---|
| No setter | — | +3.497097 | +0.807104 | +0.321456 | 38.05392 |
| 1 | 1 | +3.497097 | +0.807104 | +0.321456 | 38.05392 |
| 2 | — | +3.497097 | +0.768687 | +0.273818 | 37.76975 |
| 4 | — | +3.497097 | +0.703938 | +0.193529 | 37.22690 |
| 8 | 8 | +3.497097 | +0.610477 | +0.077638 | 36.19965 |
| 16 | — | +3.497097 | +0.508364 | -0.048982 | 34.28249 |
| 32 | — | +3.497097 | +0.413696 | -0.166370 | 30.77583 |
| 64 | 64 | +3.497097 | +0.307443 | -0.298124 | 24.56013 |
| 128 | — | +3.497097 | +0.425781 | -0.151385 | 22.99774 |

Only 1, 8 and 64 have separate instrumented counts. These preserve 64 position passes. The 128-pass request illustrates why extrapolation is unreliable. A negative Δpₓ means less momentum along +X. It does not mean the plate reversed its velocity. Inspect the controls.

## Which quantity answers the question?

| Question | Measure | Keep separate |
|---|---|---|
| How far did the centre move? | Transform the local mass offset by each actor pose, then subtract | Actor-origin travel and final velocity × step |
| How much momentum changed? | m(v₁ − v₀) | Scalar sum of contact magnitudes |
| Was recovery driving the normal? | Effective gap, bias, normal speed, old impulse and accepted change | A separate force attributed to the bias |
| Did the plate spin up? | Angular impulse about the centre and change in rotational kinetic energy | The length of a scaled solver angular vector |
| How much came through friction? | Signed tangent-pair changes, reconstructed impulse and work | Joint friction, motor work and normal-only callback |
| What constrained the jaw? | Contact plus signed internal joint increments on the slider axis | A six-axis bearing load, which needs a different readback |

## One row, three terms and a clamp

Let H be the entire step, h the position substep and g the effective gap including motion. For a hard contact the coefficient k is initially −1/h across positive separation, or −β/h for overlap. The current correction role follows the actual gap and stored coefficient. The solver uses the following calculations for the recorded extended row.

- Requested correction speed b = min(−maxPenBias, k × g).
- Trial increment = b × reciprocal response − (relative normal speed − target) × velocity multiplier.
- New impulse = min(maximum impulse, old + max(−old, trial)).
- Apply new − old. Earlier support can be released.

In step 20, pass 1, left point 0 is opening at 1.452287 m/s but its 760.531 µm overlap requests 3 m/s. The row accepts +0.037873 N·s. Holding this row’s incoming state fixed and setting b to zero produces zero. That is a local sensitivity. The solver would receive different inputs later in a true rerun. Try the two-term switch.

## Momentum and travel use different weights

For a fixed-mass body and P position passes, an accepted X impulse on pass i contributes H × (P − i + 1)/P × ΔJₓ/m to this step’s translation. All velocity-only passes get zero travel weight. Every increment, including releases, contributes to the final momentum. This reconstruction follows the observed path. It does not predict a run in which one entire mechanism is removed.

During step 20 the left jaw moves −0.610948 µm. Its outgoing velocity is +0.122575 m/s. The solver can move the jaw out during the position stage, then leave it moving back in. Trace that jaw.

## The free plate during the second push

| Source | Δpₓ N·s | Translation J | Rotation J | Total J |
|---|---|---|---|---|
| Left normal | +1.579470 | +1.062904 | +1.796518 | +2.859422 |
| Left tangent | +0.031797 | +0.131937 | -0.149719 | -0.017782 |
| Right normal | -1.261802 | -0.849566 | +0.585878 | -0.263688 |
| Right tangent | -0.028009 | -0.118031 | -0.061917 | -0.179948 |
| All normals | +0.317669 | +0.213338 | +2.382396 | +2.595734 |
| All tangents | +0.003787 | +0.013906 | -0.211636 | -0.197730 |
| Total contact | +0.321456 | +0.227244 | +2.170760 | +2.398004 |
| Measured | +0.321456 | +0.227243 | +2.170757 | +2.398000 |
| Residual | -3.342e-07 | -2.896e-07 | -0.000004 | -0.000004 |

Normal work adds roughly 2.596 J while tangent work removes 0.198 J. The plate gains 2.398 J in total, of which 2.171 J is rotational. In the preceding interval its kinetic energy fell by 0.816 J. These changes refer to the plate alone. Contact transfers energy between bodies, and a correction target can inject energy into this rigid model.

Work uses changes in kinetic energy in the actual order of the updates. Normals act before the paired tangents within each patch. The cross term belongs once to the later update under that convention. The residual compares the host endpoints with reconstructed contact work. Compare the two steps.

## Jaw balance in world X

| Impulse channel | Left N·s | Right N·s |
|---|---|---|
| Before rows | -0.000298452 | +0.000298452 |
| Contact normal | -1.579470384 | +1.261801820 |
| Contact tangent | -0.031796773 | +0.028009564 |
| Mimic | +0.160722903 | +0.160722903 |
| Drive | +0.000408676 | +0.000000000 |
| Travel limit | +0.000000000 | +0.000000000 |
| Joint friction | +0.000000000 | +0.000000000 |
| Speed limit | +1.450733813 | -1.451132536 |
| Measured change | +0.000299789 | -0.000299789 |
| Residual | +0.000000005 | +0.000000007 |

Both local slider axes point along −X. Transform joint-coordinate increments before combining them with the contact, and include the change at solver entry. The speed-limit impulse dominates the actuator on the left jaw in this interval. The axial balance closes to within 8.1 × 10⁻⁹ N·s across the 184 jaw steps. This is an arithmetic check on recorded data. It does not provide the full parent-to-child wrench. Trace the joint reactions.

## Matched physical controls

- Eliminating contact friction at 835 µs changes the right normal sum from 1.263152 to 1.222161 N·s and plate spin from 38.05392 to 38.98251 rad/s. The trajectory responds to all coupled changes.
- Disabling the drive alone leaves 1.263147 N·s. Raising the joint speed limits to 100 m/s gives zero printed final right normal impulse in this interval. Transient support may still have occurred.
- Writing a 0.1 m/s plate correction limit alone leaves the device row using 3 m/s in the measured run. Reapplying the unchanged maximum contact impulse refreshes the device value. The right normal sum then falls to 0.121268 N·s. The input-transfer issue is separate from the normal equation.

## Investigation paths

### Why does the jaw move out but finish moving in?

Follow the velocity samples that move the centre, then compare the final velocity and momentum.

[Choose the body and the time interval](#which) → [Which passes actually advance time?](#rec-clocks) → [Which row can move the plate?](#rec-paths) → [Resolve each body’s working velocity](#rec-velocity) → [Accumulate the translation already traveled](#rec-translation) → [Keep rotational travel separate from spin](#rec-rotation) → [Advance a jaw through its prismatic joint](#rec-links) → [Reconstruct travel from impulse timing](#weighted) → [Capture motion before the velocity iterations](#rec-snapshot) → [Revise momentum after the pose has been accumulated](#rec-final) → [Commit rigid pose and endpoint velocity](#rec-writeback) → [Finish the jaw without a second joint advance](#rec-link-output) → [Read the 835–840 µs split in the logs](#rec-observe)

### How can an opening contact still receive a push?

Compare the requested recovery speed, the current point velocity and both bounds on the accumulated impulse.

[Choose the body and the time interval](#which) → [How penetration becomes a velocity target](#recovery) → [Separate the gap term from the speed term](#row-math) → [Resolve each body’s working velocity](#rec-velocity) → [What sets the friction budget?](#react-support) → [Revise momentum after the pose has been accumulated](#rec-final) → [Use a matched intervention to check causality](#tests)

### How much momentum and spin came from friction?

Reconstruct the normal and tangent increments in solver order and check the change against the measured plate state.

[Choose the body and the time interval](#which) → [What sets the friction budget?](#react-support) → [Which points can stick?](#react-anchors) → [Resolve two tangent directions at one anchor](#react-pair) → [Test sticking and breakaway as a pair](#react-breakaway) → [Separate tangential force from twisting moment](#react-torque) → [How much kinetic energy changed?](#react-work) → [Use a matched intervention to check causality](#tests)

### Which constraint held the jaws?

Transform the jaw’s contact and internal impulses onto the same axis. Check the drive, coupling and limits individually.

[Advance a jaw through its prismatic joint](#rec-links) → [Follow the impulse from the plate into the jaw](#react-transfer) → [Read the signed jaw coordinate in J](#react-coupling) → [Separate motor effort from jaw reaction](#react-drive) → [Locate friction inside the joint](#react-joint-friction) → [Tell a travel stop from a speed clamp](#react-limits) → [Why can both jaws receive the same signed impulse?](#react-mimic) → [Close the jaw momentum balance in world X](#axial) → [Where is the actual parent-to-child load?](#react-readback)

### Which conclusion survives a real rerun?

Compare a local change in the row equation with a new simulation that also allows the contacts and joints to interact.

[Use a matched intervention to check causality](#tests) → [Read the 835–840 µs split in the logs](#rec-observe) → [How penetration becomes a velocity target](#recovery) → [Separate the gap term from the speed term](#row-math) → [How much kinetic energy changed?](#react-work) → [Close the jaw momentum balance in world X](#axial)

## Source trace

Source revision `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. Each decision below is a source possibility unless tied to an observed measurement. Upstream source references link to the pinned revision.

<a id="which"></a>

### 01 · Choose the body and the time interval

The same contact changes the plate, a sliding jaw and the mechanism in different ways. Start with one body, one axis and one interval.

**Reads**  
Step clock and incoming pose · Centre of mass · orientation · Mass · inertia · reference frame · Reported and device contact records

**Changes or returns**  
Signed impulse on the selected body · Translation of its centre of mass · Angular response around that centre · Change of its kinetic energy

For the free plate, linear momentum is mass times centre-of-mass velocity. The change over a step is the sum of external impulses, including contact normal and tangent contributions. In these measurements the jaws act on the plate only through contact. A jaw also has a prismatic joint, limits and coupling to the other jaw. Reactions that balance its contact belong in its own equation.

A point impulse J changes angular momentum about the plate centre by (point − centre) × J. Two opposed pushes can nearly cancel in translation and still spin the plate. Inertia and orientation are needed to convert angular momentum to angular velocity. Use the plate’s mass frame for rotational energy.

The two measured pushes are consecutive 5 µs intervals in a V5 restart from a recorded state before original frame 137. Step 19 starts at 830 µs and step 20 at 835 µs. They are separate from the original false contact at frame 135. The initial pose is labelled −1 and every subsequent BITS label gives the returned pose for that step.

| Decision | Effect |
|---|---|
| Looking at the free plate | Add the signed impulses from the jaws once. Include any other external inputs for a different scene. |
| Looking at a jaw | Use the opposite contact sign, then include its own actuator, coupling and limit increments in a common coordinate system. |
| Looking at the assembly | Cancel internal action and reaction pairs. A fixed base can exchange momentum with its support. These captures do not measure every external reaction. |

**How to check**  
Check the sign by comparing the complete vector of reported contact increments with the plate’s mΔv. A printed sum of magnitudes does not give the resultant.

<a id="recovery"></a>

### 02 · How penetration becomes a velocity target

Position recovery enters this GPU TGS contact as a speed request on the normal row. The target can carry momentum into the next step.

**Reads**  
Separation and rest distance (m) · Relative normal speed (m/s) · Position substep h (s) · Bias fraction β and pair limit · Reference-weighted response

**Changes or returns**  
Stored row separation and coefficient · Target velocity and restitution correction · Accumulated normal impulse in N·s

The prepared gap starts at point separation minus rest distance. In these ordinary hard contacts a positive gap gets coefficient −1/h. A zero or negative gap gets −β/h. A negative coefficient times a negative gap requests outward speed. The coefficient is prepared once. The effective gap can later change sign while its coefficient stays the same.

For each visit the extended solver adds accumulated linear and angular displacement projected along the normal, then subtracts target travel. It clamps the result from below by minPen. The correction term is b = min(−maxPenBias, k × effectiveGap). The pair’s stored signed limit is max(−speedLimitA, −speedLimitB). The positive ceiling and the maximum accumulated impulse are different quantities with different units.

A separated point can start carrying impulse if closing motion is fast enough. An overlapping point that is already separating can also gain impulse if the requested outward speed exceeds the actual separation speed. When the velocity phase sets minPen to zero, a negative gap no longer demands positive recovery. A positive separation can still limit approach.

| Decision | Effect |
|---|---|
| Ordinary noncompliant contact | Use the initially prepared k. A 5 µs call with 64 position iterations has a 78.125 ns position substep. |
| Negative restitution | Use the compliant coefficients. The simple equal-multiplier expression for hard material need not hold. |
| Bounce and closing tests pass | Prepare the extra target velocity and adjust separation for the remaining interval. Those terms were zero in the focal captures. |
| Velocity pass | The lower bound changes to zero. The position accumulated during earlier passes remains available to integration. |

**How to check**  
Follow the actual coefficient and stored gap into the next visit. A split between public getter and device limit is documented in the setter controls.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L634–643](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L634-L643) · Pair limit and bias rate
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L766–831](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L766-L831) · Gap, material branch and target
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L453–498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L453-L498) · Updated separation, speed and projection

<a id="row-math"></a>

### 03 · Separate the gap term from the speed term

A single normal impulse comes from a combined trial increment, followed by a unilateral projection. Its parts are not independent contact forces.

**Reads**  
Old accumulated impulse λ · Current relative speed vₙ and target v* · Bias b, reciprocal response W and velocity multiplier U · Accumulated impulse limit Λ

**Changes or returns**  
Trial Δλ · Bounded new total · Accepted change applied to both endpoints · One-visit sensitivity with bias suppressed

The extended solver evaluates trial = W × b − (vₙ − v*) × U. It forms new = min(Λ, old + max(trial, −old)) and applies only new − old. For these noncompliant contacts W and U coincide. All three speeds are evaluated at the point. The angular terms matter even if the plate centre appears to be moving away.

The replay recomputes that one visit with b = 0, holding old, vₙ, v*, response and limits fixed. The difference in accepted increments describes the leverage of the current bias at this exact visit. A separate switch can set the relative speed to zero. These local comparisons cannot predict a rerun without bias. Earlier impulses have already changed the velocities, displacements and friction state.

For mode 0, step 20, left point 0, pass 1, the effective gap is −760.531 µm. The point is separating at +1.45229 m/s. A +3 m/s correction request still produces +0.037873 N·s. Removing the bias for this visit gives zero. On the right, point 1 starts 0.242842 µm clear and closing. Its initial negative bias delays the first positive update until pass 6.

| Decision | Effect |
|---|---|
| Trial would make λ negative | Remove at most the impulse already accumulated. A negative change can release support but cannot create attraction in this row. |
| Trial would exceed the row maximum | Accept only the remaining capacity. |
| Trial is feasible | Apply the increment through the endpoint responses. Re-evaluate the next row at the changed velocities. |
| Comparing bias off with speed off | The two effects can overlap after the clamp. Never sum those differences as causes of the final impulse. |

**How to check**  
Keep the raw trial, accepted change and final accumulated value in separate columns. The simulation uses single precision and can fuse arithmetic.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L444–479](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L444-L479) · Current accumulated value and reciprocal response
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L481–515](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L481-L515) · Trial, lower and upper limits, endpoint changes
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L804–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L804-L829) · Preparation target and zero initial accumulation

<a id="rec-clocks"></a>

### 04 · Which passes actually advance time?

GPU TGS advances the pose during the position passes and then iterates on velocity at the same elapsed time.

**Reads**  
Outer step H · Island counts P and V · Solver mode

**Changes or returns**  
Substep h · Elapsed time · Position or velocity phase

For one outer step, `h = H / P`. The position loop starts with elapsed time zero. It solves constraints, propagates the rigid result, calls `stepArticulation(h)` and adds h to the clock. For the 835–840 µs experiment H is 5 µs and P is 64, so h is nominally 78.125 ns. The last position pass finishes at H up to floating-point roundoff.

The velocity loop also receives h for constraint math. Passing h to a function does not establish that the function advances a pose. Here the elapsed clock stays at H for all V passes.

| Decision | Effect |
|---|---|
| `b < P` in the position loop | Advance both the rigid and articulation paths by one h after the solves. |
| `isVelocityIteration = true` and `b < V` | Continue solving at fixed elapsed time. The rigid propagation kernel sets its integration interval to zero and skips transform accumulation. |

**How to check**  
Count the loop index and phase together. A row may be absent, repeated or inactive during a pass, so counting printed contacts cannot establish P or V.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1237–1258](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1237-L1258) · solveContactMultiBlockParallel
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1284–1310](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1284-L1310) · Position loop
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1452–1471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1452-L1471) · TGS substep boundary
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1524–1552](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1524-L1552) · Velocity loop
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1644–1672](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1644-L1672) · Velocity propagation and loop exit
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L397–404](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L397-L404) · propagateAverageSolverBodyVelocityTGS

<a id="rec-paths"></a>

### 05 · Which row can move the plate?

A plate touching an articulated jaw enters the extended contact solve, even though the plate itself is a rigid dynamic.

**Reads**  
Batch type · Endpoint node kinds · Current row impulse λ · Velocity and displacement on both sides

**Changes or returns**  
Revised λ · Local velocity increments · Deferred link impulses

Both solvers project a trial normal impulse onto the allowed interval and use `Δλ = λnew − λold`. Bias for positional error and the normal velocity residual enter the same trial. A positive correction can increase separation speed. Another pass can reduce an earlier impulse with a negative Δλ even though λ remains nonnegative.

The extended solver applies precomputed response vectors to both local velocities, including reference scaling. It also accumulates opposite spatial impulse terms. The rigid endpoint writes a packed velocity, while the articulation endpoint records deferred impulse data keyed by link and slab. Endpoint A can be either kind. Named sides alone do not determine the sign.

| Decision | Effect |
|---|---|
| `eCONTACT` in the ordinary partition | Use the rigid inverse masses and angular response. Accumulate normal increments for linear velocity and apply angular changes per point. |
| `eARTICULATION_CONTACT` in the extended partition | Use `solveExtContactBlockTGS`. For a link, store `deferredZ` and mark `eHAS_IMPULSES \| eVEL_DIRTY`. |
| A non-contact 1D batch | Dispatch the ordinary or extended 1D solver. Its rows require a separate impulse ledger. |

**How to check**  
Record the batch type, both node and link IDs, impulse before and after, normal, scaled response and both local velocities. A single row delta is still upstream of the body reduction.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L1065–1078](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L1065-L1078) · Ordinary partition dispatch
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L268–301](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L268-L301) · solveContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L889–903](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L889-L903) · Extended partition dispatch
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L481–515](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L481-L515) · solveExtContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L906–960](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L906-L960) · Rigid and link stores

<a id="rec-velocity"></a>

### 06 · Resolve each body’s working velocity

The GPU combines parallel slab contributions into the current body velocity before stepping the pose.

**Reads**  
Shared velocity v · Per-slab velocity records · Active reference count

**Changes or returns**  
Combined linear and scaled angular velocity · Refreshed slab copies

A slab is a subdivision of the GPU constraint work. In `computeAverageSolverBodyVelocityTGS`, valid references contribute differences from a common velocity. The warp reduces those differences and the writer computes `v ← v + Σ(v_s − v) / activeCount` for the six velocity components. The response scaling in the row solve belongs to this calculation. This average combines parallel results for one iteration.

`propagateAverageSolverBodyVelocityTGS` starts with that body record. It sends the resulting state back to valid remapped slab slots. The time average over position passes is computed separately later.

| Decision | Effect |
|---|---|
| A slab index equals `0xFFFFFFFF` | Skip the missing reference. |
| `hasRef` after warp ballot | The designated lane divides by `countActiveSlabs`, resets the count and updates the body record. |
| No references for this body | Leave the existing velocity record in place at this reduction. |

**How to check**  
Match slab ID, remapped slot and body ID. Compare the combined record after reduction and any static solve with the value consumed by propagation. Summing all slab velocities would count the common starting value repeatedly.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L319–351](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L319-L351) · computeAverageSolverBodyVelocityTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L353–394](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L353-L394) · Reduction and reference count
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L469–474](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L469-L474) · Read combined body record
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L592–609](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L592-L609) · Propagate remapped records

<a id="rec-translation"></a>

### 07 · Accumulate the translation already traveled

Each position pass adds the current allowed linear velocity times h to two displacement records.

**Reads**  
Combined linear velocity · Linear locks · h · Previous displacement

**Changes or returns**  
Packed linear delta · `deltaBody2World.p`

For the dynamic plate let `vᵢ` be its post-solve center-of-mass velocity at the propagation point of position pass i, with locked components removed. The increment is `δpᵢ = h vᵢ`. Its components enter `curVel1.zw` and `curVel2.x` for further solver use. The designated writer also adds the same vector to `deltaBody2World.p` for the ultimate pose update.

An early change has more opportunities to affect motion than a late one. If a velocity increment u survives exactly k position advances and is then canceled, it contributes `k h u` to displacement and zero to the ending velocity. This is a bookkeeping example, independent of which contact, drive or force made the change.

| Decision | Effect |
|---|---|
| Position pass and `bodyId > 0` | Apply linear lock flags and accumulate the step displacement. Slot zero skips this body update. |
| `threadIdInWorkUnit == 0` | Update the shared transform and write the packed sums back to the body record. |
| Velocity pass | Skip both displacement accumulations. Later impulse changes can affect the next step through velocity. |

**How to check**  
Log the body record immediately before and after propagation for every position pass. Check `Σ h vᵢ` against both packed displacement and transform delta before adding the initial world position.

- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L489–511](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L489-L511) · Read velocities and locks
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L523–535](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L523-L535) · deltaPThisStep
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L555–561](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L555-L561) · Transform delta
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L613–647](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L613-L647) · Packed and transform stores

<a id="rec-rotation"></a>

### 08 · Keep rotational travel separate from spin

PhysX advances orientation by ordered quaternion increments while keeping a second sum in solver angular coordinates.

**Reads**  
Solver angular vector a · World square root of inverse inertia S · Angular locks · Current delta quaternion

**Changes or returns**  
Accumulated rotation ΔQ · Packed angular delta

For a dynamic rigid the angular velocity used for rotation is `ω = lockMask(S a)`. For `w = |ω| > 0` the increment is `dQ = (ω sin(wh/2)/w, cos(wh/2))` in xyzw order. The kernel evaluates sine and cosine together and writes `ΔQ ← normalize(dQ × ΔQ)` using quaternion multiplication. The ordering matters when the spin axis changes.

In parallel `curVel2.yzw` accumulates `h a` using the solver vector before the mapping and angular mask. This sum feeds row motion and the later motion-velocity snapshot. Treating that vector as an axis-angle measurement of the final quaternion would mix two different representations.

| Decision | Effect |
|---|---|
| `bodyId >= bodyOffset` | Multiply by `sqrtInvInertia` to recover physical angular velocity before enforcing the locks. |
| Nonzero body slot below the dynamic offset | The kinematic path takes the angular vector directly. |
| `w² == 0` | Leave ΔQ unchanged. Translation can still advance. |

**How to check**  
Record a, S, the lock bits and the ordered quaternion increments. Compare orientations allowing q and −q to represent the same rotation. A terminal spin sample cannot recover that order.

- [`physx/source/gpusolver/src/CUDA/preIntegration.cuh` L266–308](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/preIntegration.cuh#L266-L308) · Angular solver coordinates
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L498–522](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L498-L522) · Angular motion velocity
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L530–558](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L530-L558) · Packed sum and closed-form quaternion increment
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L400–408](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L400-L408) · Compose final orientation

<a id="rec-links"></a>

### 09 · Advance a jaw through its prismatic joint

Articulation integration uses the solved joint rates to rebuild link poses while separately integrating spatial motion for the next constraint evaluation.

**Reads**  
Dirty state · Deferred impulses · Base flags · Prismatic coordinate and rate · Parent pose

**Changes or returns**  
Joint coordinate · Accumulated link pose · Link motion sums and relative rotation

At the position boundary `stepArticulation1TTGS` resolves pending changes before moving links. For a prismatic child `propagateLink<true>` uses `q ← q + h q̇` and the local motion axis times q. Parent and child offsets and the parent transform then give the new world pose. The fixed root can support moving fingers.

For each child the kernel forms the rotation relative to `mPreTransform`, choosing a nonnegative quaternion w. It also adds `h × mMotionVelocity` to `mDeltaMotion` and `mPosMotionVelocity`. The source explains that differencing successive world positions accumulated more numerical noise. These integrated spatial terms and the explicitly propagated link pose have different roles.

| Decision | Effect |
|---|---|
| `stateDirty` and `eHAS_IMPULSES` | Average and propagate link contributions before flushing the pending velocity changes. Other dirty states still trigger the flush. |
| `eFIX_BASE` | Skip the free-root update and continue to child link 1 and beyond. |
| Free base | Advance root pose and root motion sums before propagating children. |

**How to check**  
Sample each jaw’s coordinate and rate after the flush, joint axis, parent pose and new accumulated pose. Check `Δq = h q̇` per position pass. Link velocity alone cannot identify the responsible joint or contact row.

- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3925–3967](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3925-L3967) · stepArticulation1TTGS
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3969–4004](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3969-L4004) · Child pose and motion sums
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2553–2564](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2553-L2564) · propagateLink · prismatic
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2648–2657](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2648-L2657) · Parent-to-child composition

<a id="rec-snapshot"></a>

### 10 · Capture motion before the velocity iterations

The first body writeback converts accumulated position-pass motion into an average over the whole step.

**Reads**  
Packed linear and angular deltas · `invDtF32` · Dynamic start offset

**Changes or returns**  
Two entries in `motionVelocityArray` per dynamic

After the position loop the scheduler launches `concludeBlocksTGS` and then the body snapshot. `writeBackBodiesTGS` reads the accumulated channels and multiplies by `1/H`, distinct from `stepInvDtF32 = 1/h`. Thus `v_motion = Σ h vᵢ / H`, and the angular entry is the analogous average in solver coordinates. The current velocity fields survive separately.

Two misleading code fragments deserve attention. The proposed last-position velocity blend in propagation is commented out. The coefficient reset in `concludeContactBlockTGS` is behind `#if 0`. Neither fragment modifies a contact in this source.

| Decision | Effect |
|---|---|
| `a < numDynamicBodies` | Read the body with the dynamic offset and write both motion vectors. |
| Contact or articulation contact in conclude | Both reach the empty active contact function. The 1D branch calls its own conclude routine. |

**How to check**  
Compare the snapshot with the integrated sums divided by H and separately record the instantaneous velocity at this boundary. All three records are needed to distinguish averaging from a later impulse.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L165–171](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L165-L171) · Substep and full-step reciprocals
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1473–1513](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1473-L1513) · Conclude and snapshot launches
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L218–226](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L218-L226) · Conclude dispatch
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L595–624](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L595-L624) · concludeContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L566–586](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L566-L586) · Inactive velocity blend
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L231–271](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L231-L271) · writeBackBodiesTGS

<a id="rec-final"></a>

### 11 · Revise momentum after the pose has been accumulated

Velocity passes can retain, increase or withdraw contact impulse at a fixed pose.

**Reads**  
Existing λ · Working velocity · Stored displacement · `minPen = 0`

**Changes or returns**  
Endpoint solver velocity · Terminal contact impulse · Separate friction writeback

The position phase used `minPen = −PX_MAX_F32`. In the velocity phase the extended solver floors `separation + deltaBias` at zero, with target motion already included. The ordinary solver floors its geometry term before subtracting target motion. For a zero target, negative overlap no longer enters this term as a negative separation. Relative velocity, positive gaps, friction, the impulse already present and articulation rows still matter.

With no further position advance, a change in velocity alters ending momentum while preserving earlier travel. `writeBackBlock` follows the velocity loop. Both contact types export the current per-point λ when a writeback slot exists. Adding λ from every iteration would repeatedly count retained impulse.

| Decision | Effect |
|---|---|
| `Δλ < 0` | Undo part or all of the prior normal response within the projection limits. Previously accumulated motion remains. |
| `solveArticulationContactLast` | Use two configured internal passes around partition solving. Otherwise solve partitions then use a single internal pass. |
| `forceWritebackOffset == 0xFFFFFFFF` | Skip the per-point scalar buffer write. Friction patch writeback has a separate call. |

**How to check**  
Trace `λold`, `λnew`, bias, target and normal speed at every visit. Compare the last λ with the normal buffer and the signed changes with the body response. A final contact scalar cannot reconstruct the ordering.

- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1284–1289](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1284-L1289) · Initial minimum separation
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1524–1583](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1524-L1583) · Velocity pass order
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L481–498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L481-L498) · Extended separation floor
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L273–285](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L273-L285) · Ordinary separation floor
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1668–1673](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1668-L1673) · Final constraint writeback
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L137–151](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L137-L151) · Contact writeback dispatch
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L648–673](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L648-L673) · writeBackContactBlockTGS

<a id="rec-writeback"></a>

### 12 · Commit rigid pose and endpoint velocity

The rigid integration kernel consumes the accumulated transform and the final solver velocities through separate inputs.

**Reads**  
Motion snapshot · Current solver velocities · Transform delta · Locks and sleep state

**Changes or returns**  
World mass pose · Linear and angular velocity · Sleep data

`integrateCoreTGS` maps final angular velocity through S, applies locks, and gives the sleep calculation both endpoint and motion data. In the motion path it masks the angular snapshot, maps it through S and limits this local magnitude to `1e7`. The stored quaternion was already integrated earlier.

For a body allowed to move the kernel commits `p₁ = p₀ + Δp` and `Q₁ = normalize(ΔQ × Q₀)`. The output arrays separately receive the resulting pose and velocities. On ordinary host readback the worker copies those arrays into the body core. Linear momentum is `m v₁`, whereas `m Δp/H` describes the sampled travel average. They can even imply opposite changes relative to the incoming state.

| Decision | Effect |
|---|---|
| `sleepCheck` returns true for freeze | Skip adding the accumulated transform. Inspect sleep state before inferring travel from solver motion. |
| A final lock bit is set | Mask the corresponding endpoint component. |
| Previous-velocity storage enabled | Preserve the previous values for acceleration queries before replacing the GPU body velocities. |

**How to check**  
Compare the pre-commit transform delta, freeze result, output pose and endpoint velocities. Test the sum of position increments against COM displacement before attributing any gap to solver error.

- [`physx/source/gpusolver/src/CUDA/integrationTGS.cu` L78–114](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integrationTGS.cu#L78-L114) · integrateCoreParallelLaunchTGS
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L354–375](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L354-L375) · Endpoint velocity conversion
- [`physx/source/gpusolver/src/CUDA/integration.cuh` L376–409](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/integration.cuh#L376-L409) · Sleep decision and pose commit
- [`physx/source/gpusolver/src/PxgContext.cpp` L619–646](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L619-L646) · PxgPostSolveWorkerTask

<a id="rec-link-output"></a>

### 13 · Finish the jaw without a second joint advance

TGS retains the integrated prismatic coordinate while allowing outstanding impulses to change the reported joint rate.

**Reads**  
`!mIsTGS` · Joint positions and rates · Dirty state · Fixed-base flag

**Changes or returns**  
Joint position, velocity and acceleration arrays · Resolved link velocities

The GPU context passes `!mIsTGS` as the joint integration switch. With TGS, `computeAndEnforceJointPositions` handles revolute and spherical cases. The prismatic jaw keeps its position from the substeps. Any outstanding dirty velocity state is flushed before joint export. The acceleration includes `(q̇final − q̇unconstrained)/H` in addition to the existing joint acceleration.

The function named `conserveMomentum` gates its correction on a floating base. For this fixed gripper that correction is bypassed. Plate plus fingers are an open subsystem because the base and actuators can exchange momentum with it.

| Decision | Effect |
|---|---|
| `integrateJointPositions` true | The alternative update calls `updatePoses` at this stage. |
| `eHAS_IMPULSES` remains set | Propagate deferred link impulses before the final flush. |
| `fixBase` true | Skip the floating-base momentum correction. |

**How to check**  
Compare jaw coordinates after the last position pass and at export. Log final rates before and after the dirty flush. To close a whole-system momentum balance also measure the base reaction and external loads.

- [`physx/source/gpusolver/src/PxgContext.cpp` L578–586](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L578-L586) · updateBodies arguments
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3103–3109](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3103-L3109) · Integration template selection
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2994–3034](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2994-L3034) · updateBodiesInternal
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2467–2502](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2467-L2502) · computeAndEnforceJointPositions
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L2774–2795](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L2774-L2795) · conserveMomentum

<a id="rec-observe"></a>

### 14 · Read the 835–840 µs split in the logs

In PASSES frame 20, three velocity settings produce identical plate and jaw poses but different plate momentum.

**Reads**  
V5 PASSES modes 1, 8 and 64 · `BITS` frames 19 and 20 · Mass and local COM transform

**Changes or returns**  
Pose-word comparison · Endpoint velocity · Change of x momentum

Frame 19 ends at 835 µs. The driver sets the plate’s requested velocity count for the next 5 µs, keeps 64 position iterations and restores one velocity iteration at 840 µs. Compare the seven pose words after `BITS 20 … pose` for each of plate, link7 and link8. All 21 words match across these three runs.

In mode order 1, 8, 64, plate endpoint x velocity is `0.807104, 0.610477, 0.307443 m/s`. Computing `m(vx₂₀ − vx₁₉)` gives `+0.321456, +0.077638, −0.298124 N·s`. The sign of momentum change flips while the endpoint pose stays identical. This directly tests the observable distinction. It does not isolate a particular contact or prove identical internal trajectories.

| Decision | Effect |
|---|---|
| Comparing poses | Read the actor position and quaternion bit patterns exactly. For COM travel first compose `actorWorld × massLocal` at each endpoint. |
| Comparing momentum | Decode the following three words as linear velocity. Use the mass from the initialization record. |
| Determining executed passes | Use matching PASSROW iteration traces. The two getter phases alone establish requested actor counts. |

**How to check**  
Reproduce from each `original_10-<mode>.log` and cross-check frame 20 in `steps.csv`. Exact endpoint agreement supports the split. Direct proof of the internal path needs the substep sums, phase-boundary snapshot and final velocity stores.

- [`physx/source/physx/src/NpRigidDynamic.h` L39–51](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/physx/src/NpRigidDynamic.h#L39-L51) · getGlobalPoseFast

<a id="weighted"></a>

### 15 · Reconstruct travel from impulse timing

An impulse affects final momentum once. Its influence on this step’s translation also depends on how many position passes are left.

**Reads**  
Incoming centre velocity v₀ · Body mass m and full interval H · Per-pass signed X increments · P position passes and final velocity pass

**Changes or returns**  
Estimated centre travel · Estimated outgoing momentum · Residual against independent pose and velocity samples

For a constant-mass free body, write each position-pass velocity as the incoming velocity plus all accepted velocity increments so far. Sum these velocities times h = H/P. An impulse at position pass i, counting from 1, appears in P − i + 1 of the motion samples. Its contribution to X displacement is (H/m) × (P − i + 1)/P × ΔJₓ. Entry adjustments receive full weight. A velocity-only pass receives zero displacement weight. All accepted increments retain unit weight for the final momentum sum.

This is a reconstruction for the sampled X motion in this fixture. It uses the measured impulses in their actual order. Removing a row would change subsequent impulses. Large opposing terms in the reconstructed travel are algebraic contributions to a sum, not excursions along trajectories the bodies travelled separately.

The plate’s local centre is offset from the actor origin. Convert each boundary pose to xCOM = xActor + R(q) × localCOM before taking the difference. Jaw travel uses fixed-axis prismatic motion. Endpoint rounding and the difference between reconstructed velocities and stored joint motion appear explicitly as a residual. The translational formula does not apply directly to rotations.

| Decision | Effect |
|---|---|
| First position pass | The increment can affect all position intervals. |
| Last position pass | Only one interval remains. Its weight is 1/64 here. |
| Velocity iteration | Change end momentum. The motion samples used for this pose have already been accumulated. |
| Independent pose edit or locked axis | Track the edit, projection or missing reaction separately. It can leave a large residual if omitted. |

**How to check**  
Compare measured and reconstructed travel rather than forcing them to agree. In particular, final velocity times H is not a measurement of travel.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L494–518](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L494-L518) · Velocity and stored impulse changes

<a id="react-support"></a>

### 16 · What sets the friction budget?

The GPU link contact solver can allow friction even when its current normal rows sum to zero.

**Reads**  
P.normalForce · N·s · P.contactCount · N.newForce · N·s · A.staticFrictionCof

**Changes or returns**  
minNormalForce · N·s · F.accumulatedNormalImpulse · N·s · F.maxFrictionImpulse · F.maxDynFrictionImpulse

For a patch of `m` points, let `H` be the whole simulation step, `g = separation − restDistance` and `v` the signed initial normal speed. During preparation the ordinary contact branch estimates `Eᵢ = max(0, (target − g/H − v) Kᵢ)`, where `Kᵢ = 1/(response + cfm)` for positive response. This uses the bounce-adjusted target before kinematic target corrections. The probe’s `P.normalForce` runs up as points are prepared. Take the last value once per patch.

Each extended solver visit starts its normal sum at zero. It adds the new accumulated impulse for each point and then sets `S = max(Σ N.newForce, 0.25 Σ Eᵢ/m)`. This lower bound changes the allowance available to friction. It adds no extra impulse to the normal velocity update or the point report. The estimate precedes the normal solve’s penetration-speed and impulse caps.

The two per-anchor thresholds are `A.staticFrictionCof × S` and `F.dynamicFrictionCof × S`, both in N·s. The coefficients already include the anchor-count factor. A positive budget permits a correction, while actual demand comes from tangential motion and error.

| Decision | Effect |
|---|---|
| `contactCount == 0` | Clear both row counts and return before averaging. |
| `restitution < 0` | Compliant-contact preparation replaces the ordinary multiplier. Reuse the measured cumulative estimate. |
| `numFrictionConstr != 0` | Form the friction thresholds from the raised sum. The rigid-only TGS block uses its current normal sum directly. |

**How to check**  
Compare F.accumulatedNormalImpulse with the sum of N.newForce from the same batch, lane and visit. A positive difference can be the preparation floor. It cannot be explained by adding all earlier visits.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L773–829](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L773-L829) · setupFinalizeExtSolverConstraintsBlock · estimate
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L846–865](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L846-L865) · minNormalForce and coefficient scaling
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L409–418](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L409-L418) · solveExtContactBlockTGS · row counts
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L515–531](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L515-L531) · solveExtContactBlockTGS · support
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L287–309](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L287-L309) · solveContactBlockTGS · rigid bodies

<a id="react-anchors"></a>

### 17 · Which points can stick?

The solver attaches up to two friction anchors to a patch and can carry their local coordinates across frames.

**Reads**  
Contact points and rest distance · Previous anchors and broken flag · Body frames · Friction flags

**Changes or returns**  
Local anchors for both bodies · P.anchorCount · rows · A.totalFrictionConstr · F.biasCoefficient · s⁻¹

A normal manifold may contain many points. For friction, PhysX first attempts to match a previous patch. It checks that the patch survived, that the old anchor count fits this contact set, and that the normals agree in both frames. `pointsAreClose` measures absolute separation projected on the old normal. Tangential drift can therefore survive the match and drive a restoring correction.

Growth admits points with separation strictly below `frictionOffsetThreshold + restDistance`. A second point must be more than `1e−8` squared scene units from the first. In metre units that means more than 0.1 mm. Later candidates can widen the span. Two matched anchors survive unchanged if four times their squared span reaches the squared diagonal of the current point bounds. Each anchor is expressed in both local frames.

New rows start with zero accumulated impulse. Memory resides in the anchor geometry. In J577 the deceptively named `P.anchorCount` counts solver rows, as does `A.totalFrictionConstr`. One or two anchors give two or four tangent rows. An optional twist row makes three.

| Decision | Effect |
|---|---|
| `eDISABLE_FRICTION` | Skip cache matching and growth. Normal contacts can remain. |
| `eDISABLE_STRONG_FRICTION` with friction enabled | Build fresh anchors, use zero error gain and retain velocity friction. |
| `aCount == 2` | Multiply both friction coefficients by 0.5 for each anchor pair. |

**How to check**  
Count F records within one visit, then check the odd row bit separately. A reused anchor need not coincide with a currently reported normal point.

- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L661–689](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L661-L689) · processFrictionPatch
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L222–265](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L222-L265) · getFrictionPatches
- [`physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh` L145–152](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/constraintPrepShared.cuh#L145-L152) · pointsAreClose
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L73–177](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L73-L177) · growPatches
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L652–669](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L652-L669) · setupFinalizeExtSolverConstraintsBlock · row counts
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L694–695](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L694-L695) · friction error gain
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L948–976](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L948-L976) · first tangent row

<a id="react-pair"></a>

### 18 · Resolve two tangent directions at one anchor

Each F record holds two signed trial impulses computed from the same pre-pair velocity.

**Reads**  
A.contactHeaderBiasCoefficient · A.ref0 and A.ref1 · F.normalVel0/1 · m/s · F.error0/1 · m · F.targetVel0/1 · m/s

**Changes or returns**  
F.velMultiplier0/1 · kg · F.totalImpulse0/1 · N·s

Start with the relative linear velocity `v₀ − v₁` and remove its projection along the contact normal `n`. Normalize the remainder as `t₀` when its squared length exceeds `0.0001`. Otherwise normalize `(0,−nᶻ,nʸ)` for `|nˣ| < 0.70710678` or `(−nʸ,nˣ,0)` for the other normals. Then `t₁ = n × t₀`. Both anchors share this basis. A component’s sign follows its prepared direction and may change basis across steps.

For each tangent `t`, the row projects the velocity at the anchor on body 0 minus the velocity at the anchor on body 1. The terms include both angular levers `r × t`, with small components filtered. `F.normalVel0` and `F.normalVel1` are these two tangent speeds. Suffixes identify directions within a pair. They do not identify bodies.

`error = initialAnchorOffsetAlongT − targetVel × elapsedTime + projected relative motion`, including both rotational increments. `B = F.biasCoefficient` is `1/h` for strong friction, with `h` the TGS position substep. `B` vanishes when strong friction is disabled. `M = A.contactHeaderBiasCoefficient / (ref0 × response0 + ref1 × response1 + cfm)` is a separate, relaxed effective mass. The trial is `C = appliedForce − (B × error − targetVel) M − normalVel M`. A displaced anchor can therefore demand impulse at zero slip.

| Decision | Effect |
|---|---|
| `ref0 × response0 + ref1 × response1 <= PX_EPS_REAL` | Set the corresponding multiplier to zero. |
| `b0.isKinematic` or `b1.isKinematic` | Subtract body 0’s prescribed anchor speed or add body 1’s to the row target. |
| `i += 2` | Compute both trials before changing velocities. A later anchor sees the first pair’s updates. |

**How to check**  
Replay the two scalar trials from F. The earlier A velocity also precedes normal corrections, so it cannot stand in for F.normalVel0/1.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L869–896](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L869-L896) · tangent frame
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L898–953](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L898-L953) · anchor levers and target
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L981–1035](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L981-L1035) · second tangent row
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L535–577](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L535-L577) · solveExtContactBlockTGS · response
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L579–617](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L579-L617) · solveExtContactBlockTGS · trial and update

<a id="react-breakaway"></a>

### 19 · Test sticking and breakaway as a pair

Breakaway uses the length of the two-dimensional trial impulse, so clipping one component at a time gives a different answer.

**Reads**  
F.appliedForce0/1 · old N·s · F.totalImpulse0/1 · trial N·s · F.maxFrictionImpulse · N·s · F.maxDynFrictionImpulse · N·s

**Changes or returns**  
F.ratio · F.newAppliedForce0/1 · N·s · F.deltaF0/1 · N·s · frictionHeader.broken

Let `C = (totalImpulse0, totalImpulse1)` and `L = √(C₀² + C₁²)`. The strict comparison is `L > maxFrictionImpulse`. Equality stays inside the static disk. The solver accepts `C` inside the disk. Outside, it preserves the direction and applies `ratio = min(maxDynFrictionImpulse, L)/L`.

The new pair is `C × ratio`. The actual signed velocity-changing increment is `deltaF = newAppliedForce − appliedForce` on each axis. It can reverse part of a previously applied impulse. For a fixed anchor and fixed basis over a step the signed increments telescope to the last total, up to rounding. Summing the successive totals or absolute increments greatly overstates net transfer.

Within this visit, the solver ORs the clamp decisions from all pairs and any twist row. It stores the result in the header. Writeback can mark the cache broken and prevent its next reuse. The visit starts with a fresh local flag, so a single early break need not survive to writeback.

| Decision | Effect |
|---|---|
| `L <= maxFrictionImpulse` | Use ratio one. Residual slip can persist because each visit applies a relaxed correction and subsequent rows change velocity. |
| `L > maxFrictionImpulse` | Set the break flag even if the dynamic bound leaves the length unchanged. |
| `S == 0` and `L > 0` | The new pair becomes zero. A nonzero previous pair still produces a cancelling increment. |

**How to check**  
Check the strict threshold using unrounded values. A ratio of one alone cannot establish sticking. Compare residual slip, displacement and the final break decision.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L527–542](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L527-L542) · solveExtContactBlockTGS · reset flag
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L587–631](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L587-L631) · paired projection and incremental update
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L664–684](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L664-L684) · twist and broken flag
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L650–672](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L650-L672) · writeBackContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh` L228–239](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L228-L239) · getFrictionPatches · reuse gate

<a id="react-torque"></a>

### 20 · Separate tangential force from twisting moment

Tangent impulses at distinct anchors can cancel in translation and still turn the plate.

**Reads**  
F.deltaF0/1 · N·s · A.normal · unit vector · N.deltaF · N·s · V.imp0.top and imp1.top · N·s

**Changes or returns**  
Net tangent impulse · N·s · Anchor moment impulse · N·m·s · Optional torsional row · N·m·s

For one anchor, the signed incremental vector on endpoint 0 before solver scaling is `p = t₀ ΔF₀ + t₁ ΔF₁`. Endpoint 1 receives the opposite sign. Its ideal moment on endpoint 0 is `r₀ × p` about that centre of mass. Opposite impulses acting at different anchors can create a couple. The solver also filters small lever components and uses inertia-transformed angular coordinates for dynamic rigid bodies.

F omits the world basis and lever arms. J577 V provides another route to the net linear increment for a visit. The GPU’s deferred impulse uses a reversed sign, so `Σp = −V.imp0.top − n Σ N.deltaF = V.imp1.top − n Σ N.deltaF` before endpoint scales. This sum cannot locate each anchor. The angular part in `V.imp*.bottom` includes normals and possible twist, and can be in scaled coordinates.

An optional twist row acts about `n` with radius `ρ = max(minRadius, √(max(0,−minPen) radius))`, using the deepest prepared gap relative to rest. It limits the angular trial against `ρ μₛ S`, then clamps to `±ρ μd S` on breakaway. The linear tangent pair probe skips this row.

| Decision | Effect |
|---|---|
| `aCount == 1` and either torsion radius is nonzero | Append a third row. The solver handles it after the even row count. |
| `patchIndex != 0xFFFFFFFF` on friction writeback | Store each anchor and its final world tangent vector in the separate patch output. This output omits the twist row. |
| `forceWritebackOffset != 0xFFFFFFFF` | The point buffer receives accumulated normal scalars. Its sum alone lacks both shear and leverage. |

**How to check**  
Check that the residual vector is orthogonal to the full A.normal within rounding. Use matching batch, lane and visit. Differencing large nearly cancelling terms limits precision for small shear.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L652–659](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L652-L659) · torsional eligibility
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L1037–1060](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L1037-L1060) · torsional radius
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L505–517](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L505-L517) · normal deferred impulse
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L619–693](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L619-L693) · tangent, twist and deferred impulse
- [`physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh` L645–672](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockTGS.cuh#L645-L672) · writeBackContactBlockTGS
- [`physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh` L15–46](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverBlockCommon.cuh#L15-L46) · writeBackContactBlockFriction

<a id="react-work"></a>

### 21 · How much kinetic energy changed?

Impulse measures momentum transfer, while the energy change depends on the velocity at which that transfer occurs.

**Reads**  
Physical COM velocities and masses · World angular velocities and inertias · Signed impulse increments · Physical step duration H

**Changes or returns**  
Linear momentum · kg·m/s · Angular momentum · kg·m²/s · Kinetic energy change · J

A body receives momentum increment `p` in N·s and angular impulse `ℓ` in N·m·s about its centre. For fixed mass and inertia the kinetic change during an impulse is `p · (v⁻ + v⁺)/2 + ℓ · (ω⁻ + ω⁺)/2`. Include both endpoints when asking how much energy the interaction added to the system. A moving jaw can supply energy to a plate even while relative sliding dissipates energy.

For an isolated row or simultaneous pair with physical impulse vector `d`, relative speed `u` before the update and physical inverse effective mass matrix `W`, the equivalent calculation is `ΔK = d · u + ½ dᵀ W d`. The second term includes cross-coupling between axes. The relaxed multipliers in F include solver gains and softness. They cannot substitute for that matrix. A normal recovery target or strong-friction displacement target can generate velocity even at zero original relative speed.

For an endpoint audit use `K = ½ m |vCOM|² + ½ ω · Iworld ω` at both times. Sum every moving link for a system balance and include effects such as motor work, restraints and damping. Equal and opposite impulses can leave total momentum unchanged while changing kinetic energy. `p/H` gives a step-average force and says nothing about peak force.

| Decision | Effect |
|---|---|
| Position iteration | The solver updates velocities, then advances the pose using substep time. Later corrections can partly undo speed after displacement has accumulated. |
| Velocity iteration | A final velocity revision can change the reported kinetic energy without replaying the completed position substeps. |

**How to check**  
Use physical angular velocities. A rigid endpoint’s internal A or V angular vector may be inertia-scaled. F, J and M alone cannot close a full work balance or assign a unique energy cost to bias.

- [`physx/source/gpusolver/src/CUDA/solver.cuh` L488–517](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L488-L517) · solveExtContactBlockTGS · bias into velocity
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L579–617](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L579-L617) · tangent error into velocity
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3969–4003](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3969-L4003) · stepArticulation1TTGS · accumulated pose
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3232–3245](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3232-L3245) · updateBodiesLaunch_Part2 · velocity and pose

<a id="react-transfer"></a>

### 22 · Follow the impulse from the plate into the jaw

The contact solver changes both endpoint velocities locally and passes the link impulse through the articulation.

**Reads**  
A.ref0, A.ref1 · R.deltaRALin/Ang and deltaRBLin/Ang · N.deltaF, F.deltaF0/1 · Link spatial response

**Changes or returns**  
V.linVel and angVel · solverBodyVelPool · deferredZ · eHAS_IMPULSES and eVEL_DIRTY

A unit impulse applied to a jaw acts on a mechanism. The extended row uses the link’s world spatial response matrix. An off-centre linear impulse can change linear and angular velocity together. For a dynamic rigid plate, the GPU instead represents the angular row with the square root of inverse inertia. Pair each angular lever with its own solver velocity coordinates.

For each normal increment the solver adds the endpoint’s signed response vector times `N.deltaF`. J577 R captures those normal response vectors after multiplication by `ref0` or `ref1`. Do not multiply them by the same factor again. Tangent rows fetch their own responses. After the batch, a rigid endpoint writes its velocity pool, while the link path records a deferred spatial impulse and marks the articulation dirty.

The J577 V print precedes the final scaling of the deferred impulse by independent linear and angular factors and the corresponding reference factor. Propagation combines pending impulses and updates coupled velocities. A later internal joint row sees the result along its own axis, including any intervening corrections.

| Decision | Effect |
|---|---|
| `!igNodeIndexA.isArticulation()` or the matching B guard | Store that rigid endpoint’s linear and transformed angular velocity. |
| Articulation endpoint | Write the link slot in deferredZ and mark the affected slab and articulation for propagation. |
| `stateDirty & eHAS_IMPULSES` during articulation advance | Propagate outstanding link impulses before flushing velocity and advancing the pose. |

**How to check**  
The velocity in V is local to a batch. A change in plate momentum over a full step includes both jaws and any other forces. A change in jaw speed also includes joint and base reactions.

- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L37–52](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L37-L52) · createPxgSolverExtBody · link
- [`physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu` L89–125](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L89-L125) · createImpulseResponseVector · rigid body
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L501–515](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L501-L515) · solveExtContactBlockTGS · normal response
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L609–617](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L609-L617) · tangent response
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L687–693](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L687-L693) · deferred impulse scaling
- [`physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu` L893–957](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L893-L957) · rigid and articulated endpoint writes
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3927–3937](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3927-L3937) · stepArticulation1TTGS · pending impulses

<a id="react-coupling"></a>

### 23 · Read the signed jaw coordinate in J

J reports an internal joint correction projected along a permitted degree of freedom.

**Reads**  
J.linkID and dof · J.isTGS, isVelIter, elapsedTime · J.j577pre · m/s · J.jointDeltaP · m · J.response · kg⁻¹ · J.recipResponse · kg

**Changes or returns**  
J.jointV · m/s · J.deltaF · N·s · Parent and child spatial updates

The scene defines two X sliders with local frames rotated 180° about Y. At the authored orientation increasing either coordinate moves the child along world −X relative to the parent. Joint 7 starts positive and closes by decreasing its coordinate. Joint 8 starts negative and closes by increasing it. In the recorded fixture the two child indices are 1 and 2. `dof` is a local index. The mapping comes from the articulation and scene.

The row reads `j577pre = row1 · childV − row0 · parentV` and the corresponding projection of accumulated motions as `jointDeltaP`. These include the lever arms to the joint frames. `response` is the change in joint speed per unit impulse. `recipResponse = 1/(response + cfm)`, so their product can differ from one.

J reports the local speed after its enabled corrections and `deltaF = frictionDeltaF + driveDeltaF + posLimitDeltaF + velLimitDeltaF`. Positive generalized impulse tends to increase joint speed. The prepared response uses parent-positive and child-negative axes, so application multiplies both precomputed velocity responses by `−deltaF`. The deferred parent and child impulse variables use the opposite sign to physical impulses. The mimic correction arrives separately.

With the single GPU pass, partition contacts precede propagation, mimic and the internal J solve. With `solveArticulationContactLast`, a first pass handles mimic, friction, drive and travel before partition contacts. A second pass handles propagation, static rows and the after-static speed limit. Match by the processing flags and solver visit, since GPU print order alone cannot establish timing.

| Decision | Effect |
|---|---|
| `motion == eLOCKED` | Skip this internal degree-of-freedom row. A constrained direction can still transmit a load. |
| `doFrictionDrivePosLimit` | Evaluate friction, drive and eligible travel corrections. The speed branch has its own guard. |
| `doVelLimit == eBEFORE_STATIC_CONSTRAINTS` | J includes the local speed clamp before static constraints. A later row can change speed again. |

**How to check**  
Keep J totals by signed coordinate and step. Do not add the four component increments again after counting J.deltaF, or count J.jointV as a second measurement of the final host velocity.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L255–288](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L255-L288) · setupInternalConstraints · prismatic row
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L320–329](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L320-L329) · row storage
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1653–1690](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1653-L1690) · artiSolveInternalConstraints1T · joint projection
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1769–1786](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1769-L1786) · signed sum
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1478–1498](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1478-L1498) · accumulateLinkImpulsesAndLinkVelocities
- [`physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp` L1336–1380](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgTGSCudaSolverCore.cpp#L1336-L1380) · single and split passes
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L1018–1035](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L1018-L1035) · ArticulationConstraintProcessingConfigGPU
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L636–704](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L636-L704) · propagateRigidBodyImpulsesAndSolveInternalConstraints

<a id="react-drive"></a>

### 24 · Separate motor effort from jaw reaction

A limit on the drive bounds that actuator’s impulse, leaving contact, speed, travel and mimic rows free to respond independently.

**Reads**  
Drive target, stiffness k and damping d · J.dt · s and J.elapsedTime · s · J.appliedDriveImpulse · N·s · J.maxDriveForce · N·s

**Changes or returns**  
J.driveDeltaF · N·s · mDriveImpulse · Updated joint speed · m/s

The fixture authors a force drive on joint 7 with `k = 400 N/m`, `d = 80 N·s/m` and `maxForce = 100 N`. The driver changes the target from open to closed. For positive unit response `R`, the TGS force drive sets `a = h (h k + d)` and `x = 1/(1 + a R)`, using the position substep `h` and whole step `H`.

With initial error `e = targetPosition − q`, target speed `w`, local speed `u`, elapsed time `t` and projected motion `Δq`, the trial accumulated impulse is `D* = D + x [h d w − a u + h k (e − (H − h) w − Δq + t w)]`. Here `D` is the drive accumulator read for this visit. Legacy joint friction, when active, has already changed `u`. An acceleration drive uses a different mass normalization.

On the ordinary clamp path `D′ = clamp(D*, −Dmax, Dmax)` and `J.driveDeltaF = D′ − D`. The field `J.maxDriveForce` reads the prepared impulse bound. With `eDRIVE_LIMITS_ARE_FORCES`, 100 N over a 5 µs step permits 0.0005 N·s of accumulated motor impulse on this coordinate.

| Decision | Effect |
|---|---|
| `eDRIVE_LIMITS_ARE_FORCES` clear | Use the configured maximum directly as an impulse bound. |
| `maxImpulse > 0` from the separate actuator effort model | Use clampDriveImpulse with speed, resistance and external effort. The per-substep branch can reset the local drive baseline. |
| `isTGS && isVelIter` | Use the previous accumulated drive impulse as the trial. The ordinary in-bounds drive then issues zero increment. |

**How to check**  
Check the prepared J.maxDriveForce, active branch and signed drive increments before converting to average force. A much larger speed-limit impulse does not imply that the motor exceeded 100 N.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L99–106](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L99-L106) · setupInternalConstraints · maximum scale
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L301–320](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L301-L320) · drive setup and accumulator
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L77–110](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L77-L110) · implicit force and acceleration drives
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L181–190](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L181-L190) · computeDriveImpulse
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1709–1743](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1709-L1743) · drive solve
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L279–332](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L279-L332) · clampDriveImpulse

<a id="react-joint-friction"></a>

### 25 · Locate friction inside the joint

The scalar friction impulse resisting slider motion comes from a different law and data source than contact-patch shear.

**Reads**  
J.j577pre and J.recipResponse · J.effectiveDt · s · Joint friction settings · Link bias force

**Changes or returns**  
J.frictionDeltaF · N·s · mAccumulatedFrictionImpulse · Joint speed passed to travel limits

The legacy branch computes a bound `B = |link.mBiasForce| × deprecatedFrictionCoefficient × h` during preparation, using the engine’s spatial-vector magnitude. At each TGS visit it starts the friction baseline at zero, applies `clamp(−u × recipResponse, −B, B)` and changes joint speed before the drive. The stored legacy friction value is not reused as the next TGS baseline.

The newer branch acts after the drive. Scale the static effort, dynamic effort and viscous coefficient by `J.effectiveDt`, obtaining `S`, `D` and `c`. Given current local speed `u` and previous joint friction impulse `f`, try `f* = f − u × recipResponse`. If `|f*| > S`, clamp it to `±(D + c |u|)`. Apply the difference from `f` and accumulate it. For a prismatic axis `S` and `D` are N·s and `c |u|` is also N·s.

J records the increment but omits the model coefficients. A zero increment can mean zero demand, zero allowance, unchanged accumulation or a skipped operation. Neither jaw’s contact normal sum sets these limits directly.

| Decision | Effect |
|---|---|
| `!doFrictionDrivePosLimit` | Skip this friction and drive block. |
| `staticFrictionImpulse != 0 \|\| viscousFrictionCoefficient != 0` | Use the newer model. Dynamic effort alone does not select it. |
| `isTGS && isExternalForceEveryStep && !isVelIter` | Use the short dt and a zero local baseline for newer friction. Otherwise scale efforts by the whole step. |

**How to check**  
Keep F.deltaF0/1 in the contact basis and J.frictionDeltaF on the slider axis. A zero in one channel gives no bound on the other.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L130–141](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L130-L141) · deprecated coefficient scaling
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L223–229](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L223-L229) · transmissionForce
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1663–1707](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1663-L1707) · artiSolveInternalConstraints1T · friction selection
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1743–1753](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1743-L1753) · newer friction solve
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L163–169](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L163-L169) · computeFrictionImpulse

<a id="react-limits"></a>

### 26 · Tell a travel stop from a speed clamp

The travel row checks current and predicted position, while the speed row can react anywhere along the stroke.

**Reads**  
J.jointDeltaP · m · J.maxJointVel · m/s · J.doVelLimit · J.isVelIter · J.recipResponse · kg

**Changes or returns**  
J.posLimitDeltaF · N·s · J.velLimitDeltaF · N·s · J.jointV · m/s · Optional L record

For a limited axis, preparation stores `q − low` and `high − q`. At a visit let `d = jointDeltaP` and `u` be speed after friction and drive. Current clearances are `l = q − low + d` and `r = high − q − d`. The predicted values are `l + h u` and `r − h u`. The low side has priority. A predicted crossing from inside targets `−l/h` or `r/h`. An existing violation in a position iteration scales that recovery speed by the articulation bias coefficient.

Project the accumulated low impulse to `≥ 0` or the high impulse to `≤ 0`. Apply only the difference. When neither side supplies a target, the helper can release accumulated support toward zero without reversing velocity. Existing violations skip the positional recovery target during velocity iterations.

For the before-static speed branch, let `u` now include any travel correction. The solver sets `u* = clamp(u, −maxJointVel, maxJointVel)` and issues `(u* − u) × recipResponse`. J prints the assigned local target `u*`. The spatial response of the mechanism and any later constraints determine the actual velocity.

| Decision | Effect |
|---|---|
| `motion == eLIMITED` and position processing enabled | Call computeLimitImpulse. A free axis can still encounter a speed cap. |
| `doVelLimit == 1` and `\|u\| > maxJointVel` | Apply the speed correction in J before static rows. At equality issue zero. |
| `doVelLimit == 2` | Recompute speed after static constraints with a propagated parent correction. Read the separate L event. Value zero skips the speed branch in this pass. |

**How to check**  
For the before-static branch recover the pre-clamp speed as J.j577pre plus J.response times the friction, drive and travel increments. A large speed correction with no travel impulse is possible far from either stop.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L293–298](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L293-L298) · limit clearances
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L352–411](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L352-L411) · computeLimitImpulse · prediction and lower side
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L414–471](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L414-L471) · upper side and release
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L885–892](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L885-L892) · VelLimit
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1755–1786](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1755-L1786) · travel and before-static speed
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1801–1866](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1801-L1866) · after-static speed

<a id="react-mimic"></a>

### 27 · Why can both jaws receive the same signed impulse?

M couples two slider coordinates through a gearing equation and can redistribute motion even when only one jaw has a drive.

**Reads**  
M.linkA, linkB, gearRatio G · M.qA, qB, offset · m · M.qADot, qBDot · m/s · M.mimicJointRecipEffectiveInertia · kg⁻¹ · M.dt and recipDt

**Changes or returns**  
M.jointImpDofA · N·s · M.jointImpDofB · N·s · Paired pending joint impulses

The constraint is `C = qA + G qB + offset = 0`. Its speed is `s = qADot + G qBDot`. The GPU fetches current speeds with `pxcFsGetVelocity`, so M and J need not see the same local speed. `r = rAA + G(rAB + rBA) + G² rBB` is the inverse effective inertia along the coupled direction. Off-diagonal terms describe the response on one coordinate to a unit impulse on the other.

PhysX computes `λ = −(s + erp C × recipDt)/(r + cfm)` and issues `jointImpDofA = λ` and `jointImpDofB = G λ` in a single operation. Each value is an increment. In this fixture A is link 2 and B is link 1. With unit positive gearing, equal signed impulses correct the sum of coordinates. The intended mirrored movement has opposite signed speeds. This is one constraint acting on two coordinates.

For positive natural frequency `ω` and damping ratio `ζ` in the soft position branch, `k = ω²/r`, `d = 2ωζ/r`, `cfm = 1/[h(h k + d)]` and `erp = h k/(h k + d)`. The M biasCoefficient field is the supplied gain. The selected branch determines the gain actually used.

| Decision | Effect |
|---|---|
| `isVelocityIteration` | Use zero ERP and zero softness. Remove relative constraint speed using `−s/r`. |
| `naturalFrequency <= 0 \|\| dampingRatio <= 0` in a position iteration | Use the supplied biasCoefficient and zero softness. |
| Both parameters positive in a position iteration | Use the compliant coefficients before pxcFsApplyImpulses. |

**How to check**  
Check `jointImpDofB ≈ G × jointImpDofA`. M omits elapsed time and host step. Align by verified solver sequence. Never add the two magnitudes as independent measures of external grip.

- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L2556–2589](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L2556-L2589) · solveInternalMimicJointConstraints · inputs
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L2593–2614](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L2593-L2614) · paired application
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L609–625](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L609-L625) · computeRecipMimicJointEffectiveInertia
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L655–676](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L655-L676) · computeMimicJointImpulses · branch
- [`physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h` L724–743](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuArticulation.h#L724-L743) · compliance and output

<a id="react-readback"></a>

### 28 · Where is the actual parent-to-child load?

The incoming-joint force channel is a six-component reaction in the child joint frame, distinct from J, M and the point impulses.

**Reads**  
mSpatialArticulatedInertia · mSolverSpatialDeltaVel and mSolverSpatialImpulse · External and internal acceleration and bias terms · Child joint pose · Whole step H · s

**Changes or returns**  
linkIncomingJointForce · N and N·m · eLINK_INCOMING_JOINT_FORCE

To measure the load through a jaw joint, use the link’s incoming joint spatial force. Its direction is the force and moment transmitted from the parent to the child. The reported frame is the child joint frame, which differs from world axes and may be offset from the centre of mass. To compare wrenches, rotate both vectors to a common frame and shift the moment to the same origin.

For a non-root link the GPU forms `a = aExt + aInt + solverSpatialDeltaVel/H` and `W = spatialArticulatedInertia × a + ZAExt + ZAInt + solverSpatialImpulse/H`. These are internal spatial vectors with PhysX’s signed bias terms. It then shifts the world result to the joint and rotates it by the inverse child joint orientation. The whole step H is passed to the update, even with many TGS visits.

J and M are scalar impulses along selected joint coordinates. A locked transverse direction can carry force or torque without a corresponding scalar row in J. Normal points alone omit anchor shear and moments. Dividing the drive, speed or mimic sum by H estimates that coordinate’s mean effort. It cannot reconstruct all six transmitted components.

| Decision | Effect |
|---|---|
| `linkIndex == 0` | Report a zero incoming spatial force for the root. This convention cannot measure a fixture load at the base. |
| `isExternalForcesEveryTgsIterationEnabled` | Include the extra external chain term before reconstructing the incoming force. |
| `eLINK_INCOMING_JOINT_FORCE` read requested | Read link-indexed spatial forces through the articulation cache or the corresponding GPU API path. |

**How to check**  
Check whether the incoming-force buffer was actually captured. The source identifies the measurement path. A trace containing only J, F, M and contact reports cannot supply the missing wrench.

- [`physx/source/gpusolver/src/PxgContext.cpp` L574–583](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/PxgContext.cpp#L574-L583) · PxgContext · whole-step body update
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L921–944](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L921-L944) · PxgArticulationCore::updateBodies
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3145–3180](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3145-L3180) · updateBodiesLaunch_Part2 · root
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L3181–3226](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L3181-L3226) · updateBodiesLaunch_Part2 · incoming wrench
- [`physx/source/gpuarticulation/src/PxgArticulationCore.cpp` L1071–1075](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/PxgArticulationCore.cpp#L1071-L1075) · GPU link spatial force read
- [`physx/include/PxArticulationReducedCoordinate.h` L289–300](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/include/PxArticulationReducedCoordinate.h#L289-L300) · PxArticulationCache::linkIncomingJointForce

<a id="axial"></a>

### 29 · Close the jaw momentum balance in world X

The two slider axes in this fixture point along world −X. Transform each joint impulse to world X before combining it with the jaw’s contact impulse.

**Reads**  
Pre-step link velocity and mass · A and V contact velocities and impulse accumulators · M coupling impulses · J drive, friction, position and speed increments

**Changes or returns**  
World X impulse by mechanism · Signed total and independent mΔv · Residual of the link momentum equation

The jaw is endpoint 0. Its contact impulse in X is the negative of the printed V.imp0.top.x accumulator in this fixture. The normal contribution is Σ nₓ × Δλ. The difference between those values is the aggregate contact tangent contribution. Endpoint 1 receives the opposite vector. Recorded reference and mass scales must be checked again before reusing this convention on a different pair.

The joint axes reverse X, so a positive generalized prismatic impulse gives a negative world-X contribution. Apply that sign to the drive, joint friction, position limit, speed limit and that jaw’s own mimic impulse. Include the measured entry change m × (first solver input velocity − incoming host velocity). This captures the difference before the first row, including the upstream speed rescaling.

Mode 0, step 20, left jaw illustrates the cancellation. Contact contributes about −1.61127 N·s in X. The speed limit contributes +1.45073, mimic +0.16072, drive +0.000409 and the entry adjustment −0.000298. The net jaw momentum change is about +0.000300 N·s. The two large contact and speed terms cannot be read as the motor output. This is the free sliding direction only. It does not recover the full parent-joint wrench.

| Decision | Effect |
|---|---|
| Incoming slider speed exceeds the permitted range | The forward dynamics path can reduce the incoming velocities before the contact solver. Compare first row velocity with the previous returned velocity. |
| Contact, mimic and speed limit all active | Sum signed increments on this link in the same direction. Do not add both sides of one constraint to the plate. |
| Need the full six-axis reaction | Use the articulation incoming-joint force interface in a separate capture. This analysis closes only the measured X balance. |

**How to check**  
Validate the sign against speed changes on both links and the host result. The residual is reported in impulse units. In this run series every jaw step closes within 8.1 × 10⁻⁹ N·s.

- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L976–1000](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L976-L1000) · Common velocity ratio
- [`physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu` L1046–1065](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/forwardDynamic2.cu#L1046-L1065) · Apply the incoming ratio
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L505–518](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L505-L518) · Store normal contact impulses
- [`physx/source/gpusolver/src/CUDA/solver.cuh` L618–632](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L618-L632) · Store tangential impulses
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L1761–1787](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L1761-L1787) · Drive and speed increments
- [`physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu` L2590–2622](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpuarticulation/src/CUDA/internalConstraints2.cu#L2590-L2622) · Mimic impulses

<a id="tests"></a>

### 30 · Use a matched intervention to check causality

The same recorded timestep can be replayed with a different correction, friction or joint setting. Compare one variable at a time and retain the incoming state.

**Reads**  
Uninstrumented matched 10 mm runs · Before and after settings · Initial BITS and schedule · Device headers on the paired short captures

**Changes or returns**  
New trajectory under each intervention · Instant of first difference · Which conclusions are local to the interval

For the 835–840 µs comparison, mode 4 writes 0.1 m/s on the plate but the GPU keeps a 3 m/s pair limit. Mode 6 adds a same-value setter that refreshes the GPU data. The right normal sum then drops from 1.263152 to 0.121268 N·s. Mode 3 changed the previous step, so it is not a matched comparison at 835 µs.

In STICK 5 both friction coefficients are set to zero on the three actors at 835 µs. This changes the sequence after the edit. Its difference from baseline is the effect of a rerun. The tangential work in the original run is a different measurement because the normal forces and joint responses also change.

LEVEL 8 rewrites the joint settings at their original values. LEVEL 9 disables the drive and LEVEL 10 expands both speed limits. All compare against the same incoming recorded pose and velocity. The measured impulse is the normal sum on the inferred right patch. An endpoint zero cannot exclude transient support during the position passes.

| Decision | Effect |
|---|---|
| Isolate the final velocity solve | Use the PASSES comparison. It changes the requested count at 835 µs and restores one at 840 µs. |
| Isolate the correction limit | Compare ROW 4 with ROW 6 and inspect the signed device limit. |
| Isolate the drive or slider bounds | Compare LEVEL 8, 9 and 10. Check for interactions using 11 and 12. |
| Isolate contact friction | Use STICK 5 against 0 during the second push. STICK 2 intervenes before the first push. |

**How to check**  
Match the exact incoming BITS, material settings and interval. Do not combine different families as if they were one simultaneous intervention.
