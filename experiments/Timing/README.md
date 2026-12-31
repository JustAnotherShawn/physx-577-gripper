# Starting the load 40 ms later

[Experiment index](../README.md) · Historical simulation notes · Timing

The 1 mm plate slipped **94% less on V5 and 92% less on FLOOR** when we shifted the same 0.10 N load by ten simulation calls. The original test started applying force 32 ms before the jaws produced their first measurable normal impulse.

We changed one condition in the test host. The 200 ms load moved from frames 250–299 to 260–309. The release stayed at frame 310. Both versions used 4 ms steps, the same plate and drive settings, and the same later free-motion control.

| Peak movement along Z | Original timing | 40 ms later |
|---|---:|---:|
| 1 mm plate · V5 | 540.61 µm | 32.48 µm |
| 1 mm plate · FLOOR | 547.05 µm | 42.77 µm |
| 2 mm plate · V5 | 1.52 µm | 1.19 µm |
| 2 mm plate · FLOOR | 0.00 µm | 0.00 µm |

V5 is the geometry baseline. FLOOR is the experimental build that separates old overlap from the normal and friction estimates. Zero here means no movement resolved at the recorded precision.

## What those first eight calls cost

In the original 1 mm experiment, the engine reported eight contact points on each of those calls. The gap was still positive and the reported normal impulses were zero. The plate gained 0.002581 m/s, just what 0.10 N acting on 1.24 kg for 32 ms would produce in free motion. By frame 258 the grip had to stop a moving plate while supporting the continued push.

With the later start, all 50 loaded frames already had a positive normal impulse. The 2 mm plate was already under compression at either start. In all eight runs the no-contact control gained 0.01612903 m/s, as expected. Captured starting states and the motion through frame 249 matched within each comparison.

For a test of holding capacity, record how much force the jaws are already exerting when loading starts. Keep the original timing as a separate test of catching a moving load. The timing change is a diagnostic control. It leaves the gripper’s overlap problem open.

## What if the impact itself falls between calls?

The following experiment isolates this question with a free pair. It does not assume that every gripper failure has the same cause.

## How a real collision disappears

We started two spheres far enough apart to know when they should meet. One 4 ms call took them to a 500 µm overlap with almost zero closing speed. From that frame alone they looked like two objects placed on top of each other at startup. In fact, they should already have hit and separated.

The first sphere weighs 1 kg and moves upward at 1 m/s. The other is identical and moves downward at 1 m/s. Each radius is 15.625 mm. There is no friction, gravity, motor, bounce or continuous collision detection. We tested two initial X spacings, one that gives a glancing hit and one that guarantees at least 50 µm of clearance.

## Change the timing

Each schedule reaches the same nominal time, 4 ms after launch. The contact offset is the combined distance at which the solver can begin handling the pair. It does not change the physical radius. The split schedule divides time at the theoretical impact instant for the hit lane and uses those same times for the near miss.

## The missing impact

The hit lane starts with a gap of 523.61 µm. The centre spacing along X is 30.75 mm and the relative starting Y distance is 8 mm. For free motion the distance between centres in millimetres is **√(30.75² + (8 − 2t)²)**, where t is in milliseconds. Equating that distance to the diameter gives first touch after **1.216118 ms**.

The inelastic normal impulse is 0.178168 N·s. It puts the first sphere at (+0.175318, +0.968256) m/s, with the second moving oppositely. By the 4 ms mark the gap should be **+476.620 µm**. Total angular momentum about the pair’s centre stays at 0.03075 kg·m²/s and kinetic energy drops from 1 to 0.968256 J.

- With a 100 µm combined offset, the first 4 ms call misses the impact entirely. Each centre ends within 3.3 nm of the position used by a separate test that began overlapped. The incoming normal speed has fallen below 0.000001 m/s without a collision impulse.
- With the same offset, splitting at first touch gives **+476.622 µm**. Forty equal 100 µs calls give +481.93 µm.
- With a 1,000 µm offset, the split gives **+944.805 µm**. The pair already qualifies for a response at the start, before the direction of the actual collision is known.

There is a useful check on the history. Running the nominal sideways velocities backwards from the overlapping pose increases the spacing. The spheres would have first touched 2.783882 ms earlier. Starting in overlap carries no evidence that they really followed that path. A previous valid pose makes the distinction possible in this controlled case.

## A push on a near miss

The second lane has 31.30 mm X spacing, wider than the diameter throughout the free trajectory. Its correct impulse is zero. Yet with a 1,000 µm combined offset, four equal calls produce 0.063768 N·s and the split schedule produces 0.175135 N·s.

For the last of the four calls, the physical gap starts at +113.83 µm and ends at +50 µm on the free path. Project the motion onto the normal from the start of that call and the estimated end gap is **−13.70 µm**. That single direction predicts a sideways velocity of 0.063638 m/s. The GPU gives 0.063638 m/s. This is a motion-based explanation. We did not trace the internal passes.

## What the comparison establishes

V5 is the geometry baseline. FLOOR removes the initial overlap’s contribution to the normal velocity and friction estimates for these pairs. **597 of 600 recorded rows match**. All three differences occur on an additional 100 µs call after the comparison time. The earlier missed impact and near-miss deflection survive both changes. Neither build represents a verified fix.

The narrow one-call miss is possible under discrete stepping with continuous collision detection disabled. These sphere controls distinguish timing, projection and recovery. The driven gripper has flat pads, multiple contacts and rotating bodies. Its actual first-touch history must be checked separately.

In the CSV, mode 0 starts overlapped or clear at the nominal comparison time, mode −2 is the split, and positive modes are equal call counts.

## Included tables

[comparison.csv](comparison.csv) · [load-comparison.csv](load-comparison.csv) · [times.csv](times.csv)

Assisted by Codex
