# PhysX 577 | Keeping the unrepresented fraction of a rotation

This offline model tests whether carrying the part of an angle lost on the last call helps the next call. It cannot change contact impulses or diagnose the cause of residual spin. The engine and the measured rates were left untouched.

For each of the 72 ROT V5 free-spin histories, the model starts from the recorded quaternion and replays each measured world angular rate. One calculation normalizes and rounds to binary32 after every rotation. A second calculation also saves the four component differences as binary32 values, adds them back at the start of the next moving call, then performs the same rotation and rounding. An unrounded binary64 chain provides the reference. All three use the same mathematical sine, cosine and binary64 intermediate arithmetic.

| GPU starting at −90°, 1 ms calls | Measured turn | Model rounding each call | Model carrying the remainder | Reference |
|---|---:|---:|---:|---:|
| 15.259 µrad/s | 0 | 0 | 3.87751 | 3.90625 |
| 30.518 µrad/s | 0 | 0 | 7.83931 | 7.81250 |
| 244.141 µrad/s | 43.15837 | 64.73756 | 62.54592 | 62.50000 |

Turns and angle errors are in microradians. Across all the free-spin samples, the worst instantaneous error was 7.81352 in the first model and 0.08367 in the second. In 16 additional synthetic runs, we applied changing 3D rates, paused for 64 calls and reversed the sequence. The peak error fell from 1.59842 to 0.08950 or less.

Rounding the normalized pose in the model can give different results from the engine, as the third row illustrates. Neither model reproduces the entire finite-precision solver. This comparison isolates the storage decision within the same high-precision update. A production implementation would need a policy for externally assigned poses, sleep, state serialization and contact geometry, plus cost and regression measurements. This experiment carries 16 extra bytes per orientation and does not establish that this is an appropriate implementation.

Run `python3 -B experiment.py` in a working copy to recreate storage.csv and reversals.csv from the pinned SLOWSPIN577 table. The reversal test measures full 3D angular distance. Its ideal, round_each and carry columns are Y projections, while all error columns measure 3D distance.

Assisted by Codex
