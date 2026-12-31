# A clean first call can hide a larger push on the second

[Experiment index](../README.md) · Historical simulation notes · Localstep

**Accumulating jaw travel close to zero helped most when the same travel was used for both the stored joint position and the solver displacement.** Using it only in the contact solver removed the immediate coasting impulses, then produced a 69.499 µN s transient on the next call. Updating only the joint position made every one of the 32 moving examples register an internal impulse on call one.

## Coasting from exact contact

For each mode the same 32 mass-dependent speeds and offsets were tested twice in succession. The 32 static and 32 single-increment controls never produced an impulse. The first and second columns count calls with any positive normal accumulator, even if fully withdrawn. The last two columns show the peak second-call accumulator and largest absolute second-call gap error on either face.

| Local travel applied to | First | Second | Peak µN s | Error nm |
|---|---:|---:|---:|---:|
| Neither | 28 | 16 | 10.038 | 22.574 |
| Solver displacement | 0 | 16 | 69.499 | 22.564 |
| Stored joint position | 32 | 16 | 5.261 | 1.314 |
| Both | 0 | 4 | 6.318 | 1.120 |

All four remaining impulses in the combined mode vanished from the final report. Their first positive visit and peak value match the Mac prediction. Each starts at the boundary where the new contact is prepared from rounded positions. The signed time weights for these four solver histories fall outside the physical compressive interval by more than 0.1 µN s. The endpoint-only travel test passes. Both checks are useful.

## Real impacts

The 78 impact histories retain PROTECT auto in all four modes. It acts only in the first call of the same 28 eligible heavy-object releases. At the end of call two the combined mode reduced the worst speed error for those 28 from 0.0012353 to 0.00000135 mm/s and the worst gap error from 13.241 to 1.073 nm. All 14 previous endpoint travel failures disappeared.

Regressions remain. Compared with the control, 12 of 28 first-call overlaps worsened. Sixteen ended that call in overlap. On call two a physical coast was expected but 11 showed a transient, five reported a positive final impulse and 12 ended in overlap. The worst remaining reported impulse was 0.003324 µN s. One time-weighted impulse still violated its interval by more than 0.1 µN s.

Of the other 50, eight require a second impact during call two. All eight delivered a positive impulse on the expected face in every mode. The largest per-face impulse error during that call fell from 16.463 to 0.01212 µN s with both changes. Pose alone worsened it to 44.984 µN s. Another eight histories with ±0.0625 nm starting offsets still fail the 0.01 mm/s speed screen under the combined change. Their two initial solver separations round to equality. Worst speed error reaches 2.5 mm/s. No energy or momentum screen failed in this experiment. This is an axial passive diagnostic. It cannot establish the correct treatment of near-simultaneous real impacts.

In summary.csv the time-weighted check W_fail tests 0 ≤ W ≤ J separately per face with a 0.1 µN s allowance. The endpoint travel test allows 1 nm and 0.1 µN s. The slope and impulse screens are diagnostics. The carry-prediction.csv file forecasts replacing the second call's prepared distances with the starting clearance plus measured first-call relative travel. No carry intervention occurred in this run.

## Included tables

[carry-prediction.csv](carry-prediction.csv) · [prediction.csv](prediction.csv) · [summary.csv](summary.csv)

Assisted by Codex
