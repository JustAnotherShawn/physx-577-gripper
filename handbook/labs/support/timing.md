# Wall time, saved contacts and the outgoing spin

## Does the system need more real time to catch up?

We changed three independent things. The first two controls leave the arithmetic compiled into each test unchanged. The third changes device code and cannot by itself diagnose a timing issue.

| Experiment | Change | Result |
|---|---|---|
| V1 face-only corner | Same host executable with an optional 20 ms sleep before each of the first 64 synchronous steps | Added 1.3002 s at 1 ms steps and 1.2966 s at 4 ms steps. Every recorded BITS, STATE, CONTACT and SUMMARY row matched the original corresponding run |
| Moving edge on V5 | Two normal launches and one with CUDA_LAUNCH_BLOCKING=1, repeated with and without tracing | Within each build all recorded physics rows matched. V5 wall times were 1.758, 1.722 and 2.159 s. The instrumented executable took 6.481, 6.479 and 39.586 s. All 57,850 device records matched across the three traced runs |
| Add printf inside the GPU solver | Separate compile with two added print statements | All four variants changed at least one bit of a body state and a reported impulse at frame 12. Positions, normals and separations reported for the first impact were unchanged. The largest V5 change in a point’s impulse magnitude on this frame was 0.001601 µN·s |

[Wall-clock controls](measurements/timing.csv) use process durations including startup. This is a synchronization experiment. It is not a performance benchmark. The four corner runs check the host pacing directly. The launch-blocking runs test a different moving-edge scene. Neither test excludes every possible scheduling effect. We did not reproduce a missed frame or find evidence that extra real time heals either outcome. The cause of the smaller compile-dependent numerical changes remains open.

## Why 1 ms can look worse than 4 ms

