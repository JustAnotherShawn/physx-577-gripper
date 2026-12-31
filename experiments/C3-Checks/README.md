# Two free bodies pass. A third exposes the error.

[Experiment index](../README.md) · Historical simulation notes · C3-Checks

**Candidate 3 fixed the moving pair and kept the gripper replay quiet. It still creates momentum in a crowd of just three spheres.** With no outside force and all three at rest, the 3090 gained 0.413565 N·s in 100 µs. The two GPU repeats were byte-identical. Keep this revision as an experiment.

See the [measured chain results](chain.csv).

## Why adding one contact matters

Each contact can measure the middle sphere's velocity. Only part of that velocity came from its own push. In the symmetric 5 µm test, the left side temporarily contributes +0.675 m/s and the right side contributes −0.6375 m/s in a simple serial calculation. The link's speed is just +0.0375 m/s when the left contact asks for some of its impulse back.

C3 uses that net motion to decide what the middle link can give back. The outer sphere's return comes from the contact's own impulse history. On the third left visit the two deductions are 0.007401 and 0.133224 N·s. Their difference creates 0.125822 N·s inside that visit. The final prediction is 0.413620 N·s. The GPU result was within 0.000055 N·s. These individual visits come from the calculation. We measured the GPU at call boundaries.

| Starting condition, 64 passes | V5 momentum change | C3 first call | C3 third call |
|---|---:|---:|---:|
| One 5 µm overlap, far neighbour | ≈0 | ≈0 | ≈0 |
| Both 5 µm deep | ≈0 | +0.413565 N·s | +0.413565 N·s |
| Both 500 µm deep | ≈0 | +1.500000 N·s | +3.468750 N·s |

All start at rest. The V5 maximum absolute change across all lanes and steps was below 0.0000014 N·s. For C3 the 5 µm result persists when the whole system starts at +1 or −1 m/s. Removing dependence on shared speed has solved one problem. Preserving the sum of the contact impulses is a separate requirement.

## What C3 kept

* **Free pairs.** Across all 12 steps per lane the largest momentum error recomputed from printed velocities was 0.0000011 N·s. That passes the 0.00001 N·s target in the equal-mass, shallow and unequal-mass restitution tests. The last of these caught a delayed change on C2.
* **Five angle replays.** Every original 100 µs call ended with zero reported normal impulse. In both 500-call continuations the left pad was clear by call 10.
* **One embedded jaw.** A 0.5 mm overlap cleared after nine 100 µs calls. Plate energy over the first 100 calls stayed below 2.28 pJ. When an embedded jaw was already closing, the plate took 0.09383 mJ on the first call. When the jaw was opening, it took less than 0.000001 mJ. The physical impact history of an overlapped start is underdetermined.
* **Two restarts.** In the 835 µs case, the first call ended at 1,400.11 mJ with zero on the left and 0.12222 N·s on the right. The 137 case stayed below the initial plate energy of 1,505.25 mJ. Both used window 5.

## What still moves

| Test | C2 peak plate energy | C3 peak plate energy | C3 time of peak |
|---|---:|---:|---:|
| SLOW 8, both sides embedded | 14.500 mJ | 18.982 mJ | 5.8 ms |
| SLOW 9, same with +0.0000001 m/s | 28.159 mJ | 14.455 mJ | 4.8 ms |
| EXTRA 14, yaw +1° | 14.774 mJ | 38.531 mJ | 2.8 ms |
| EXTRA 15, yaw −1° | 14.725 mJ | 38.532 mJ | 2.8 ms |

The SLOW comparison covers the first 100 calls, or 10 ms. The EXTRA comparison covers all 500. Both C2 SLOW peaks occurred at 9.6 ms. Under C3, comparing only the old peak frame would miss the larger earlier changes. V5 exceeded 3,185 mJ in both SLOW cases.

The ordinary 10 mm gripper first changed at frame 145. Peak reported position difference from V5 was 0.020 µm. The separate 3° Y-tilt load test moved about 60.10 µm vertically at most, against 55.34 µm on V5. Summed contact impulse magnitudes divided by the 0.2 s hold fell by 7.24%. This is an aggregate proxy across both jaws. It does not measure each finger's steady grip force directly.

## The missing impulse in C2

An independent calculation reproduced the end-of-call plate energy and normal impulse discrepancies in the two earlier 9.6 ms peaks. The difference between the plate velocity vectors grew from 0.042 µm/s at frame 88 to 6.30 µm/s at frame 89, then reached 0.0619 m/s at frame 95. Frame numbers start at zero. The two runs were already separating before the jump.

**The device trace confirms the missing term.** In these GPU rows the jaw is body 0 and the plate is body 1. The link response is about 37.74 per kg, compared with roughly 2–4 per kg at these locations on the plate. That ordering reverses the endpoint names in the original independent prediction, while preserving its physical result. For each reduction the stored amount falls by the larger of the two returns. The plate actually gives back only its own return. The amount missing from the plate's reported normal impulse is therefore the sum of `max(0, j0 − j1)` across visits, oriented along the plate's push direction.

| C2 frame and case | Extra on left | Extra on right | Net measured from returns | Plate change less report |
|---|---:|---:|---:|---:|
| 82, mode 8 | 66.639 | 13.501 | +53.138 | +53.138 |
| 95, mode 8 | 66.403 | 23.328 | +43.075 | +43.075 |
| 95, mode 9 | 12.101 | 29.946 | −17.846 | −17.846 |
| 98, mode 8 | 3.695 | 0 | +3.695 | +3.695 |

Values in mN·s. At frame 98 every printed impulse is zero. The unreported push comes from a single point. It matches the prediction of 3.70 ± 0.02 mN·s. This explains the accounting difference in C2. The final contact report alone cannot identify the first internal branch that made the two trajectories diverge.

All 31,812 reductions were assigned to calls by their contact geometry and order, independently of when host text appeared. The 11 interrupted records were separated without filling in missing values. For each run the full state, contact, interval, end marker and summary records match the untraced control. Across the two 100-call windows, the largest discrepancy along the contact normal after adding this term is below 0.00000047 N·s.

[Per-call accounting](budget-trace.csv) · [Point contributions](budget-points.csv)

## What to test next

For each physical contact, use one signed impulse change for both bodies in opposite directions. Test a separate positional correction for infeasible starts. The hard part is preserving a real motor push, slip and rebound while correcting geometry. Check total momentum on a free chain, the full trajectory of both gripper starts, and the held loads together. No candidate has passed all three.

The independent candidate was applied to a clean V5 source tree at commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. Reversing the patch restored all 2,171 files. Both reduced-model outputs matched their supplied copies byte for byte. The new contact block grew from 1,792 to 2,304 bytes. Separate host and CUDA checks agreed on the offsets. With recovery off, the rebuilt ordinary gripper and BOOST control matched the V5 state records. No timing, rotation or setter change was included.

[Angle replays](points.csv) · [Long runs](suites.csv) · [Motion](motion.csv) · [Held loads](loads.csv) · [Build identities](modules.csv)

## Included tables

[budget-points.csv](budget-points.csv) · [budget-trace.csv](budget-trace.csv) · [chain.csv](chain.csv) · [gripper.csv](gripper.csv) · [loads.csv](loads.csv) · [modules.csv](modules.csv) · [motion.csv](motion.csv) · [pads.csv](pads.csv) · [points.csv](points.csv) · [predicted.csv](predicted.csv) · [serial.csv](serial.csv) · [suites.csv](suites.csv)

Assisted by Codex
