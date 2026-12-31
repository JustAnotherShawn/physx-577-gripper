# PhysX #577 · Why did the plate jump?

**The first contact creates a false penetration. The next one responds to an overlap that now exists in the simulation.** The original 10 mm plate reverses eight times along X in roughly a tenth of a second and exits at 1.341 m/s. The second push removes some of the plate’s kinetic energy even though its impulse is larger. Frames 139–142 exhibit the opposite geometry error, hiding a deep intersection. See [the contact and impulse analysis](launch.md), [the matching geometry records](measurements/jawtrace.csv) and [the full trajectory](measurements/launch.csv).

**A held plate can still be under load.** For this one driven joint with a unit-ratio mimic, the near-static estimate at 5 mm is 1 N per jaw. On the 10 mm V5 test, [the two measured averages](measurements/pinch.csv) over frames 160–200 were 0.999784 and 0.999790 N. The original 9.9999 mm and patched 10 mm grips both first produced normal impulse on frame 144.

The aim is to keep a genuine impact and its torque. Fixing the false hit is only one test. Replaying the same incoming geometry removes the confounding effect of following different trajectories. The fixed poses exercise the original and modified point selection separately. The tests below also check stability on a supporting edge.

**Keep the original speed limits for the geometry fix.** [The speed controls](measurements/limits_test.csv) make the 10 mm drift smaller without correcting the false contact. [Matched restarts](measurements/restarts.csv) test both builds on an already intersecting pose. At 136 the surfaces close at 3.350 m/s. At 139 they are already separating at 2.090 m/s. In the latter case V5 reports the correct depth, yet its standard correction adds 0.645 J of plate kinetic energy in the first step. This artificial start cannot determine a physical rebound. See the [normal speed calculation](measurements/exit_axis.csv) and [controlled recovery measurements](measurements/rates.csv).

At the already separating pose, changing only the plate’s correction limit from 3 to 2 m/s takes the first step’s reported normal impulse from 0.276 N·s to zero. At the closing pose even 0.1 m/s retains a 1.019 N·s reaction. This comparison explains why a speed limit can hide the symptom while also changing valid impacts. We have kept this experiment separate from V5.

## Should it tip?

**A push through the centre of this tip lands at the very end of the fixed edge.** In the ideal upright geometry the tip can remain level, with the top point carrying the entire reaction. Move the push above the edge and balance would require a pulling contact. The tip should turn. Move the push down into the supported part of the tip and the reaction should be able to follow it. This distinction gives a physical test for a contact-generation change.

## Timing and alignment

[Wall-clock controls, cache thresholds and the solver trace](timing.md) explain why the 1 ms approach can respond later than 4 ms. Adding 20 ms of real waiting time before each of the first 64 steps left the full recorded motion unchanged. The separate [source map](engine-path.md) identifies how point order feeds the solver. The measured outgoing spin accounts for most of the pitch difference after release.

[Changing the search distance](measurements/search.csv) altered overlap and reaction time. Cancelling the two-point doubling at 0.125 ms cut peak overlap from 114.956 µm to 39.481 µm. At 1 ms the same adjustment left response time unchanged. The 10 mm gripper failure begins with the first contact search.

## What the 3090 measured

These are peak absolute pitch angles of the tip relative to the plate during a 100 ms load on the fixed dry edge. Height is relative to the tip centre of mass. The nominal support spans −3 to 0 mm. Original is a checked build of the unmodified collision source. Reversed changes only which V4 point goes first. The blank cells have no matching measurement.

| Push height (mm) | Original | V4 | Reversed | V5 |
|---:|---:|---:|---:|---:|
| -3.50 | 121.626313° | 84.807551° | 84.803480° | 56.574063° |
| -3.10 |  |  |  | 9.379939° |
| -3.05 |  |  |  | 1.358585° |
| -3.01 |  |  |  | 0.267846° |
| -3.00 |  |  |  | 0.009420° |
| -2.99 |  |  |  | 0.006567° |
| -2.95 |  |  |  | 0.002575° |
| -2.90 |  |  |  | 0.000494° |
| -2.75 | 99.051496° | 46.733161° | 46.732302° | 0.000236° |
| -2.40 | 79.598262° | 17.716046° | 17.717999° | 0.000193° |
| -2.20 | 74.639436° | 0.000193° | 0.001030° | 0.000129° |
| -1.50 | 49.527173° | 0.000365° | 0.000279° | 0.000236° |
| -0.50 | 14.227672° | 0.000644° | 0.000558° | 0.000386° |
| -0.05 | 2.253470° | 0.013197° | 0.000536° | 0.000451° |
| -0.01 |  |  |  | 0.000129° |
| +0.00 | 0.000000° | 0.018347° | 0.000129° | 0.000086° |
| +0.01 |  |  |  | 0.512259° |
| +0.05 | 2.256303° | 2.271323° | 2.256303° | 2.256303° |
| +0.50 | 14.330182° | 14.328767° | 14.330181° | 14.330181° |
| +1.50 | 36.908879° | 36.908895° | 36.908895° | 36.908860° |

