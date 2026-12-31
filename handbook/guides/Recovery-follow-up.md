# PhysX 577 · Follow-up on recovery

This note records separate controlled experiments after the [engine prediction guide](PhysX-577-Prediction-Field-Guide.md). It uses the same Windows RTX 3090. The numbers below describe these fixtures only. Each comparison holds the scene and initial state fixed where indicated. A control may deliberately change a property or a kernel, and each fresh restart loses earlier contact history.

## Which change affects which stage?

| Intervention | Location | What the test can establish |
|---|---|---|
| V5 | Convex witness, clipping and support selection | Whether the separation and points prepared for the contact are plausible |
| Setter notification | CPU body core to GPU update list | Whether a changed correction-speed limit reaches the solver on time |
| R1 over V5 | Linked-contact preparation in artiConstraintPrep2.cu | How suppressing the preparation bias on an opening contact changes subsequent motion |
| PROJECT | External host edits of plate and jaw positions on the uninstrumented V5 engine | How explicit pose projection after a step changes the next initial state |

## The R1 decision

The diagnostic patch changes preparation of extended TGS contacts. It tests whether the signed gap after subtracting rest distance is strictly less than the signed pair limit times the full step duration. It also requires strictly positive relative normal speed, zero restitution and zero material target velocity along the normal. All conditions must be true.

- If the guard passes, R1 sets the bias coefficient and that point’s initial contribution to the friction-support estimate to zero. The normal constraint can still respond to later closing motion.
- Otherwise preparation retains the V5 branch. At zero relative speed this is a strict boundary. The opening test uses each row’s relative point velocity, which can differ from the plate’s centre velocity.
- With a 3 m/s pair limit and a 100 µs step the depth threshold is 0.3 mm. In the one-jaw SLOW test a 0.5 mm initial overlap exceeds it. The tiny difference between the requested speeds in modes 2 and 3 straddles zero.

## Starting from a 0.5 mm overlap

The replay has no gravity or active drive. Modes 0–7 start embedded on one side. Modes 8 and 9 start embedded on both. Each step is 100 µs. All speeds are in m/s. First speed means the magnitude after the first step. Empty stock cells were outside the four requested controls.

| Mode | Jaws | Start vₓ | Stock first | V5 first | R1 first | R1 peak | R1 at 50 ms |
|---|---|---|---|---|---|---|---|
| 0 | left | -1e-05 | — | 1.071080 | 1.071080 | 1.071080 | 0.203078 |
| 1 | left | -1e-07 | — | 1.071086 | 1.071086 | 1.071086 | 0.202923 |
| 2 | left | 0.0 | 0.940437 | 1.071086 | 1.071086 | 1.071086 | 0.202918 |
| 3 | left | 1e-07 | 0.940438 | 1.071086 | 1e-07 | 1e-07 | 1e-07 |
| 4 | left | 1e-05 | — | 1.071091 | 0.000010 | 0.000010 | 0.000010 |
| 5 | left | 0.01 | — | 1.077154 | 0.010000 | 1.077143 | 0.191669 |
| 6 | left | 0.5 | — | 1.374993 | 0.500000 | 1.374979 | 0.170250 |
| 7 | left | -0.5 | — | 0.768603 | 0.768603 | 0.768605 | 0.109695 |
| 8 | both | 0.0 | 0.074943 | 0.040564 | 0.040564 | 0.663653 | 0.194427 |
| 9 | both | 1e-07 | 0.074943 | 0.040564 | 0.553402 | 0.655014 | 0.344335 |

At exactly zero incoming speed the original checked GPU library also launched the plate. The first plate speed reached 0.940437 m/s. V5 and R1 both reached 1.071086 m/s. This launch predates V5.

For R1 modes 3 and 4, the first 50 ms contained no printed nonzero impulse. For modes 5 and 6 the first nonzero response moved to steps 200 and 4, where reported separation was about −0.300 mm. At 100 µs, that is the depth at which the guard’s first inequality changes. This is consistent with the guard delaying a kick until the depth condition ceases to hold.

The zero-speed case and the tiny opening-speed case distinguish a finite correction from almost no recovery. A low velocity alone is insufficient evidence of a good correction. Inspect the remaining geometric overlap too. The host-only runs do not provide a row-by-row record of whether the guard fired.

## Cold restart comparisons

Each row compares two fresh runs with matching initial BITS. Previously accumulated drive impulses and cached contacts are not restored. A start of 137 means replay from the pre-137 stock state at elapsed zero. Other start labels indicate microseconds from that origin. Window is the interval size inside 750–1000 µs. Spin is in rad/s. Velocity is in m/s. Only compare samples present in both schedules.

