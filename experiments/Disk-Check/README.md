# 020 · Which correction changes the energy?

[Experiment index](../README.md) · Historical simulation notes · Disk-Check

At the last velocity visit of the +0.30° wake on call 250, the answer depends on how the eight tangent rows are solved. **The measured correction produces downward speed in both models. Only the simultaneous model assigns most of the energy increase to the sideways correction.** In the native-order calculation the vertical term accounts for nearly all of the increase.

| Displacement term retained | Simultaneous, Z speed (µm/s) | Simultaneous, ΔK (pJ) | Sequential, Z speed (µm/s) | Sequential, ΔK (pJ) |
|---|---:|---:|---:|---:|
| Neither | +0.642 | −313.96 | −0.169 | −5.57 |
| Sideways only | +24.559 | +6948.60 | −0.267 | −8.26 |
| Vertical only | −23.316 | +108.16 | −28.879 | +481.97 |
| Both | −23.841 | +3107.47 | −28.977 | +482.71 |

The plate entered at −0.174 µm/s. Sideways and vertical name the tangent components approximately parallel to Y and Z. The two components share a friction disk at each anchor. Their effects cannot simply be added. These are picojoule-scale kinetic changes during a solver iteration, far smaller than the original launch. No additional time is integrated at this visit.

## Evidence and assumptions

The simultaneous calculation fixes the normal impulses, uses independent X sliders for the jaws and minimizes over all four two-dimensional disks at once. The caps apply to accumulated impulses. Without the bias term this is maximum dissipation. The kinetic change is evaluated separately from the numerical objective. the independent capped energy and Z speed results agree with the independent certificates to the precision of the rounded values.

The sequential calculation replays one sweep in measured order including the normal changes and propagates plate velocities between jaws. The first and last rows reproduce both native jaw outputs exactly, using WAKEFORCE off and LASTVISIT wake. The two single-axis rows are conditional calculations using recorded jaw inputs. They have no separate native capture. No friction disk clamps during any of these four sweeps. Across 24 permutations of the four anchors the biased one-sweep changes were +333 to +486 pJ. All 24 unbiased sweeps removed 1.43 to 1.47 pJ.

A positive correction during an iteration can reverse work done earlier in the call. A final slip direction alone does not measure total friction work along the trajectory. The actual drive, prior force increments, accumulated impulses and history still matter. These results isolate one contribution without establishing the original gripper failure or recommending a production patch.

## Corrections to the independent note

* For the supplied numbers, the exact rank of W is six. A very weak direction makes a rank-five numerical approximation understandable. The first left disk just binds in both capped solutions. Moving the left impulses far enough to make it appear inactive can change vertical speed by less than 0.000001 µm/s. The exact allocation is sensitive.
* With the limits removed, the printed biased objective is unbounded. A nonzero projection of the bias along a null direction changes the objective while leaving physical velocities fixed. A finite result after suppressing weak directions applies to a different problem. The unlimited passive work here is −392.224 pJ.
* No physical tangential spring is specified. The command times the solver's relative travel is a scale estimate. The stored world Z did not advance in this example. Neither measurement by itself establishes recoverable elastic energy.

## Included tables

[split.csv](split.csv) · [sweeps.csv](sweeps.csv)

Assisted by Codex
