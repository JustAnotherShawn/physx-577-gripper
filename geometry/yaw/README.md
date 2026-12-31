# Yaw046 · stationary +1° and −1° challenge

Assisted by Codex

Cases 14 and 15 start at rest with the drive off and zero gravity. Both ends of the rotated plate already intersect the jaws by about 0.38944 mm. This fixture assigns no elastic energy to that pose error. The recorded 500 calls last 100 µs each. The startup GPU line contains a default step size. The 500 actual INTERVAL records establish the 50 ms clock.

| Case | Reference | K at 100 µs, J | K at 200 µs, J | Peak K, J | Peak time, ms | End depth, mm |
|---|---|---:|---:|---:|---:|---:|
| 14 +1° | stock | 1.73794 | 1.80236 | 12.19841 | 17.4 | 11.11984 |
| 15 −1° | stock | 1.75657 | 1.87687 | 8.38127 | 34.5 | 11.10551 |
| 14 +1° | V5 | 3.67365 | 9.52372 | 9.52372 | 0.2 | 0 |
| 15 −1° | V5 | 3.67374 | 9.52380 | 9.52380 | 0.2 | 0 |

Both V5 cases first clear at 300 µs and exceed 1 µm depth again at 500 µs. Both stock cases remain over 1 µm throughout. The short-time energy and the later peak can give different rankings. Preserve the sign of yaw and use the full time span. These individual stress cases cannot establish ordinary grasp performance or real impact accuracy.

## Offline use

In this folder run `python3 -B test.py` with Python 3.11 or newer. It recomputes both baselines, exercises the candidate CLI using each archived arm, and checks rejection of swapped, incomplete and altered inputs. No SDK, GPU or network is required. Run `python3 -B compare.py` for a short baseline summary. To score two new cases, supply the +1° case first.

```sh
python3 -B compare.py PATH14 PATH15 --label planar046 --out fresh-yaw --gpu-sha256 HASH
```

Replace HASH with the expected SHA-256 of the loaded GPU module. Each path may be a direct log or a directory containing a unique original_10-1.log. The output directory must be new. Omitting --out prints a summary without writing tables. Use --gpu-sha256 for the checked comparison. It requires both adjacent loaded-modules.csv records, the original executable, matching scene, live observation, successful launch and the same expected GPU module. Without the flag, present records must pass internal consistency checks and are marked record_only. Logs without module records are marked unverified. This numerical audit complements independent verification of the returned manifests and build provenance.

The input guard checks every BITS −1 line against stock including the cooked hulls, shapes, mass frames, poses and velocities. It also matches the setup, EXTRA tag and interval sequence. A candidate with different starting words must be evaluated separately. Only the two yaw raw cases per arm are bundled. The reference tables retain the original measurements. The public manifest covers the selected inputs and analysis scripts. The [fixture restoration step](../REPRODUCE.md) recovers the original yaw driver and scene from the issue attachment. Stage verification checks all 22 included files before importing the analysis code.

## Reading the results

* summary.csv includes initial and final gaps and energies, peak time, first and second call energies, clearance and recurrence times, peak spin, motion of the plate mass centre, jaw speed, mimic residual and module status. Blank times mean no event was observed. The original screens flag kinetic gain over 1 µJ and final depth above 1 µm.
* steps.csv holds the initial state and each endpoint. Kinetic energy includes all three mobile bodies, using principal-frame angular velocities. The signed gap uses all 15 box separating axes. Negative means overlap. Positive is a clearance lower bound.
* motion.csv estimates per-call plate Z angular impulse in N·m·s and entering normal speed at reported active points. Positive means opening. Printed locations are in the post-call actor frame. Transform them to world space, then evaluate the prior velocity field. The left and right estimates use the reported normal's X sign and rounded vectors. The residual remains unassigned. These are diagnostic estimates, with no observation of internal solver iterations.
* comparisons.csv gives each candidate minus its matching reference and differences in the three recorded channels. Equality covers body words, public states and all contact rows in their recorded order. Channel indices start at 0. symmetry.csv pairs opposite yaw signs and reports energy and spin discrepancies. SHA256SUMS covers the five result tables.

The reusable functions are `baselines()`, `score(path, mode, build, expected)` and `compare_scores(new, old)` in compare.py. The bundled baseline directory contains the no-candidate results. For flags and original assumptions see reference/protocol.md.
