# A small rotation changes the next push

[Experiment index](../README.md) · Historical simulation notes · C1-Checks

**The RTX 3090 reproduced a loss of rotation in the PhysX GPU solver.** In a steady-spin test, changing the small-angle calculation reduced the average missing angle per 100 µs call from 16.36 to 0.067 microradians. A second test showed why this matters. A difference of just 0.00386° in the orientation entering the seventh call changed whether the plate received a kick in all eight matched pairs.

The original 10 mm face-selection error, the small-angle error and the impulse used to recover from overlap are distinct. The rotation change improved the measured angle while leaving the kick in place. C1 still violates conservation of momentum. These were experimental changes.

## How we checked the missing angle

A recorded plate can end a call almost stationary even after rotating inside it. Measuring the rotation against the final spin during an impact would be misleading. We started with the steady part of SLOW 2, using the five 100 µs intervals with log indices 2 to 6. They have zero reported normal impulse. We computed the relative rotation from successive body quaternions and projected it onto the average angular velocity. The expected value uses the mean of the two endpoint angular velocities times the step duration. This is a close approximation for steady spin.

| Mean per interval | V5 | V5 with small-angle change |
|---|---:|---:|
| Expected rotation | 1,574.319 µrad | 1,574.318 µrad |
| Recorded rotation along spin | 1,557.963 µrad | 1,574.251 µrad |
| Missing rotation | 16.356 µrad | 0.067 µrad |
| Rotation achieved | 98.9611% | 99.9958% |

The first post-contact linear and angular velocity vectors were bit-identical in all three V5 replays, while the orientations already differed. By the end of six SLOW 2 calls, the two orientations were 92.09 µrad apart. On call eight the summed normal impulse changed from 1.06950 to 1.03817 N·s. That is how an orientation change can reach a subsequent impact even when the original kick is unchanged.

### What the GPU actually returned

At about 15.7433 rad/s the half-angle per pass is 15.7433 × 0.0001 ÷ 128, or 1.229945 × 10⁻⁵ rad. The explicit GPU intrinsic gave a sine of 1.217199 × 10⁻⁵. Using both sine and cosine in the quaternion update predicts a 16.316 µrad deficit over 64 equal passes. The first suggested test input of 1.2018 × 10⁻⁵ is slightly different and gave just 4.259 µrad. The distinction matters because nearby inputs can share an output.

The standalone RTX 3090 probe produced identical CSVs across all 5,101 samples with fast math enabled and disabled. Eighteen positive samples from 0.01 to 0.18 µrad returned zero sine. This observation applies to the explicit intrinsics in the tested build. The diagnostic patch uses a short polynomial below 0.01 rad and keeps the original path above it. It changes both the TGS and PGS source sites. The gripper experiments exercise TGS. PGS still needs its own controls.

As a cross-check we selected prior V5 intervals with initial clearance, no reported normal impulse, spin of at least 0.3 rad/s, and endpoint angular velocities differing by at most 0.05% of final spin. We also required the two adjacent probe samples around the half-angle to return the same rotation, so there was no need to guess across a jump. For those 256 intervals the median absolute discrepancy between recorded rotation and smooth rotation was 4.068 µrad. Using the measured GPU rotation gave 0.0142 µrad. The worst case in that subset was under 0.086 µrad. The restriction to clear starts matters. At contact the endpoint speeds can hide substantial motion between them.

### Check the trajectory after the first impact

| V5 replay | Original | With rotation change |
|---|---:|---:|
| SLOW 2, first plate energy | 1.853928 J | 1.853928 J |
| Restart 835/5, peak in first 100 calls | 7.34337 J | 6.77649 J |
| Restart 835/5, plate at 12 ms | 0.20807 J | 0.32084 J |
| Restart 137/5, peak in first 100 calls | 7.28530 J | 6.78939 J |
| Restart 137/5, plate at 12 ms | 0.28352 J | 0.27190 J |

In the ordinary 10 mm grip, first contact remained at frame 135. The first printed state and contact differences were at frame 144. The maximum distance between printed actor positions was 0.373 µm. Peak drift stayed at 0.88 µm, but the maximum speed rose from 44.2 to 106.2 µm/s. A more faithful angle update can change subsequent contacts. An energy change alone cannot tell which post-impact trajectory is physical.

We saved the state after six calls in the later-release build, before the seventh 100 µs call. In parallel we ran the reduced model to the same instant. They differed in plate orientation by 67.42 µrad. The measured plate had rotated 2,085.78 µrad from its initial pose and the model had rotated 2,153.15 µrad. Both had very little spin left at that instant.

We then ran 16 fresh starts on the unchanged later-release GPU build. For each input we chose either the measured or the model value for four quantities. These were the plate centre of mass, plate orientation, jaw positions and all velocities. We compensated the actor origin for the plate’s centre-of-mass offset. The resulting eight pairs differ in orientation by 67.412 µrad. The recorded velocity vectors and jaw positions match exactly within each pair. The reconstructed centres of mass differ by about 5.38 nm because the pose is stored at finite precision.

