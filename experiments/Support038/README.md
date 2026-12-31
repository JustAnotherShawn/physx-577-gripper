# Support038 · When should the plate rock?

[Experiment index](../README.md) · Historical simulation notes · Support038

A centred plate at rest stays aligned under the specified motor load exactly when the right contact lies between the two left contacts, including the endpoints. The left contacts are at ±30 mm in this reduced geometry. At either endpoint one corner carries no force but stays tangent. Outside that span one left corner lifts while both jaws remain loaded during the 62.5 µs interval studied.

| Right offset | Normal forces at start (+, −, right) in N | Angle at 62.5 µs | Open gap |
|---|---|---|---|
| 0 mm | 0.5, 0.5, 1 | 0 | None |
| +30 mm | 0, 1, 1 | 0 | None |
| +120 mm | 0, 1.369863, 0.445205 | +0.151005 µrad | + corner, 9.060284 nm |
| −120 mm | 1.369863, 0, 0.445205 | −0.151005 µrad | − corner, 9.060284 nm |

At +120 mm the spring releases 13.590417 nJ. The plate and jaw coordinate gain 13.511669 nJ together and the damper takes 0.078748 nJ. The opening is physical in this model. For the aligned static cases the exact reference is zero motion.

This calculation assumes three fixed linear contact rows with zero starting gaps and speeds. It excludes friction, compliance, gravity and impacts. Geometry changes, real contact manifolds and initial motion can change the result. This is a Mac calculation, with no engine patch or new hardware test.

## Evidence and original replay

The original replay checked the input hashes, regenerated two copies of support.csv and compared both against the frozen hash. It compared an independent closed solution to all 7,826 numeric fields in 301 rows, checked the signed thresholds and ran 98 checks of the answer. The table spans −150 to +150 mm at 1 mm spacing. The separate hand-calculation checks also cover +300 mm. Columns ending in `_W_uNs` are impulses weighted by the fraction of the step remaining, ∫(1−t/H)N(t) dt, in µN·s. The drive impulse is signed.

## Included tables

[support.csv](support.csv)

Assisted by Codex
