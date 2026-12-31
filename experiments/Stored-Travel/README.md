# The smallest opening a stored jaw can represent

[Experiment index](../README.md) · Historical simulation notes · Stored-Travel

**Rounding the joint coordinate upward can still leave the actual jaw inside the plate.** A test that also checks the rounded world position prevented every endpoint overlap in this sample. It left a positive gap at the face that should be closed in all 266 active stress cases. A second calculation forcing exact contact instead moved the plate away from the travel implied by the time-weighted impulses.

This is a first-call offline test of the passive axial sphere pair. ONSETS selected two distinct impacts and a heavier object using only the prepared gaps and masses. All variants keep the resulting guarded speeds, reported impulses and kinetic energy unchanged. No native engine, driven motion or tilted contact is tested here.

## Measurements

The stress set contains 518 rows. The guard selected 266, including both row orders. The original ONSETS matrix gives another 56 selected rows across 28 geometries and both orders. Some geometries overlap across these sets. The remaining cases do not use a travel correction. Error is measured against an independent exact plastic impact solution initialized from the stored binary32 entry pose, speed, mass and step length.

| Store rule | Stress overlaps | Worst gap error, nm | Cases worse than guarded | Supposedly closed face now open |
|---|---:|---:|---:|---:|
| Guarded original | 160 | 4.467 | 0 | 117 |
| Guarded with outward check | 0 | 5.399 | 126 | 266 |
| Time-weighted, nearest float | 146 | 1.127 | 42 | 128 |
| Time-weighted, round joint up | 108 | 1.358 | 50 | 166 |
| Time-weighted, one outward increment if needed | 82 | 1.358 | 48 | 192 |
| Time-weighted, check joint and world pose | 0 | 1.757 | 84 | 266 |
| Time-weighted, account for gap uncertainty | 0 | 1.757 | 140 | 266 |
| Force exact closure on the position grid | 0 | 1.639 | 88 | 0 |

Worst gap error takes the maximum absolute error over both faces. Worsening counts require more than 0.000001 nm additional error. Overlap means any strictly negative gap from stored centres, with no tolerance. In the 56 original selected rows, checking joint and world pose also gives zero overlap and 56 false openings. Its worst gap error there drops from 2.039 to 1.085 nm.

## Travel from prepared contact rows

Let m be total jaw mass, M object mass, c incoming speed magnitude and T the call duration. The small and large prepared gaps are a and b. Define d=1/m+1/M and r=(M−m)/(M+m). For the selected ordered two-hit cases, integrate the first impulse through its remaining flight time and the second through its own remaining time. The two impulses J and time weights W in arrival order are

J1 = c/d                      J2 = c(1−r)/d
    W1 = (c−a/T)/d                W2 = (c−b/T)/d − r W1

For a left-first case, the desired plate displacement is T(W1−W2)/M. Negate for right first. Each jaw's opening displacement is T(−c+(W1+W2)/m). A separate exact rational two-row calculation verifies both impulses and weights. The travel predictor uses only the prepared separations and model parameters. The unrounded plate offset is not recovered. Its stored entry coordinate is used when adding displacement. The exact event calculation is used only for verification.

## Why the second rounding matters

The joint coordinate q is near 5 mm. Its float spacing is about 0.466 nm. The centre magnitude, computed as float(R+q), is near 10 mm with spacing 0.931 nm. The two roundings occur in sequence. One upward increment of q can leave the centre unchanged. Both the joint-space and the stored world-space gaps must be checked against the final stored plate position x. For this symmetric fixture the required condition is

min(q−R, float(R+q)−2R) ≥ |x|.

The both rule advances q by one binary32 spacing until this holds, keeping the two geared jaws symmetric. At most three increments were needed after time weighting. The interval rule avoids inspecting final x even during rounding. It uses the plate centre estimated from the prepared gap difference plus predicted displacement and reserves half a centre spacing plus 2⁻⁴⁶ m for the final plate rounding. This covers initialized centre error in this fixture. It is more conservative and opens the supported face by up to 1.694 nm.

With both checks, the largest spurious separation at the supported face is 1.202 nm. Repeating the binary32 sphere distance subtraction still reports a strictly positive separation in 144 cases. A free continuation of 62.5 µs using the guarded velocity would leave a positive gap in 263 cases. This is a diagnostic extrapolation. A positive prepared gap does not prove that the next solver call will skip the contact.

Eight stress rows place the released face closer than the supported face even after both checks. In stress row 114, a 53.1 g plate starts at −117.745365 nm. The exact opening at the first face should be 0.256444 nm while the second gap is zero. The outward result is 0.661012 and 1.201634 nm, respectively.

The symmetric stored centres impose a discrete limit. Exact support means |x| equals float(R+q)−2R, so the other gap equals twice that quantity. Its smallest positive value near these coordinates is 1.862645 nm. A physical opening below this size cannot coexist with exact support and an exact opening magnitude in these stored poses.

The snap diagnostic rounds the prepared estimate to the nearest world spacing with at least one increment in the correct direction. It moves the plate to keep support closed. The difference from predicted travel, expressed as M times displacement error divided by T, reaches 11.047 µN s, compared with 0.000010 µN s for the both rule. This is a discrepancy in the predicted time-weighted impulse. It does not establish a change in final momentum or rule out every alternative impulse history. These tradeoffs argue for separately tracking fine contact travel and validating its consistency at later calls before proposing a correction.

## Included tables

[summary.csv](summary.csv)

Assisted by Codex
