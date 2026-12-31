# Two touches very close together

[Experiment index](../README.md) · Historical simulation notes · Closure

A perfectly centred plate stops the two fingers together in the rigid model. Shift the plate even slightly and one finger can hit first. The second impact can start a small alternating motion with **decreasing energy**, even with a perfectly inelastic collision rule. This is a distinct mechanism from the energy gain measured in the GPU speed-limit tests.

## Timing a driven grip

We started from the logged joint positions and velocities in three 10 mm drive arrangements. The nominal model centres the plate, enforces the linkage and adds the two half-drives when the squeeze is shared. We integrate the damped motor motion until first touch, solve the impact at that instant and apply the holding force only for the time remaining. The motor applies no instantaneous impulse.

For the shared drive at entry to frame 143, the first touch is 4,031.966 µs later. There is no push in the first 4 ms. Over 8 ms the two fingers together deliver 1.32942 mN·s of impact and 7.93607 mN·s of holding impulse. These figures describe the centred mechanical reference. The measured engine runs have additional contacts and rotation.

The timing check covered four recorded entries at 13 pass counts. In the original single-drive entry to frame 144, contact comes 63.438 µs into the call. With 63 passes, the first interval ends just 0.054 µs later. An endpoint-only calculation previously delivered 0.00101 mN·s by that time. The split calculation delivers about 1.32955 mN·s. They look very similar if we compare only the full 4 ms.

## Why a small second motion can be legitimate

These are synthetic controls. The two fingers together weigh 53 g and close at 0.025 m/s each. The 1.24 kg plate starts stationary. The fingers touch the plate at its centreline. A 400 N/m drive with damping 80 N·s/m acts throughout the continuous motion.

| Plate offset | Delay to second impact | Plate speed just after | Kinetic energy left |
|---|---:|---:|---:|
| Exactly centred | Simultaneous | 0 | 0 |
| 0.1 nm | 0.0976 µs | 0.941 mm/s | 0.572 µJ |
| 1 nm | 0.975 µs | 0.942 mm/s | 0.574 µJ |
| 10 nm | 9.691 µs | 0.954 mm/s | 0.588 µJ |

The fingers start with 16.563 µJ of kinetic energy. When one finger touches first, it pushes the plate toward the opposite finger. At the second impact, forcing both sides to remain in contact would require a pulling impulse. The first side releases. Reversing the offset reverses the motion. We followed the first 12 impacts in each offset case and checked momentum, damping losses, impact losses and stored spring energy. The actuator can supply work between hits.

The logged shared-drive gaps differ by about 0.2 nm, below the position precision available for that reconstruction. The synthetic offsets are sensitivity tests. They cannot establish a real offset or an impact order in that run.

## What finite contact duration changes

We also tried identical compliant pads with compressive force K times penetration times max(0, 1 − c times gap rate). This illustrative law stores spring energy and dissipates energy. For K = 100 million N/m and c = 100 s/m, reducing the offset from 1 nm to 0.1 nm reduced peak plate speed from 7.94 to 0.794 µm/s over the same 195 µs window. The rigid sequence instead retains a finite outgoing speed as the delay shrinks. The two laws make different assumptions about contact duration and rebound. No measured material properties were used.

This makes a fixed tolerance for merging impacts hard to defend from the rigid calculation alone. A candidate should preserve symmetric rest, resolve genuine one-sided strikes, and report its assumptions for contacts that occur too close together to distinguish.

This reference covers aligned, overdamped motion within the actuator limits. It does not change PhysX.

## Included tables

[alternating.csv](alternating.csv) · [centred.csv](centred.csv) · [compliance.csv](compliance.csv) · [observed.csv](observed.csv) · [offset.csv](offset.csv)

Assisted by Codex