| Orientation used in the replay | Reported normal impulse on the first call | Plate energy after that call |
|---|---:|---:|
| From the reduced model, eight runs | 0 N·s | Below 2.34 nJ |
| From the measured GPU pose, eight runs | 0.044908–0.044926 N·s | 2.1637–2.1653 mJ |

The low-energy cases stayed below 28 µJ in the first 10 ms. The high-energy cases all exceeded 2.2 mJ in that window. The measured starting states are close to a transition between contact responses. This test does not establish a universal threshold angle.

### The four contact points tell us where to look

Hold the measured speeds, jaw positions and plate centre fixed. The shallower pair of contacts starts about 7.1 and 7.6 µm deep with the model orientation. It starts 17.3 and 17.8 µm deep with the measured orientation. **The impulses that remain in the report come from the deeper pair**, at about 103.4 and 102.9 µm. The two shallower points report zero. A zero ending impulse cannot rule out an earlier push and return within the call.

The all-measured restart reproduced all 39 input pose and velocity words. Its first normal impulse was 0.0449125 N·s, close to 0.0449110 N·s on the continuing run. A new process therefore reproduces the kick without needing the earlier solver history. In the reduced model the same swap of the measured orientation also restores the kick, with the same choice of release pass.

### Does correcting the sine clear the kick?

The small-angle change narrowed the orientation difference from 67.41 to 46.72 µrad against the stored model pose. The later-release build’s seventh-call plate energy moved from 2.16384 to 2.16526 mJ. With both sides embedded its 10 ms peak fell from 16.93 to 13.12 mJ. In the 835 µs restart it retained 0.3520 J at 12 ms versus 0.2943 J before the change.

The sine calculation explains a measurable part of the orientation drift. The remaining difference can include the model’s contact and joint approximations. To isolate the next cause, compare the four point velocities and applied impulses before and after the jaw speed limit and release during call seven. Keep a copy of the free-pair test with every candidate.

## Which problem are we testing?

For the original 10 mm gripper, the first recorded difference in the archived stock and V5 motion and contacts is at frame 135. Stock reported about −10.991 mm of separation and V5 reported +0.991 mm. This comparison uses the same scene and different recorded host executables. In a larger collection of saved cases, the largest discrepancy between the V5 contact depth and the starting box gap was 0.42 µm across 3,322 side comparisons. Side assignment uses the reported normal, so a reversed normal in stock also affects this diagnostic.

V5 addresses the face selection. C1 adds a separate rule that attempts to give back the impulse used to remove an existing overlap. Its problems can be reproduced on top of V5. The timing builds change only the release decision for marked dynamic articulation contacts in the position loop. The rotation builds change small-angle integration. Keep these results separate.

## When does halfway happen?

PhysX already counts position passes. C1 tests the accumulated simulation time against half the step. For 64 position passes the counted version releases on the 33rd visit, after 32 passes have finished. The deliberately late control waits one more. Neither changes the physical step duration. The comparison concerns rounding inside the solver. There is no measurement of delayed work in real time here.

| Step | Clock minus halfway after 32 passes | Predicted C1 visit | First difference from C1 on the 3090 |
|---|---:|---:|---|
| 100 µs throughout SLOW 2 | +3.638 ps | 33 | Visit 33 matched all 500 states. Visit 34 differed on the first call. |
| 5 µs from 835 to 1,000 µs | −0.227 ps | 34 | Visit 34 matched for all 33 calls. Visit 33 differed immediately. |
| 250 µs from 1,000 µs | 0 ps | 33 | Visit 34 first diverged on the change to 250 µs in that same run. |
| 250 µs then 5 µs from 750 µs | 0 then −0.227 ps | 33 then 34 | Visit 33 matched all three 250 µs calls and diverged at 750–755 µs. |

These are controlled comparisons with the saved C1 output. The clock visits are inferred from the binary32 arithmetic and the matched traces. No new tracing was inserted into the solver. The 1 ms and 4 ms calculations both reach halfway on visit 33 at 64 passes. This comparison cannot explain a difference between those two step lengths.

### A quiet plate for six calls

Start at rest with 0.5 mm overlap on the left, no drive and a clear right pad. After the first 100 µs C1 has only 3.84 × 10⁻¹⁶ J in the plate. The plate and moving jaws already have 21.14 µJ combined. At 600 µs the plate is still almost stationary. Its pose has nevertheless changed. At 700 µs the two deeper contact points account for the entire reported normal impulse of about 0.045 N·s in both builds.

