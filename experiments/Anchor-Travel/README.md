# Tracking real displacement between friction anchors

[Experiment index](../README.md) · Historical simulation notes · Anchor-Travel

PhysX 577 simulation.

Tracking motion from a common starting point reduced CPU pitch-rate RMS by 78–98% over the first 40 ms after removing a 0.9 N load. This held across all three starting tilts when intervention began at unloading. Switching it on during loading gave a weaker result at +0.30°, including **more** rocking while the force was applied.

## Measured CPU response

Each cell shows the RMS pitch rate in µrad/s over calls 300–309, followed by the signed pitch in degrees at 499. The load ended at 299 and the jaws began opening on 310.

| Initial pitch | Original | Change on 300 | Change on 250 |
|---|---:|---:|---:|
| −0.30° | 362.63 / −0.002526 | 7.03 / −0.000005 | 29.69 / −0.000855 |
| +0.30° | 341.66 / −0.008583 | 10.64 / +0.000005 | 201.49 / −0.001724 |
| −0.25° | 139.50 / −0.001792 | 30.70 / −0.000855 | 7.38 / +0.000005 |

At +0.30° the original and late histories entered call 300 together at +44.7 µrad/s. They ended it at −109.8 and −16.9. Changing the calculation from 250 produced a different incoming state of +22.3 and ended 300 at −458.0. Over the loaded interval this earlier switch raised RMS from 255.71 to 292.26 µrad/s. The late intervention isolates the response at release of the load. It cannot justify gating a fix on that event.

Both pads carried load on every held call. The early intervention opposed the nominal 180 mN·s impulse to within 0.030 mN·s, including the change in plate momentum. Peak absolute centre travel from 249 through 309 was below 0.015 µm for this intervention and below 0.783 µm across all CPU histories. Peak reported overlap remained below 0.657 µm. Normal support ended after 309. A small tangential impulse persisted on 310. All free-pulse checks passed.

Over 300–309 the sum of plate and jaw kinetic energy and nominal drive spring energy increased by 10.515, 3.941 and 21.852 nJ in the original histories. The corresponding decreases were 0.029, 0.111 and 0.953 nJ with the late switch, and 3.119, 3.703 and 2.036 nJ with the early switch. This balance omits contact storage and cannot establish passivity or the correct physical tilt.

## Intervention and controls

At anchor creation, choose a common world point from the jaw-side anchor. Store offsets of this same point in both local mass frames using normalized rotations and double precision. A new pair starts with zero error. A uniquely retained pair supplies the current separation of its two material points. Only the starting error supplied to CPU friction preparation changes. Contact selection, moment arms, force limits, drive and within-call evolution keep their original formulas. This host diagnostic needs extra state and assumes the two-site patches in this scene.

All three runs used the same seven instrumented CPU libraries and unchanged ROT V5 GPU module. The off output matched the pinned independent control byte for byte. All nine GPU histories matched. Prefix, entering state, reported geometry, anchor and internal operand checks passed. Each run supplied 1,970 preparation records with no unresolved sites. Twelve sites per run lacked a matching report outside the held interval. Every held site was audited.

The late switch changed 120 of 120 starting vectors. The early switch changed 599 of 600 while loaded and 120 of 120 after unloading. In the latter ten calls, unique carries rose from 58 of 120 off to 108 late and 110 early. RMS carried travel was 7.238, 0.432 and 4.856 nm respectively. These populations differ as the trajectories diverge. The nonzero values confirm carried displacements survive, but a true sliding load is needed to test the friction response. Initial impact occurred before both switches. GPU controls do not test a GPU implementation of the intervention.

## Included tables

[anchortravel_cases.csv](anchortravel_cases.csv) · [anchortravel_predictions.csv](anchortravel_predictions.csv) · [anchortravel_windows.csv](anchortravel_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
