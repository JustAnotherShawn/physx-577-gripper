# Saved controls

Follow the [procedure](../docs/testing.md). Start with [initial signed gaps](initial_gaps.csv), [live inputs](initial_live.csv), [outcomes](outcomes.csv), [step histories](series.csv) and [extended trials](extended.csv). Compare [velocity-pass variants](passes.csv) with the [hexadecimal pose and mass extracts](pass-words.csv). Pose words start with XYZ and quaternion XYZW followed by velocity. The independent decoder in [verify.py](../verify.py) transforms the plate offset into the world frame.

The [coasting summaries](coast/coast.csv) pair stock and V5 at six moving-jaw starts. Each `coast/raw/coast-stock-*/energy.csv` contains both arms, including the initial state. See [the worked example](../docs/coast.md).

For ordinary holds compare approach, sustained support, loaded support and release separately. In the archived 4 ms load tests the +0.1 N Z load starts at frame 250 and ends after frame 299. Release starts at 310. Frames 440–489 provide the free-motion comparison. Compare both sides of the [loaded controls](../labs/support/measurements/load.csv) with [the static grasp](../labs/support/measurements/pinch.csv).

Assisted by Codex
