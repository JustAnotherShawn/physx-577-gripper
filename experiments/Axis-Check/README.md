# NORMALRUN577 cached directions against box geometry

[Experiment index](../README.md) · Historical simulation notes · Axis-Check

The two-axis expression chose an exact maximizing axis on **2,858 of 2,858** CPU hook poses. Every predicted vector matched that axis rounded to binary32. The largest angle from the unrounded winner was 0.000160 µrad. These are offline predictions at recorded poses. Feeding the selector back into the solver can produce different poses and requires another check.

| Mode | Cached pairs | With callbacks | Numerically changed | Peak chosen error, µrad | Chosen above 2 mrad | Above 2 mrad during overlap |
|---|---:|---:|---:|---:|---:|---:|
| off | 934 | 922 | 0 | 5,236.125 | 264 | 247 of 876 |
| jaw | 990 | 978 | 307 | 934.839 | 0 | 0 of 936 |
| plate | 934 | 922 | 291 | 5,235.993 | 32 | 14 of 875 |

These peaks include retained directions. Jaw requested 319 replacements. Twelve left the vector unchanged. Its largest changed error was 934.834 µrad on the right at −0.30° call 164. The slightly larger left error on that call came from the retained normal. The plate peak occurred during approach at call 132 with the jaws still separated from the plate. During overlap the peak reached 5,194.099 µrad on the right at −0.30° call 137. Angular thresholds here are descriptive.

## How it was checked

For each hook use its actual jaw and plate transforms and the cooked box vertices from that history. Check the vertices against the pinned baseline, compare poses with incoming actor telemetry and compare emitted callbacks when present. The off log matches the ANCHORSTART whole baseline byte for byte. Each mode has 12 hook rows without a callback. Regenerated pairs bypass this hook.

The independent SAT calculation projects all eight corners of each shape onto three face axes per body and nine cross products, skipping zero vectors. Rational coordinates encode the normalized rotation of the recorded plate quaternion. Integer comparisons rank the signed interval gaps divided by axis length exactly. The sign points from plate toward jaw. The winners were 1,381 plate Z faces, 1,423 plate Y × jaw Z edge axes and 54 cases where that same edge direction also equaled jaw X. There were no ties between distinct directions. Exact ranking holds for the logged numbers only. Some margins fall below 0.000004 nm.

The proposed shortcut uses the sign of the plate Z axis's vertical component toward the jaw to choose between those face and edge directions. Double intermediates produce a binary32 vector. Exact midpoint checks verify correct rounding of the reference vector components. A shifted control moving the plate down 50 mm defeats the shortcut. Its validity depends on this scene's extent and alignment.

A negative maximum gap measures box overlap. A positive gap is a separation along an SAT axis. The winning direction identifies the limiting support feature of this pair. Other cached sites may need different directions. Projecting along a skewed normal can move the support point far along the body. The reported loss in projection gap therefore measures neither local penetration nor a physical force error. No inference about stability follows from these angles alone.

For another run with the same scene and record format, call `check.audit(mode, log_path, trace_path, check.scene(reference_path)[0])` after verifying the files. For an individual pose use `a = sat.sat(bounds, jaw_name, jaw_pose, plate_pose)` then `sat.compare(a, vector)`. Poses are XYZ followed by quaternion XYZW. Only identity jaw rotations are supported.

## Included tables

[summary.csv](summary.csv)

Assisted by Codex
