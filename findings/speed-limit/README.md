# The jaw speed limit changes the kick

**At 5 µm of overlap the plate finished with 1.045 mJ under the usual limit. Raising the limit in simulation cut that energy by a factor of 1.92 million.** The left jaw still moved 4.57 µm away from the plate during the 100 µs step. Motion that corrected the overlap left almost no speed behind.

## What changed

On an RTX 3090, we changed just the maximum joint velocity of both jaws in the V5 gripper scene. The usual setting was 0.1 m/s. We used 1000 m/s to put the speed limit out of reach in a simulated control. This value has no place in a real gripper configuration.

Each pair started with the same recorded body state. The plate and jaws were at rest, the left pad overlapped the plate and the right pad was clear. Gravity and the drive were off. Every row measures the end of one step. Energy includes translation and rotation. No peak within the step was measured.

| Initial overlap | Model at 0.1 m/s | GPU at 0.1 m/s | GPU at 1000 m/s | Overlap left at 1000 m/s |
|---|---|---|---|---|
| 2 µm | 0.314 mJ | 0.190346 mJ | 0.000000125 mJ | 0.087 µm |
| 5 µm | 0.829 mJ | 1.044793 mJ | 0.000000545 mJ | 0.102 µm |
| 10 µm | 0.0254 mJ | 0.025363 mJ | 0.000000672 mJ | 0.157 µm |
| 500 µm | 1871.35 mJ | 1853.93 mJ | 4.867811 mJ | 204.98 µm |

All energy columns refer to the plate. The reduced gripper model predicted the strongest shallow response at 5 µm and a much smaller one at 10 µm. It overestimated the 2 µm energy and underestimated the 5 µm energy. It predicted 4.871 mJ for the deep case with the higher limit.

## What the endpoints reveal

At 5 µm with the usual limit, the left jaw moved 5.288 µm toward the plate and ended at +0.0683 m/s. The plate’s centre of mass moved 3.960 µm in the same direction. Its final X speed was +0.0251 m/s. Rotation also changes the gap across the pad.

With the higher limit the jaw’s net displacement was 4.571 µm to the left. The plate’s centre moved 0.195 µm to the right. The four contacts still appeared in the report with zero printed final normal impulse. The body data show small residual spin and transverse motion. A zero final impulse here says little about the pushes during the step.

**The 0.5 mm case still has substantial motion.** With the higher limit the plate carried 4.87 mJ and the two jaws carried 43.61 mJ together. They were moving apart at 1.283 m/s each. The plate and jaws retained 48.48 mJ in total, down from 1854.37 mJ. Looking at the plate alone would miss 90% of the remaining kinetic energy.

## What this means for a fix

In the GPU joint loop, each visit calculates the impulse needed to clamp the current joint speed. Those branches keep no separate running total for this limit. The contact does keep a total and can return its earlier push. A plausible explanation is that the contact starts returning that push while an earlier speed correction still affects the jaw. This can make the jaw move back toward the plate before the plate has surrendered all the speed it gained.

The experiment establishes that the shallow kick depends strongly on the joint speed setting in these conditions. It cannot determine which internal visit matters or whether a stored limit impulse would solve the problem. The gripper is attached to a base, which can exert a reaction. A free-body momentum test answers a different question.

An earlier rejected solver experiment, Candidate 3, failed that free-body test. Three spheres initially at rest gained 0.413565 N·s of net momentum in 100 µs. See the [recorded chain experiment](../../experiments/C3-Checks/README.md). That rules out giving the two participants in a contact different amounts of impulse back. The next testable idea is to keep each contact equal and opposite, retain the real 0.1 m/s limit and let that limit release its own earlier correction. This remains a model prediction. It needs separate tests for deep overlaps, both jaws embedded, genuine impacts and sustained loads.

## Free-body momentum control

Run `python3 -B momentum.py` to test equal and opposite contact updates in the reduced line model. Three free 1 kg bodies have two contacts and no external force or speed constraint. The test covers four initial overlap pairs, both orders of contact visits, three common velocities and two ways to release the contact impulse. It checks total momentum after each of twelve 100 µs steps in every history. A small residual checks one conservation law. The final gap, energy and direction of motion need their own tests. This control cannot reconstruct the rejected native change.

## How to recheck

[Measured endpoints](speed.csv) · [Model predictions](speed-predictions.csv)

Eight fresh processes used one host executable, one V5 GPU library and the same original_10 scene. The host settled open for five 4 ms steps, reset the bodies, read back the limits and drive force, then stepped for 100 µs with 64 position iterations and one velocity iteration. All 51 incoming records matched within each pair. At 500 µm with the usual limit the incoming and outgoing body records, state and four contacts match the earlier SLOW 2 first step.

The replay contains measured logs, module records, a reduced model and verification scripts. Scene and executable identity are checked against recorded digests. Native host and USD files are omitted. Run `python3 -B verify_t1.py` with Python 3.10 or newer from this directory. It checks file hashes and recomputes energy, signed separation, displacement and momentum from the recorded floating-point values. The difference between the summed reported normal impulse magnitudes and the plate’s X momentum stays below 0.00000009 N·s in all eight runs. The normals here lie along a single axis.

For the reduced model, run `python3 -B t1_predict.py` in a separate copy. It regenerates the prediction table. Only rows labelled V5 correspond to the solver used in these GPU runs. The other rows explore possible changes in the model. The source locations for the speed calculation are `gpuarticulation/src/CUDA/internalConstraints2.cu`, lines 1769–1777 and 1847–1856 of the tested V5 tree.

Assisted by Codex