| SLOW 2 | Visit 33 | Visit 34 |
|---|---:|---:|
| Left overlap at 600 µs | 116.57 µm | 103.37 µm |
| Plate energy at 700 µs | 2.16751 mJ | 2.16384 mJ |
| Peak plate energy in 10 ms | 2.21311 mJ | 2.21009 mJ |
| Time of peak | 1.0 ms | 1.1 ms |
| Model peak in the same window | 2.19053 mJ | 0.02603 mJ |

The 84-fold model improvement disappeared on the GPU. The change in measured peak was about 0.14%. With both sides embedded, the later release made the peak worse, from 14.75 to 16.93 mJ. At ±1° yaw the later release raised the peak plate energy from about 146.35 to 149.80 mJ. The clear strike, stationary clearance, spin and moving-jaw clearance controls matched C1 in both builds. The ordinary 10 mm grasp also stayed identical.

## How much did C1 preserve?

| Test | Result |
|---|---|
| Ordinary regression groups | All 191 matched V5 on recorded motion and contacts, 96,500 frames per build. The 146 cases containing extra bit records matched on those too. |
| Host pairing | All scene identifiers and host sources matched. The 187 non-stack pairs also matched executable hashes. The original four V5 stack records omit that hash. Both stack runs reported the known preliminary library lookup error, then the intended GPU libraries were observed loaded. |
| 26 harder starts, including moving jaws | 13 C1 starts exceeded the kinetic-energy review limit, compared with 15 for V5 and 21 for stock. No C1 or V5 start ended over 1 µm deep. Stock did so in 20. |
| Two embedded starts with opposite jaw speeds | Both began with 265 µJ and reached about 2,432 µJ in C1. All four moving-jaw controls with clearance matched V5 in the body records. |
| Restart from 835 µs, using 5 µs steps to 1 ms | C1 gives 1.4001 J and 0.12245 N·s on the right at 840 µs, consistent with the forecast. V5 gives 3.8821 J. At 12 ms C1 has 0.2911 J left in the plate against 0.2081 J for V5. |
| Restart 137 with 250 µs steps | The first 750 µs broadly followed the forecast. At 1 ms the plate still carried 1.50485 J against a predicted 0.1–0.6 J. The right impulse first appeared in the following call ending at 1.25 ms. |

The review limit is an increase in total measured kinetic energy over the start greater than the larger of 1 µJ and 0.1% of initial energy. An artificial starting overlap has no unique collision history. These limits prompt investigation and do not define a universal physical solution. The 26 cases each span 500 calls. The SLOW and restart hosts record body bits for the initial state and calls indexed 0 through 100. Their peak comparisons here use the first 100 completed calls. Their 500 printed state and contact records are compared separately.

### The free pair is decisive

Two equal, freely moving 1 kg spheres start overlapped by 0.5 mm and coast together at +1 m/s. Gravity, drives and friction are absent. At both 4 and 64 passes C1 drops the combined momentum from 2 to 1 N·s on the first call. In the pair’s own frame, kinetic energy rises from zero to 0.25 J. Changing release time shifts the ending gap, yet both timing builds reproduce the momentum loss twice. V5 and the C1-disabled control preserve the common motion.

C1 limits each return by that body’s world velocity. The two returned impulses can differ while the stored contact force has only one value. A simple equal return using relative speed avoids that algebraic problem on a free pair. In the reduced gripper model it produced 7.54 mJ in the first call on visit 33, above the 1 mJ screen. It has no approval as a replacement. Further work needs to account for the jaw constraint, the separation correction and any actual impact impulse separately.

## What the friction check establishes

The incoming calculations reproduced from the archived observations. We also recalculated the plate’s linear momentum change using the recorded mass and velocity bits. In 174 of 1,919 V5 intervals its residual after accounting for reported normal impulses exceeded half the total reported normal impulse plus 0.00001 N·s. In the 750 µs restart’s first 5 µs, the residual was 0.05608 N·s and the reported normal total was 0.000637 N·s.

The original solver can use a minimum normal impulse when limiting friction. A normal-only report can therefore understate the bound used internally. The residual calculation alone cannot identify the work of each friction row or rule out another unreported contribution. A useful next measurement would record the two tangential impulses, the minimum and accumulated normal terms and point velocities on the same visits. The free-pair test removes friction altogether and still fails on C1.

## Evidence and methods

Recorded on 30 December 2026. OVPhysX 0.6.4 CPU with checked SM86 GPU builds at commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. In the counted tests the pass label is one-based. The host loop counts completed position passes from zero. Empty difference entries indicate no difference on that channel, or an absent channel in the case of the ordinary gripper’s BITS output.

The rotation comparison uses V5 with and without this patch, then independently V5 plus C1 plus COUNT +1 with and without it. Mode bits 1, 2, 4 and 8 respectively select measured centre of mass, orientation, jaw positions and velocities. Inputs are restored in a fresh process. The same host was used for all modes. Static contact paths retain the original time check. Ordinary suites and harder starts are summarized. Only the summary of these comparisons is included here.

Assisted by Codex
