# The moving pair

[Experiment index](../README.md) · Historical simulation notes · C1-Momentum

**RTX 3090 result · 30 December 2026 · C1 fails conservation of momentum**

Move two freely floating 1 kg spheres together at +1 m/s. Their relative speed is zero. Give them the same 0.5 mm initial overlap as a pair at rest. After one 100 µs call the C1 simulation leaves one sphere travelling at +1 m/s and the other stationary. There is no wall, drive, gravity, damping or friction to take the missing 1 N·s. At rest the same pair stays at zero relative speed.

The overlap is deliberately inconsistent. We can still require equal and opposite internal impulses. A common change of inertial frame must preserve relative motion, regardless of how we choose to repair the geometry.

## First recorded endpoints

| Build | Initial speeds (m/s) | Final speeds (m/s) | Pair momentum change (N·s) | Relative kinetic energy (J) |
|---|---|---|---:|---:|
| V5 or C1 disabled | +1, +1 | +1, +1 | 0 | 0 |
| C1 | 0, 0 | 0, 0 | 0 | 0 |
| C1 | +1, +1 | +1, 0 | −1 | 0.25 |
| C1 | −1, −1 | 0, −1 | +1 | 0.25 |

Both 4 and 64 position passes produced these results with one velocity pass. The moving pair retained about 300 µm of overlap, versus 350 µm for the pair at rest on C1. The lab-frame kinetic energy of the +1 pair fell from 1 J to 0.5 J. Looking only for increases in that total would have missed the failure.

With 20 µm initial clearance the coasting and closing controls kept the pair momentum to within 0.000001 N·s. For initial overlap and 0.5 m/s relative approach, the largest measured absolute error across the C1 run was approximately 1.25 N·s. The V5 and disabled-C1 log files match byte for byte.

## Why the patch can do this

The initial 1.5 N·s push is symmetric. The two speeds become +2.5 and −0.5 m/s. The release uses each body’s speed in the world frame, returning 1.5 N·s to one side and 0.5 N·s to the other. The remaining scalar impulse is set to zero. That leaves a net change of −1 N·s. These intermediate impulses come from the calculation. The initial and final body states are measured.

A candidate must preserve a common translation and close the pair momentum balance. Test that alongside the existing braking, slip, overlap, spin and delayed-launch cases before considering it a fix. The independent 41-grip and other regression checks are tracked separately.

A is a free single-link articulation, B an ordinary dynamic sphere. Both have 1 kg mass and 1/64 m radius. The articulation constraint force mixing scale is zero. The native host ran once per build on the same machine, with CPU and GPU records in each log. Each of the three runs recorded 624 states across 12 lanes, 2 pass counts, 2 backends and 13 times including the initial state. One shared host executable was used. The three loaded GPU binaries were individually verified. No timing or performance inference is intended.

## Included tables

[boost.csv](boost.csv)

Assisted by Codex
