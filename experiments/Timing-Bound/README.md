# One pressure history cannot explain both the travel and the exit speed

[Experiment index](../README.md) · Historical simulation notes · Timing-Bound

**For the −0.30° close at call 146 we can reject every timing of ordinary dry contact under the tested limits.** A single inequality combines the translation of the plate with its final linear and angular momentum. It uses the total normal impulse on each pad. Pressure may move between corners at any time, and the fingers may supply energy through the drive. The test still fails on the CPU and RTX at all four velocity counts.

The plate travels about 3.43 µm less far upward than it would if it coasted from entry. Its final velocity alone does not say when it was pushed down. That missing travel puts a second demand on the very same pressures. The combined demand exceeds what the pads can provide. In the least discrepant run the upward travel would have to increase by more than 1.06 µm beyond the allowed error, if the other observations are retained. This number is a lower bound on the inconsistency expressed as an equivalent change to one observable.

| Velocity passes | CPU excess | RTX excess | CPU equivalent travel, µm | RTX equivalent travel, µm |
|---:|---:|---:|---:|---:|
| 1 | 6.93 | 5.41 | 2.24 | 1.75 |
| 4 | 6.94 | 4.26 | 2.24 | 1.38 |
| 16 | 6.98 | 3.31 | 2.25 | 1.07 |
| 32 | 6.99 | 3.72 | 2.25 | 1.20 |

The excess is a weighted sum of impulses in µN·m·s after all allowances, including 60 nm in vertical travel. The projection uses the recorded plate states. Substituting internal CPU motion gives excesses of 7.00–7.06. No angular displacement measurement is needed. The test deliberately permits any time profile, a larger friction coefficient, extra pressure, moving application points and varying normals.

## Where to look

On the CPU, the accumulated vertical shear assigned to the plate by the left jaw reached −1379 µN·s at position visit 39. That is when the right pad first carried positive normal impulse. By visit 47 the left estimate was positive, and it reached +1274 µN·s by the last position visit. The plate had already moved during those earlier updates. The final velocity passes alter the impulses without altering the displacement.

At one velocity pass, the left pad's contribution to the combined projection from the solver records is 73.21 against an expanded capacity of 63.97 µN·m·s. The right contributes 82.21 against 84.15. With 32 passes the left excess persists at 9.46 and the right has 2.10 to spare. The partition uses internal numerical updates. The combined test independently uses the measured plate motion and needs no assumption that a solver iteration itself is a physical collision.

Testing each time weight separately can miss the problem. They cannot use the same normal impulse twice. The combined inequality rules out an alternative shared allocation for this case.

The first right overlap occurs one position visit after both right normal impulses start. The linkage removes most of the right finger's predicted outward speed on that first contact. A raw gap reconstruction matched all 128 subsequent right-site gaps exactly.

These observations locate a conflict between motion accumulated during the call and the final impulse reports. They do not determine the correct final tilt, prove a delayed refresh, or establish that every downward revision of a contact impulse was wrong. A different support region, additional unreported loads, an independent couple or a different constitutive law would require a new test.

## Included tables

[byjaw.csv](byjaw.csv) · [capacities.csv](capacities.csv) · [certificate.csv](certificate.csv) · [early.csv](early.csv) · [gap.csv](gap.csv) · [moments.csv](moments.csv) · [solver.csv](solver.csv) · [sweeps.csv](sweeps.csv) · [temporal-sites.csv](temporal-sites.csv) · [temporal.csv](temporal.csv)

Assisted by Codex