At −3.00 mm the tip settled at 0.00942° under load. Moving the push just 0.01 mm beyond the bottom produced 0.268° and continuing rotation. At the top, moving from 0.01 mm inside to 0.01 mm outside increased peak pitch from 0.000129° to 0.512°. The measured transitions closely follow the physical edges in this fixture.

At −2.75 mm, V4 had enough impulse to stop the approach but too little reach to balance the continuing push. Using just its two positions predicts a pitch speed increase of **0.229046 rad/s** per step immediately after impact. The GPU recorded 0.229046 rad/s between frames 13 and 14. At −2.40 mm, predicted and measured increases were both 0.059538 rad/s to six decimal places. The full edge allows zero in both cases. This comparison uses the near-upright start of the motion. It makes no prediction about the eventual angle.

With V5 at −2.75 mm the lower point carried load on all 25 steps. Over the final ten steps it carried 194.333 µN·s of the 212 µN·s total per step, leaving about 17.667 µN·s for the top point. The effective reaction height was −2.750 mm and the opposing angular impulse was −583.000 nN·m·s. Peak geometric overlap fell from 472.37 to 0.00497 µm. At +0.05 mm both the original and V5 reached about 2.2563°.

Exactly at zero, the top V4 point lay 32.6 nm below the centre of mass. That accounts for the tiny final angular velocity of the impact step. It cannot by itself account for the 0.01835° pose offset. Reversing only the two contacts reduced the offset to 0.000129°. V5 measured 0.000086°. This shows strong sensitivity to point order. It does not identify a particular internal solver iteration as the cause.

See the [mechanical derivation](balance.md), [calculated and observed initial spin](measurements/rotation.csv), [per-run results](measurements/torque.csv), [per-step reactions](measurements/torque_frames.csv) and [release angles](measurements/release.csv).

## Which problems preceded the patch?

Each column below is a separate requested thickness. Values are peak plate travel in millimetres on the original gripper. A dash in the underlying first-deep column means the run never reported contact below −5 mm. These millimetre labels are authoring inputs. The cooked float widths differ slightly.

| OVPhysX | 9.9999 mm | 9.999999 mm | 10 mm |
|---|---:|---:|---:|
| 0.5.11 | 0.00133 | 416.77579 | 0.01791 |
| 0.6.3 | 0.00124 | 109.90439 | 1870.41759 |
| 0.6.4 | 0.00124 | 109.90439 | 1870.41759 |
| V3 | 0.00124 | 0.00088 | 0.00088 |
| V4 | 0.00124 | 0.00088 | 0.00088 |
| V5 | 0.00124 | 0.00088 | 0.00088 |

The near-10 ejection already existed on the oldest release tested. At exactly 9.9999 mm all three held. At **9.999999 mm** 0.5.11 reported deep contact at frame 135 and the later builds at frame 140. At **10 mm** only the newer releases ejected the plate. The [input-specific results](measurements/gripper_history.csv) include scene hashes. The [two-way centre swaps](../original/observations/swap.csv) reproduced the 10 mm outcome across releases. With early centres both 0.5.11 and 0.6.3 drifted 0.01791 mm. With late centres both travelled 1870.41759 mm.

