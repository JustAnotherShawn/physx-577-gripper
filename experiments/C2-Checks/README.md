# A quiet plate and a missing impulse

[Experiment index](../README.md) · Historical simulation notes · C2-Checks

**Candidate 2 removes the angle-sensitive kick in our replay. It also changes the total momentum of two free bodies.** We can reproduce both outcomes on the 3090. Keep the successful cases as regression tests. Do not use this revision as a general recovery patch.

## Where the impulse goes

Take two 1 kg spheres already overlapping by 5 µm and moving together at +1 m/s. Body A is a single free articulation link, B is a free rigid body. No fixed base, gravity, motors, damping, friction or bounce. We vary only the common speed within each group of lanes. One call lasts 100 µs.

At 64 position passes the nominal separation request is 0.8 m/s. Splitting the initial push equally gives A and B velocities of 1.4 and 0.6 m/s. As the request falls, C2 counts only motion along each body's own push direction. B is still travelling forwards, so it gets no return. A gives back the whole 0.4 N·s. The contact can finish with zero stored impulse while B keeps the velocity change.

The GPU measured **1.00000 and 0.60005 m/s**. The pair lost 0.39995 N·s. The initial gap from the actual float positions was slightly different from 5 µm. The one-row calculation reproduces this difference. Reversing the common motion reverses the lost momentum. Starting at rest hides the error.

See the [measured pair comparison](pair-check.csv).

| Nominal overlap | V5 and C1 change at 64 passes | C2 change | C2 with 0.05 m/s threshold |
|---:|---:|---:|---:|
| 0.2 µm | ≈0 | −0.015944 N·s | ≈0 |
| 1 µm | ≈0 | −0.080019 N·s | −0.080019 N·s |
| 5 µm | ≈0 | −0.399947 N·s | −0.399947 N·s |
| 15 µm | ≈0 | −1.084371 N·s | −1.084371 N·s |

At 500 µm the older C1 also failed. Both active C2 variants take the total from 2 to 1 N·s in one call at 4 and 64 passes. The change leaves 0.25 J in relative motion, while the total kinetic energy decreases. V5 and recovery disabled preserve the common velocity. The two default repeat logs and the threshold build match byte for byte for this suite. The shallow suite is a separate run and distinguishes these builds.

The source uses the two **world velocities** to choose the returns and subtracts only the larger return from the shared accumulated impulse. If the two returns are unequal, one stored impulse cannot describe both bodies. A plain threshold only changes which contacts get this rule. All shallow examples are below the 3 m/s cap. The halfway release does not run on those contacts.

## What improved on the gripper

The jaw starts moving away at 29.8 mm/s. There is no drive or gravity. All four points already overlap. The two endpoint orientations differ by about 0.00386°. We checked the initial pose and velocity words, the same host executable and the actual loaded GPU module.

| Start | Original C1 plate energy | C2 plate energy | C2 left overlap before → after |
|---|---:|---:|---:|
| 13 | 1.715 nJ | 0.0494 nJ | 95.98 → 60.00 µm |
| 106 | 0.28 nJ | 0.0589 nJ | 98.76 → 63.13 µm |
| 107 | 0.338 mJ | 0.0027 nJ | 99.22 → 63.94 µm |
| 108 | 2.163 mJ | 0.0191 nJ | 99.68 → 64.25 µm |
| 15 | 2.162 mJ | 0.00195 nJ | 103.37 → 67.33 µm |

These use the submitted C1 timing. The earlier 2.164 mJ observation came from delaying its release by one visit. C2 reported zero final normal impulse in all 16 combinations of measured and model inputs and in three intermediate angles. The angle sweep of 17 starts in [predicted.csv](predicted.csv) is a separate model run. The two 500-call GPU continuations both cleared the left overlap by call 10. The one-call V5 endpoints were already quiet in this replay.

**Clearance control.** Opening both linked jaws or moving only the plate produced zero impulse at both angles. C2 therefore meets the open-twin prediction of at most 0.03 mJ extra. In my first attempt I moved only the left jaw, breaking the relationship between the two joint positions by 110 µm. That produced 5.817 and 9.138 mJ despite a positive initial gap. All six cases match V5 exactly in the recorded body states and contact lines. The single-jaw edit belongs in the constraint-error tests. [Compare the twelve measurements](twins.csv).

## Where the next jump starts

