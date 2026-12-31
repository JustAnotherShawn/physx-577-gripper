# A steady grip can hide deeper overlap

[Experiment index](../README.md) · Historical simulation notes · Grip

The 10 mm plate appears stationary while the gripper supports a 0.10 N load. Yet the deepest reported overlap during the hold grows from **0.54 to 60.98 µm** after the two diagnostic changes. A check that watches only the plate’s motion would pass both runs.

The thin plate exposes a different problem. At 1 mm, it slips by just over half a millimetre in all three builds. Most of the difference between builds appears when the normal correction changes. Removing overlap from the friction estimate changes the peak motion by only 0.03 µm in this case.

## What each build changes

- **V5** is the geometry baseline for this comparison.
- **UNBIAS** excludes initial negative separation from the normal velocity correction for zero-target, zero-restitution contacts. It keeps later motion.
- **FLOOR** also excludes initial overlap from the minimum normal impulse estimate for friction on eligible nonkinematic pairs. It retains actual approach, positive gaps and the normal impulse accumulated by the solver.

These are controlled experiments. Both diagnostic builds leave the original geometry error unresolved.

## Peak vertical movement during the hold

The values below are micrometres of centre-of-mass movement relative to the frame immediately before loading. The load acts along positive Z for 50 calls of 4 ms. Zero means no movement resolved by the recorded poses.

| Scene | V5 | UNBIAS | FLOOR |
|---|---:|---:|---:|
| 10 mm | 0.00 | 0.00 | 0.00 |
| 10 mm · Y tilt | 55.34 | 23.30 | 23.51 |
| 10 mm · Z tilt | 2.98 | 0.00 | 1.49 |
| 1 mm | 540.61 | 547.02 | 547.05 |
| 2 mm | 1.52 | 0.00 | 0.00 |

## Deepest overlap reported during that same hold

These micrometres come from contact reports. They measure a different quantity from motion of the plate or final jaw spacing.

| Scene | V5 | UNBIAS | FLOOR |
|---|---:|---:|---:|
| 10 mm | 0.54 | 57.56 | 60.98 |
| 10 mm · Y tilt | 2.92 | 42.54 | 41.74 |
| 10 mm · Z tilt | 0.65 | 41.82 | 44.47 |
| 1 mm | 0.07 | 1.97 | 1.97 |
| 2 mm | 0.11 | 7.50 | 7.50 |

With a 3° Y tilt, FLOOR reduces peak vertical motion from 55.34 to 23.51 µm. The plate turns 0.157° instead of 0.410°. Reported overlap grows from 2.92 to 41.74 µm. Those changes alone cannot tell us whether the tilt is physically right.

## Why almost balancing the load still allows slip

In the 1 mm scene the external load starts at frame 250. The first reported normal impulse above 0.1 µN·s appears at frame 258 on all three builds. In the first 100 ms on FLOOR the gripper resists roughly 0.06515 N of the applied 0.10 N on average. The plate gains speed and moves 247.03 µm.

In the next 100 ms the inferred resistance rises to 0.09922 N. The plate is already moving. It travels another **300.02 µm**. The near balance of forces explains why its velocity changes little during that second window. It does not bring the plate to rest.

For these isolated scenes we infer average resistance from the external load minus mass times the change in vertical speed divided by the interval. This includes all vertical contact effects. The contact logs report normal impulses, so they cannot separate every source of vertical force.

The 2 mm case already has a reported normal impulse at frame 224. Both diagnostics keep measured vertical motion below the precision of these poses during the hold. After release, every free control has zero reported contacts and gains 0.01612903 m/s over 200 ms, as expected for a 1.24 kg body under 0.10 N.

## What survived the friction change

- For two freely sliding spheres, the unexplained 0.15625 N·s tangential impulse vanishes. An actual impact still transfers 0.25 N·s normally and 0.0625 N·s tangentially. All 120 predeclared FLOOR impulse checks passed.
- With a 500 µm initial overlap in the gripper, the plate keeps its 0.4 m/s sideways speed on the first call. The resting case reports zero speed, spin and normal impulses across 500 calls. Its overlap remains.
- For the two initially clear gripper impacts the first normal impulse remains 12.52157 mN·s. Later motion changes. In the 0.5 m/s closing test that starts embedded, the overlap reaches 653 µm by 10.1 ms.

## Included tables

[floor-jaw.csv](floor-jaw.csv) · [loads.csv](loads.csv) · [slide.csv](slide.csv) · [summary.csv](summary.csv)

Assisted by Codex
