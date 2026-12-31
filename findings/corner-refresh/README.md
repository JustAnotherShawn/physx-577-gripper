# REFRESH045 · Moving corner on the RTX 3090

Assisted by Codex

The first changed rigid-body motion was exactly at the predicted **frame 169**. Stock, V5 and the diagnostic all start responding at frame 118. The initial V5 and diagnostic normal impulses agree at 174.698 µN·s. The correction acts later in sustained contact.

| Peak geometric overlap for +0.1 mm offset | Stock | V5 | V5 with earlier refresh |
|---|---:|---:|---:|
| First 60 ms | 1.662 µm | 3.537 µm | 1.487 µm |
| Full 125 ms | 7.497 µm | 7.730 µm | 1.573 µm |

The diagnostic tries the one-point translation test on a retained four-point convex patch with a single nonpositive separation. The result implicates contact persistence in the V5 corner regression. It does not prove the rule generalizes. Other four impact tests and all four gripper tests had the same recorded state and contact streams as V5. No yaw or loaded-grasp checks of this combination were included. Keep it separate from the focused candidate.

These are maximum depths reconstructed from recorded binary body poses by separating-axis tests. The two windows use frames 0–239 and 0–499 inclusive at 250 µs. Equality flags and first differences are relative to V5. A first difference of −1 indicates equality. See impacts.csv, grips.csv and predictions.md. Source and loaded-module receipts for all nine runs were verified before comparing. The startup loader diagnostic was present, with the expected CUDA library subsequently observed in each live process. The archived streams start at GPU and finish at SUMMARY.

## Replay
With Python 3.10 or later run `python3 -B replay.py` from this directory. The verifier checks the manifest, the recorded build and live module evidence, setup and trajectory hashes, then recalculates the three tables in a temporary directory. This release contains measurement streams and selected build and loaded-module fields. The local manifests cover the published extracts. The verifier checks their internal consistency without recreating a build. Recorded V5 and diagnostic hosts match. Stock used a different executable, with equivalent case inputs and matching setup records.

To examine the diagnostic independently, apply v5.patch to revision `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`, then refresh045.patch. Use a separate source tree. Never combine these patches with PLANAR046.
