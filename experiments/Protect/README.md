# The two corrections work together in native CPU simulation

[Experiment index](../README.md) · Historical simulation notes · Protect

In all 28 eligible releases, the ordinary solver missed the 0.01 mm/s face-speed screen. Protecting the first impact impulse reduced that count to 14. Also removing the residual gap bias on the second face during the velocity passes reduced it to zero. **All 28 remained within the speed screen through the next call with both changes disabled.** The plate's travel and contact geometry still show errors.

These are checked PhysX CPU measurements from an isolated 1D test with passive jaws. The GPU was an unchanged control. The test hook is unsuitable for concurrent scenes, and no driven or tilted gripper was patched.

## First 62.5 µs

Maxima across the 28 eligible inputs against nominal rigid, geared, plastic impact mechanics. Speed and gap take the larger absolute error on either face. Load is cumulative impulse.

| CPU mode | Speed error mm/s | Impulse error µN s | Gap error nm | Overlap nm |
|---|---:|---:|---:|---:|
| Off | 2.71994 | 302.495 | 96.974 | 1.105 |
| Bound | 0.81980 | 41.668 | 1.959 | 0.645 |
| Auto | 0.00124 | 0.0561 | 1.959 | 0.645 |

Every active case improved speed, load and maximum absolute gap error. Eight still had more overlap than off, by up to 0.620 nm. No first-call kinetic energy gain occurred in this subset. All timing screens passed in the first call. The predicted auto endpoint impulses agreed within 0.000044 µN s and face speeds within 0.0000014 mm/s. The substep packets through the position phase agreed between bound and auto. The velocity bias changed in 112 of 224 selected visits.

## Next 62.5 µs

Here the physical solution coasts without further pressure. In auto the CPU nevertheless showed a positive intermediate accumulator in 20 cases, peaking at 10.056 µN s. Eleven retained a nonzero reported push, at most 0.0311 µN s. Sixteen ended in overlap. The travel-versus-impulse screen failed in 14, up from five in off. Worst gap error grew to 13.241 nm. This regression is visible even though the peak face-speed error stayed below 0.00124 mm/s. The next test starts from exact co-motion to isolate the rounding of jaw and plate travel from the preceding collision.

## Evidence

A fresh checked build added only the ninth patch to the eight-patch control. A single host ran off, bound and auto in sequence. All 276 manifest entries verified. The off output and all CPU packets matched ONSETS exactly. All GPU outputs and inactive CPU controls stayed unchanged. Local replay verified 67,392 CPU contact visits.

## Included tables

[follow.csv](follow.csv)

Assisted by Codex
