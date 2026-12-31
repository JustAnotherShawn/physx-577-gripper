# PhysX 577 · Separating the position and velocity errors at sleep

**Two changes fixed different measurements on the RTX 3090.** Keeping the poses together removed a one-step gap. Sending the cleared joint velocities to the GPU stopped a moving link from restarting on its own. Only the combined changes removed both errors on the GPU. The CPU then showed a separate position jump on the first wake step.

## A controlled comparison

Two touching 1 kg spheres moved together at ±0.9765625 mm/s with zero relative velocity. A free prismatic joint guided the left sphere on a fixed base. The right sphere was an ordinary rigid body. There was no motor, external load, friction, gravity, damping or restitution. After the first step we reset the short counters once. Both bodies slept on step 5. We called wakeUp on each before step 32 without commanding motion. The simulation ran through step 39.

Every build used the unchanged COAST577 driver, the same checked stock GPU library and the same CPU and GPU scene definitions. Only the native static core changed. The measured values below are ordered by the original direction of travel, rightward then leftward. A negative gap denotes overlap.

| Changes in the native core | Gap at rest on both processors, µm | GPU kinetic energy after one wake step, nJ | CPU gap after one wake step, µm |
|---|---:|---:|---:|
| Stock | −3.8147 / +3.8147 | 238.419 / 476.837 | −3.8147 / +3.8147 |
| SETTLE, keep poses together | 0 / 0 | 238.419 / 476.837 | 0 / +3.8138 |
| STILL, transfer joint velocities | −3.8147 / +3.8147 | 0 / 0 | −3.8147 / +3.8147 |
| BOTH, apply both changes | 0 / 0 | 0 / 0 | 0 / +3.8138 |

Changing only the velocity transfer first affected the two moving GPU pairs at step 32. It left all CPU measurements unchanged, whether the pose change was present or absent. The velocity transfer alone left the signed gaps frozen in place through sleep. Changing only pose handling first affected step 5. Even from exactly touching positions the GPU resumed the same motion as before.

The rightward GPU pair originally reported a normal impulse of 488.28125 µN·s. Each sphere then moved at 0.48828125 mm/s. In the leftward case the impulse was zero and the joint resumed exactly −0.9765625 mm/s. In both directions the pair's total momentum after waking was exactly that of the link alone before sleep. Both reported zero speed immediately before simulation resumed. The joint velocity update removed both momentum discrepancies.

## Why test a third change

For the leftward CPU pair, BOTH held the geometry exactly through sleep but the spheres moved apart by 3.813766 µm in the first wake step. Their endpoint velocities and reported normal impulse were zero. An older link position paired with the new rigid position would suggest 3.814697 µm of overlap. The difference between that estimate and the measured separation change is less than one nanometre.

The CPU's normal link cache update in `ScSimulationController.cpp` lines 68–76 and 88–119 runs over active articulations. A link entering sleep can miss that pass. The additional SYNCPOSE diagnostic explicitly updates the sleeping articulation's cached shape transforms and bounds using the same update routine. This directly tests the cache hypothesis. The cache contents themselves were not logged.

**The cache update removed that CPU jump.** Only the leftward CPU pair changed relative to BOTH, starting at step 32. All GPU measurements remained identical. In the three-change build all 12 lanes on both processors had zero gap and zero reported impulse at every measured step. Sleeping pairs remained at rest on wake, and the awake controls kept their commanded speeds. All ten control lanes per processor matched stock throughout, including sleep flags and counters.

## What remains open

On the GPU the moving link still reports zero velocity on step 4 while both bodies report awake. The source map in path.md traces the distinction between readiness for sleep and deactivation. This earlier discrepancy needs a separate check. The current tests have a fixed base and no real impact on wake. A further test introduces a floating base, a three-body chain and a commanded collision. The original 10 mm gripper and its earlier impact still require separate validation.

## Reproduction

The six measurement tables below describe the checked static PhysX core at commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. The combined experimental patch is included for inspection. The native build and launch records are outside this release.

- contrasts.csv compares one change at a time. comparison.csv uses stock as the reference for each build. In both tables a blank first difference means all samples matched.
- mechanism.csv uses the previous link position as a diagnostic and infers the speed needed to explain the measured impulse. The raw state and wake inputs are in states.csv and wake.csv. In scores.csv the gap prediction describes the resting geometry.
- sleep-transition.patch combines all three changes for this source revision. Applying it to clean source reproduced the hashes of both files compiled for SYNCPOSE. This is a candidate for simulation testing.

Assisted by Codex