In the two-sided test each pad initially overlaps by 0.5 mm. The sole intentional change between modes 8 and 9 is an initial X speed of 0.0000001 m/s on the plate. Both reach their biggest measured plate energy of the first 100 calls at **call 96**, 9.6 ms in. The solver sees eight contact points. The previous call had four deep overlaps. At call 96 all overlaps are shallower than the 18.75 µm cutoff.

| At call 96 | Mode 8 | Mode 9 |
|---|---:|---:|
| Overlapping points of eight | 7 | 6 |
| Deepest overlap | 15.56 µm | 15.64 µm |
| Plate energy before | 1.023 mJ | 1.076 mJ |
| Plate energy after | 14.500 mJ | 28.159 mJ |
| Reported net normal impulse on plate | −0.15616 N·s | −0.17107 N·s |
| Measured plate momentum change along normal | −0.11308 N·s | −0.18892 N·s |
| Measured minus reported | +0.04307 N·s | −0.01785 N·s |

We projected the change in the plate's centre-of-mass momentum and both pads' reported contact impulses onto the same normal, oriented towards +X. Both pads' printed normals were parallel or antiparallel. This is a check on the contact report, not a closed-system momentum test for the fixed gripper. A difference is visible before the peak too. At call 83 it is about 0.053 N·s. A device trace would be needed to attribute each internal change in this two-sided run. The isolated spheres provide the stronger conservation test.

Both peaks exceed the 10 mJ prediction. Mode 9 also crosses the 1.5 rad/s spin target at 1.587 rad/s. The C1 peaks over the same window were 14.755 and 14.754 mJ. For comparison, V5 peaked above 3,185 mJ in both. These invalid starting geometries measure recovery behaviour. The peaks are not a physical ground truth.

## Preservation checks

* **One embedded side, SLOW 2.** The initial 500 µm overlap is down to 2.36 µm after nine calls and clears on call 10 by 0.534 µm. The energy upper estimate over all 500 samples is below 4 nJ. The same first 100 calls peaked at 1,854 mJ on V5 and 2.213 mJ on C1.
* **Restart 835, window 5.** The first call ends at 1,400.108 mJ. Left and right impulses are 0 and 0.12245 N·s. Restart 137 with the same window starts at 1,505.250 mJ and stays below that energy. Only this window was tested here.
* **Yaw ±1°.** Peak plate energies are 14.77 and 14.73 mJ, down from about 147 mJ on C1. Clear, stationary geometry remains still. The strike, spinning and closing tests change after first contact. The first clear closing step in COAST 20 still transfers 0.002609 N·s. Full results are in [suites.csv](suites.csv).
* **Original 10 mm gripper.** The default build first differs at frame 145. Peak reported position difference is 0.014 µm and the last reported position matches V5. With the threshold, all 500 printed states and all contact records match. The disabled build also matches.
* **Held load.** A 0.10 N +Z load lasts 50 steps of 4 ms. All three geometries retain both pads. On the 3° Y tilt, the default build reduces peak vertical movement from 55.34 to 50.21 µm. The sum of contact impulse magnitudes divided by the held time falls from 2.0243 to 1.9111 N, a 5.59% difference. That sum is a proxy across both pads. It does not directly measure the force at each finger. With the threshold, the three STATE, CONTACT and LOAD streams match V5. This short test does not establish long-term grip stability.

## Evidence and scope

The starting point was OVPhysX 0.6.4 commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d` with only V5 applied. We checked the incremental patch against a fresh tree and reversed it, restoring all 2,171 files. Three separate checked SM86 builds tested C2, recovery disabled and the 0.05 m/s threshold. C1 and the rotation experiment were absent from those builds. The submitted Python tests reproduced the supplied output byte for byte.

The long SLOW, TILT and restart runs log full precision for the initial state and 101 steps. For the comparable peak we use the first 100 post-step values. The 500-step upper estimates use the largest principal moment of inertia, speed and angular speed with rounding allowance for later samples. The EXTRA and COAST drivers report every step at full precision. The same starting records, step schedules and loaded libraries were checked against retained controls. The native free-pair test uses its own CPU and GPU paths.

## Included tables

[boost.csv](boost.csv) · [gripper.csv](gripper.csv) · [loads.csv](loads.csv) · [pads.csv](pads.csv) · [pair-check.csv](pair-check.csv) · [points.csv](points.csv) · [predicted.csv](predicted.csv) · [suites.csv](suites.csv) · [twins.csv](twins.csv)

Assisted by Codex