| Start | Window µs | V5 spin at 840 µs | R1 spin at 840 µs | V5 spin at 12 ms | R1 spin at 12 ms | V5 vₓ at 12 ms | R1 vₓ at 12 ms |
|---|---|---|---|---|---|---|---|
| 835 | 5 | 38.3186 | 23.2554 | 3.6824 | 8.3674 | 0.4820 | 0.9850 |
| 830 | 5 | 38.9519 | 29.3206 | 3.4368 | 4.2419 | 0.4384 | 0.5487 |
| 750 | 5 | 39.0789 | 1.3786 | 3.0153 | 4.9957 | 0.3612 | 0.5554 |
| 137 | 5 | 38.0539 | 17.8052 | 4.3159 | 6.9046 | 0.5616 | 0.6922 |
| 137 | 10 | 25.0408 | 17.8053 | 4.5089 | 6.2267 | 0.5860 | 0.7228 |
| 137 | 25 | — | — | 3.6832 | 3.9990 | 0.4785 | 0.5285 |
| 137 | 50 | — | — | 4.1031 | 5.4388 | 0.5410 | 0.5685 |
| 137 | 125 | — | — | 8.9061 | 6.1430 | 1.0233 | 0.7292 |
| 137 | 250 | — | — | 8.0844 | 6.2597 | 0.9535 | 0.7196 |

In 9 of the nine pairs the sampled peak plate energy fell through the 12 ms endpoint, while 7 ended with higher plate energy at 12 ms. At start 137 with 5 µs steps inside the window, R1 reduces the 840 µs spin, yet the spin is higher at 12 ms. Reducing a transient peak alone cannot establish better stability.

## Position projection on V5

The host temporarily suppresses velocity-based correction while the boxes overlap. After the step it adjusts X translation and jaw position, constrained by a travel and speed budget. It then measures the change in instantaneous velocities. Position edits can affect subsequent contacts and work even when the measured velocities at the edit are unchanged.

| Start | Window µs | V5 spin | Projected spin | Link 7 gap mm | Link 8 gap mm | Edits logged |
|---|---|---|---|---|---|---|
| 835 | 5 | 3.68240 | 2.76528 | -0.06509 | -0.11968 | 281 |
| 137 | 5 | 4.31587 | 2.12874 | -0.35126 | 0.00002 | 299 |
| 137 | 250 | 8.08444 | 2.33972 | -0.57334 | -0.09374 | 276 |

Spin and gaps above are sampled at 12 ms. Negative gap denotes overlap. The 250 µs case illustrates the trade-off between residual overlap and a smaller angular response.

### Swept guard on the host correction

GUARDED adds a box sweep along the proposed translation. The guard can reject an unsafe pose correction. It does not turn on PhysX swept CCD, rotate the boxes during the check or change the GPU solver. Initial BITS and interval schedules agree between each pair below. The matching column compares logged STATE, BITS, INTERVAL, PROJECT and CONTACT records. Each row gives the count of printed PROJECT records, then speed and spin at 12 ms for the two versions. Speed is in m/s and spin in rad/s.

| Case | Match | Original rows | Guarded rows | Original speed | Guarded speed | Original spin | Guarded spin |
|---|---|---|---|---|---|---|---|
| recover-835-5 | no | 281 | 279 | 0.284688 | 0.396710 | 2.76528 | 3.22891 |
| recover-137-5 | yes | 299 | 299 | 0.163936 | 0.163936 | 2.12874 | 2.12874 |
| recover-137-250 | yes | 276 | 276 | 0.167475 | 0.167475 | 2.33972 | 2.33972 |
| slow-0 | yes | 2 | 2 | 0.000067 | 0.000067 | 0.00043 | 0.00043 |
| slow-1 | yes | 2 | 2 | 0.000066 | 0.000066 | 0.00043 | 0.00043 |
| slow-2 | yes | 2 | 2 | 0.000066 | 0.000066 | 0.00043 | 0.00043 |
| slow-3 | yes | 2 | 2 | 0.000066 | 0.000066 | 0.00043 | 0.00043 |
| slow-4 | yes | 2 | 2 | 0.000067 | 0.000067 | 0.00043 | 0.00043 |
| slow-5 | yes | 2 | 2 | 0.010000 | 0.010000 | 0.00044 | 0.00044 |
| slow-6 | yes | 181 | 181 | 0.327081 | 0.327081 | 1.99948 | 1.99948 |
| slow-7 | yes | 251 | 251 | 0.340065 | 0.340065 | 2.35627 | 2.35627 |
| slow-8 | yes | 50 | 50 | 0.000039 | 0.000039 | 4.29e-06 | 4.29e-06 |
| slow-9 | yes | 50 | 50 | 0.000039 | 0.000039 | 4.29e-06 | 4.29e-06 |

Twelve of thirteen guarded host controls matched their unguarded counterparts in the compared channels. In the pre-835 µs restart at 5 µs, the first difference was local frame 48. The X clearance estimate was −0.101592 µm and the reconstructed SAT gap was −0.096118 µm. These straddle the −0.1 µm guard. The guarded host skipped that correction. Its spin at 12 ms was 3.228915 rad/s, above the unguarded 2.765281 rad/s, and below the unprojected V5 result of 3.682400 rad/s.