In the V1 test a projected point starts farther from the opposing surface than the closest geometric pair. PhysX [transforms the saved points at the new pose and updates their separation](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L2251-L2323) before deciding whether to search for new points. The [translation threshold](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/include/cudaNpCommon.h#L315-L387) uses the maximum coordinate displacement in the relative frame. There are also rotational tests and a separate test for excessive lateral displacement. The two boxes translate without rotating before response.

The smallest half extent is 5 mm. A quarter gives the 1.25 mm collision margin. With one contact the threshold is 0.125 times that margin, or 156.25 µm. With two it doubles to 312.5 µm. The test is strict. A new point changes the interval over which the next displacement is measured.

| Simulated step | Nearest point changes before response, ms | True signed gap at start of first response step | Reported gap then | End of response step | Peak sampled overlap through 60 ms |
|---|---|---:|---:|---:|---:|
| 4 ms | 0, 12, 24 | +19.97 µm | +34.25 µm | 28 ms | 21.92 µm |
| 1 ms | 0, 10, 20 | −67.05 µm | +15.66 µm | 30 ms | 86.98 µm |
| 0.125 ms | 0, 9.125, 18.25 | −108.91 µm | +2.16 µm | 31.625 ms | 114.96 µm |

At 1 ms, after nine steps the largest position change is 154.50 µm. After ten it is 171.66 µm. The contact location changes at 10 ms and again at 20 ms. At 20 ms the geometric gap is 100.24 µm but the new reported minimum is 172.29 µm. By 26 ms the shapes overlap by 16.53 µm and the saved point still reports +67.87 µm. At 4 ms the displacement crosses the threshold every three early steps and the last new point arrives at 24 ms, much closer to the geometric collision near 25 ms.

The [frame table](measurements/corner_cache.csv) predicts these changes from the input poses and contact counts. For the 4 ms and 0.125 ms tests it also checks the earlier GPU regeneration flags. At 1 ms the changes are inferred from the contact locations without a device print. Propagating each saved location using the **current** transform agrees to 0.015 µm or better over all 281 reused steps. Using the previous transform misses by at least 17.4 µm on the 1 ms run. The stale part is the choice of point. The calculation of the distance to that point keeps moving.

## Changing only the search distance

Five diagnostic patches apply independently to the pinned 0.6.4 source. They include the V1 face ranking. The original, unchanged V1 and V5 supply 18 reference runs. The 30 additional runs use six time steps for each intervention. The reported time is the end of the first step with a plate impulse. The second value in each cell is peak sampled geometric overlap through 60 ms.

| Rule | 4 ms step (ms / µm) | 1 ms step (ms / µm) | 0.125 ms step (ms / µm) |
|---|---:|---:|---:|
| Double all translation thresholds | 32 / 89.925 | 31 / 106.252 | 31.625 / 117.288 |
| V1 default | 28 / 21.916 | 30 / 86.978 | 31.625 / 114.956 |
| Cancel only the two-point doubling | 28 / 19.656 | 30 / 83.294 | 27.5 / 39.481 |
| Half all thresholds | 32 / 50.597 | 30 / 83.294 | 27.75 / 43.689 |
| Quarter all thresholds | 28 / 19.204 | 27 / 35.481 | 26 / 14.235 |
| Search every step | 28 / 18.002 | 26 / 1.265 | 25.125 / 0.478 |
| V5 with ordinary search | 28 / 1.966 | 25 / 1.239 | 25.125 / 0.313 |

Changing the threshold changes which pose receives the next search. At 4 ms, halving the threshold moves the final search from 24 ms to 28 ms and makes the overlap worse. The fixed-face calculation predicted all 15 first-response step ends for the three illustrated steps and five uniform settings, including the original V1 threshold. It does not predict the subsequent dynamics. The one-to-two-point change was checked separately.

In [48 comparisons](measurements/search.csv), combined rotational and translational kinetic energy never increased between sampled responses through 60 ms. Relative centre velocity never reversed along the original approach direction. A larger impulse can slow motion. An ejection did not follow the delayed response in this free corner fixture. The driven gripper is a different mechanical system. Its first erroneous contact had an empty cache.

The [per-frame table](measurements/search_frames.csv) separates threshold predictions from contact location changes above 1 µm. Locations can repeat even after a new search, particularly for the original and V5 closest points. The every-step test at 0.25 ms shows 89 visible changes in 101 requested evaluations. Only the search rule is controlled. An observable point change is not a count of kernel invocations.

## Where the torque changes

The [pinned source map](engine-path.md) covers the path through collision detection, constraint preparation, the temporal Gauss–Seidel solver and pose integration. The [per-frame measurements](measurements/motion.csv) use the original non-instrumented moving-edge fixture, at −1.5 mm with 4 ms steps.

Only the order of the two stored points changed between V4 and reversed V4. Their logged body states through frame 11 match exactly. The first force step is frame 12. The two geometric records and separations coincide in reverse order. The lower contact receives 51.626 µN·s when solved first and 44.360 µN·s when solved second. Reversing that point order changes the relative pitch at two seconds from 2.389° to 0.821°. With the same upper-first order, extending the lower point to the geometric boundary in V5 gives 2.004°. The first comparison isolates order. The second tests the extension.

The instrumented CUDA solver shows each normal constraint updating the solver’s scaled angular velocities before the next row. Friction acts on the resulting velocities. On each of the four builds we recovered 257 consecutive contact frames, each with 64 position passes and one velocity pass. A solve pass is not a new simulated frame. The first positive normal impulse in frame 12 occurs at pass index 15 in every build. First-pass input gaps and the last accumulated normal impulses agree with the same frame’s callback to within 0.0001 µm and 0.0001 µN·s respectively. These checks compare each traced run to its own callback. A normal-impulse callback does not report the full friction wrench.

The [solver summary](measurements/solver_summary.csv), [frame audit](measurements/solver_frames.csv) and [passes on frames 12, 13, 36 and 37](measurements/solver_steps.csv) are regenerated from compressed logs. Device output and host output arrived interleaved. Three initial parsers lost or split lines. In those cases the archive keeps the initial process record, the PC splice map and the raw shared log. The local verifier reconstructs the two streams, checks every device record, all 500 states and 1,034 BITS lines and matches all reaction counts. It uses elapsed time resets and agreement of gap and impulse to identify the frame, never the adjacent printed host line. Recovered comparisons were made after path masking and line-ending normalization. A diagnostic compile changes the trajectory, so the uninstrumented measurements remain primary.

### The first impulse in two consecutive normal rows

Consider V4, step 12. Its 64 position passes each advance 62.5 µs. At pass index 15 the lower point has a remaining gap of 1.48747 µm and is closing at 30.41052 mm/s. It would close 1.90066 µm over the next substep. Its signed normal velocity is negative. For this rigid contact with zero target speed the update is the bias minus signed speed times the velocity multiplier, subject to the row’s impulse limits. The logged calculation is −0.000409320579 − (−0.0304105189 × 0.0171987265) ≈ 0.000113702 N·s.

The upper point starts this pass closing at 28.000 mm/s. We reconstruct that starting speed by undoing the preceding row’s velocity increment using the two inverse masses and the dot products of the two pairs of scaled angular Jacobians. This gives a coupling of 40.742188 kg⁻¹ for the two unit-dominance bodies. The lower impulse reduces the upper closing speed by 4.632 mm/s. The upper row then sees 23.368 mm/s, which would close 1.46047 µm of its 3.74744 µm gap. Its impulse stays zero for this pass. Reversing the order lets the upper row see the original 28.000 mm/s directly.

The solver has predicted closure over a substep and limited it. It can reduce a previous impulse estimate on later passes within this step. There is no rewind to a previous frame in this calculation. Dividing a single intermediate impulse change by the whole step duration would not give the physical force history.

The [preparation step](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/contactConstraintBlockPrep.cuh#L955-L963) sets each new contact impulse to zero. Across 1,028 contact frames all 1,784 normal rows started at zero. Each later pass received the previous pass’s estimate exactly as printed. V4 finished frame 12 with 690.605 µN·s. Frame 13 began at zero and finished at 196.979 µN·s. Velocity and spin persist. This instrumented fixture has two rigid bodies. See [the articulated solver path](launch.md) for the robot.

## After release

At frame 36, stock and V5 finish with only 0.000222° and 0.000435° of relative pitch. The tip spin along the original pitch axis is 0.300399 and 0.311634 rad/s respectively. The plate spin is nearly identical at 0.306724 and 0.306695 rad/s. Neither run reports any further nonzero normal impulse. Contacts can still be reported within the detection margin through frame 256. At two seconds the separation lower bound is 5.57 mm in stock and 5.60 mm in V5.

The free-flight calculation uses the recorded release states, inertia, gyroscopic update and damping. The smooth model predicts 0.81409° in stock and 2.01919° in V5. Swapping only the tip’s angular velocity along the original pitch axis into the stock calculation gives 1.99641°. Swapping just the poses gives 0.81432°. This is a sensitivity calculation. It does not replay solver substeps. The optional empirical grid fit in the output is a separate diagnostic, fitted to these logs.

At two seconds the relative pitch of stock and V5 is 0.823° and 2.004°. Yaw is −18.056° and −17.742°. The full orientation difference is 18.592° and 18.554°. Smaller pitch does not necessarily imply closer overall alignment. In the [iteration sweep](measurements/alignment.csv), V5 at 32 position and 8 velocity passes gave just 0.095° pitch but 18.704° overall. The two bodies are free to rotate. No alignment constraint was supplied. These comparisons alone cannot establish which release state is physically closer.

Assisted by Codex