The [earlier loader](https://github.com/NVIDIA-Omniverse/PhysX/blob/4f2103c3a9052906296defb12166753450ef787c/ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/MassProperties.h#L166-L191) and [later loader](https://github.com/NVIDIA-Omniverse/PhysX/blob/da950a3537927784951853c66618036f332ca0ce/ovphysx/ovruntime/source/omni.physx/plugins/usdLoad/MassProperties.h#L178-L203) use different vector arithmetic in mass-property accumulation. A last-bit change in the initial values can expose the pre-existing face-selection fault. The [two SM86 convex kernel stages](history/kernels.csv) had identical recorded code hashes on these three Windows releases. That comparison does not cover the whole SDK.

| Question | What shipped | What changed in local builds |
| --- | --- | --- |
| Corner shifted −0.1 mm in X | All three reported −56.943 mm with about +0.461 mm of geometric clearance | V3, V4 and V5 reported +0.461 mm |
| Initial edge intersection, case 19169 | All three retained 27.36 µm overlap after 500 steps | V3, V4 and V5 ended with about 0.326 µm clearance |
| Unshifted corner, 125 µs steps | The first response step ended at 25.125 ms on all three | Our earlier face-only experiment delayed it to 31.625 ms. V3, V4 and V5 restored 25.125 ms |
| Skewed moving support at −1.5 mm | 0.5.11 tipped 20.06°. Both newer releases held within 0.00058° | V3 tipped 26.43°. V4 and V5 held within 0.00063° |
| Dry fixed edge at −1.5 mm | 0.5.11 tipped 27.47°. Both newer releases tipped 49.53° | V3 tipped 49.53°. V4 and V5 held within 0.00037° |

The newer builds did improve one of these moving-edge tests. That is worth preserving. The same authored scene can load with different poses and inertias between SDK releases. The centre-swap experiment establishes causality in the gripper, and we have not isolated which input differences changed the moving edge. The [source review of 13 release tags](history/README.md) and the public issue contain no evidence of an intentional trade of ejections for stability. 

## What the device trace shows

The original GPU face selection ranked signed distances among candidates admitted by a one-sided tolerance. At the threshold a far face could exclude the near face. The earlier gripper trace showed a +0.991424 mm clearance become a reported −10.991426 mm. Ranking by distance magnitude corrected this, while a separate projection could still overwrite a nearer point.

On the angled edge, the original closest pair was about 2.277 mm below the top. Clipping returned one point near the top at the same separation. That point is valid. During the next calculation the original selected a nearly perpendicular face and skipped clipping. Its two points survived. The face correction clipped again and replaced one point. The instrumented runs compare the original with the face-only change. The [non-instrumented runs](measurements/skew.csv) show V3 also losing the second point.

- V3 protects a closer separated pair and certain intersecting edge pairs from a worse projection. It does not preserve two equally close points in this example.
- V4 retains both distinct pairs when there is one clipped point and both agree on a positive gap, direction and support within tolerance. It recovered the −1.5 mm case. Its two points cover only about 2.277 mm of a 3 mm line.
- Reversed V4 changes one digit controlling which point is stored first. It isolates order sensitivity.
- V5 starts with the clipped point first. It follows the tangent through the closest point to the first exit from either convex hull. It checks the proposed endpoints against all planes, then uses the extended pair in place of the interior pair. If it cannot verify a useful extension it keeps the reversed V4 pair. There are no case names, thicknesses or load values in the patch.

## Preservation and limitations

V5 matched V4 on all 41 gripper trials, 23 centre swaps, six initial overlaps and four stacks. All 18 corner impact timings and first-60-ms peak overlaps matched V4, though only six had identical recorded streams. Six of 61 loaded grasps changed, all tilted about Z. The largest change in peak loaded motion was 1.75 µm. The last frame with contact and the subsequent vertical speed change matched V4 on every loaded grasp.

The broad fixed face stayed within 0.0002° for all three loads on V5. On the moving support at −1.5 mm the original, V3, V4 and V5 reached respectively 0.000575°, 26.43°, 0.000629° and 0.000591° under load. V5 peak overlap was 0.832 µm versus the original 0.783 µm. At two seconds, after release, relative pitch was 2.004° with V5, 2.389° with V4 and 0.823° with the original. That difference merits further work. It does not represent ongoing motion under load.

Tipping outside the support is expected. Its exact angle and penetration are separate questions. At −3.5 mm V5 still reached 467 µm peak overlap while turning. The force plus moment represents a virtual lever outside the tip. The −3 to 0 mm static argument applies to a fixed, dry, upright edge. A moving, rotating support with friction is a different test. The same 0 mm push on the moving fixture produced about 5.70° relative pitch in both V5 and the newer original.

The new path covers a separated single-clip case. It cannot restore general overlapping, multi-point or face-on-face support. The V3 overlap guard can still reduce other contact sets. V5 adds plane scans, warp reductions and a near-parallel cutoff. Performance, other hardware and robustness on different hulls, scales and solver settings remain open. Treat this as a research candidate.