## Original regression groups

Counts show exact comparisons with V5 over the printed record channels. A minimum at or below −1 mm is an inspection trigger. The drivers differ in what they report. Some print only the early contact window.

| Group | Cases | Identical STATE | Identical CONTACT | Minimum ≤ −1 mm |
|---|---|---|---|---|
| gripper | 41 | 41 | 41 | 0 |
| regression | 61 | 61 | 61 | 0 |
| swap | 23 | 23 | 23 | 0 |
| boundary | 9 | 9 | 9 | 0 |
| torque | 9 | 9 | 9 | 0 |
| skew | 6 | 6 | 6 | 0 |
| overlap | 6 | 6 | 6 | 0 |
| alignment | 9 | 9 | 9 | 0 |
| corner | 4 | 4 | 4 | 0 |
| impact | 18 | 18 | 18 | 0 |
| Subtotal | 186 | 186 | 186 | 0 |

The subtotal counts the ten groups that share the same summary schema. The additional 9.9999 mm grip reproduces V5 motion. All four 750-step stack runs match V5 on the 9,000 body records and 3,000 step records. The separate native rigid-contact tests give identical output with the two tested configurations. Both retain review cases in the constrained cage. These checks limit what can be concluded about regression risk. They do not validate a general-purpose engine change.

## Guarded projection in the ordinary fixtures

These are host experiments on V5, separate from the R1 solver change. The 41 matched grip comparisons use 30 stock rigs and the 11 reruns with the original X-offset, unnormalized quaternion or wide-opening action restored. The initial 11 comparisons with only the USD matched are excluded. All 61 loaded runs use the supplied tilted and loaded host. All matched USD hashes agree with the corresponding V5 inputs.

| Suite | Count | PROJECT present | Moved by projection | Same STATE | Same CONTACT | Min ≤ −1 mm |
|---|---|---|---|---|---|---|
| Continuous closure | 41 | 41 | 41 | 0 | 1 | 0 |
| Grip, hold and release | 61 | 60 | 60 | 1 | 16 | 0 |

A printed PROJECT row can represent a rejected or zero shift. The largest logged instantaneous velocity-change indicator across the matched fixtures was 0. A pose correction can still change the subsequent solve. On the nominal 10 mm closure, peak actor drift was 0.00088 mm in the original V5 comparison and 0.0049099999999999994 mm with the guarded host.

The following cases include the nominal run and the largest signed increase and decrease in peak held centre-of-mass Z displacement. Drift is in mm, rotation in degrees, and the change of Z speed after release is in m/s.

| Case | V5 held Z | Guarded held Z | V5 turn | Guarded turn | V5 free Δv | Guarded free Δv |
|---|---|---|---|---|---|---|
| original_10 | 0 | 0.000515 | 0 | 0.000579 | 0.016129 | 0.016129 |
| tiltY_3_12 | 0.019110 | 0.044949 | 0.097580 | 0.414667 | 0.016129 | 0.016129 |
| tiltY_3_5 | 0.021210 | 0.017882 | 0.200710 | 0.075662 | 0.016129 | 0.016129 |

Review guarded-phase-comparison.csv in the evidence archive for all 61 cases. An exact state difference can be very small. Interpret the displacement and rotation with the scene and load.

### Initialization-only host

The revised prototype tests for an intersection at the first step. After the initial recovery ends it cannot turn back on. This matters because ordinary closure starts clear and builds contact later. The original 10 mm grip, original 10 mm load and tiltZ_3_10 load each produced zero PROJECT rows, matching their V5 controls on every available STATE, BITS, CONTACT, LOAD and SUMMARY channel. Only these three ordinary controls were rerun with this revision.

For the nine starts that already intersect, the following table reports the number of logged projection steps, the last active step end in microseconds on the experiment clock, and whether the initial-only run matched the continuously guarded version. A matching contact record does not imply that an internal branch fired.

| Start | Rows | Last active end µs | Same states | Same contact lines |
|---|---|---|---|---|
| slow-2 | 2 | 200 | True | True |
| slow-3 | 2 | 200 | True | True |
| slow-8 | 50 | 5000 | True | True |
| slow-9 | 50 | 5000 | True | True |
| slow-6 | 2 | 200 | False | False |
| slow-7 | 2 | 200 | False | False |
| recover-835-5 | 35 | 1500 | False | False |
| recover-137-5 | 99 | 20000 | False | False |
| recover-137-250 | 52 | 28000 | False | False |

In the 835-5 restart the initial-only correction ended at 1.5 ms. Spin at 12 ms rose from 3.229 rad/s with continuous guarding to 4.153 rad/s. Peak actor drift over 500 steps rose from 103.59 to 365.81 mm. Removing reactivation prevented ordinary grip interventions in the three live controls, but did not resolve recovery in this restart.
