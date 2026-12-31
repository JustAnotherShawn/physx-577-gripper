# Report the solved motion until the island sleeps

[Experiment index](../README.md) · Historical simulation notes · Live-Velocity

The one-file GPU change corrected the false zero rates in the measured runs. Every commanded collision retained its predicted impulse and kinetic loss. The slider reported its actual motion while awake, including when its own counter had expired but a neighbour kept it moving. Direct link and joint getters still returned zero at sleep. Cache readback is a separate open check.

## What changed

The checked GPU module was rebuilt in isolation from commit 6dc53585. Relative to the matched checked build only PxgContext.cpp changed. Both island notifications remain. The diagnostic removes the premature zeroing of the host velocity data at counter expiry. The two native host executables remained the same SYNCPOSE builds. They already clear joint and body velocities at actual island sleep. This does not test the GPU change on a pristine host.

HELDAWAKE changed 24 scalar values across 468 measured rows and 72 input snapshots. They are the joint and slider rates in the six moving GPU lanes with an expiring slider counter at step 4 and the corresponding step 5 input snapshots. All are now ±0.9765625 mm/s as predicted by the measured travel. No positions, commands or impulses changed.

RESUME matched the later sleep timing already seen in four CADENCE control launches. Against that control, only 16 scalar values changed. All were zero rates replaced with the signed coasting velocity at step 4. The original earlier sleep control differed in 318 fields including one call of travel for isolated GPU bodies. Both comparisons are computed. The 16-field comparison uses the existing control with matching timing. This does not establish timing determinism.

All 24 commanded impacts across both native drivers and both processors measured 7.8125 mN·s and lost 61.03515625 µJ, matching the equal-mass plastic collision reference. These tests exercise spheres and sliders. The 10 mm gripper still requires separate contact, pressure, spin and release checks.

## Included tables

[differences.csv](differences.csv) · [held_scores.csv](held_scores.csv) · [held_states.csv](held_states.csv) · [impacts.csv](impacts.csv) · [resume_scores.csv](resume_scores.csv)

Assisted by Codex
