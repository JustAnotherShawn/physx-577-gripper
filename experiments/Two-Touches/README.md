# When the second finger pushes too soon

[Experiment index](../README.md) · Historical simulation notes · Two-Touches

The RTX 3090 registered a push from a finger that still had daylight between it and the plate. We can now separate **two opportunities for that push** in an isolated one-dimensional test. Fixing the last one alone leaves the earlier one.

Both fingers close at 25 mm/s, the right finger already touches the plate and the left starts a known distance away. The call lasts 1 µs. The two fingers weigh 53 g together and the plate weighs 1.24 kg. The ideal linkage makes the jaws move at equal speeds in opposite directions. In that model, the right strike slows the whole linkage and the plate moves left. The left gap then closes at about 2.05 mm/s. Extrapolating from the 25 mm/s approach speed would put the second hit much too early.

| Shared drive, one pass | Default order, lane 16 | Contacts last, lane 18 |
|---|---:|---:|
| Initial left clearance | 7.451 nm | 29.802 nm |
| Left arrival in the rigid calculation | 3.626 µs | 14.391 µs |
| Expected left impulse through 1 µs | 0 | 0 |
| Left impulse before time advances, replay | 0.4553 mN·s | 0 |
| Final left impulse, measured on V5 | 0.4792 mN·s | 0.2337 mN·s |
| Left clearance at the end, from joint motion | 3.265 nm | 4.279 nm |
| Left clearance at the end, from rounded world positions | 3.562 nm | 3.202 nm |

The left finger is clear by either reconstruction. The joint calculation uses the exact entrance geometry and adds signed joint travel and plate translation. The world position of a jaw has 3.725 nm spacing here, so that second estimate is coarse. The sign of the gap is robust in these two cases. Both tests use exact binary increments of the entrance distance. They do not assume that the original gripper scene really had a nanometre offset.

## The two decisions

In lane 16 the replay visits the left contact first. It sees 25 nm of possible closing travel for a 7.451 nm gap. It starts braking before the right contact and linkage have established the new closing speed. The velocity pass adds another 0.0239 mN·s. In lane 18 the left contact correctly starts with zero impulse. The final velocity pass sees another possible interval of closing travel and starts an impulse even though that pass advances no time.

The GPU measurements are the entry and exit states and contact impulses. The intermediate values are [reconstructed from the equations](stages.csv). A frozen prediction matched all 208 GPU outcomes across two contact orders, two drive distributions, four combinations of step length and pass count, and 13 clearances. Each prediction covered three velocities and two impulses within 0.000001 in SI units. The largest velocity error was below 0.009 µm/s. CPU runs were controls. The GPU prediction was specific to its row order and did not reproduce all CPU outputs.

The rigid solution can close an initial left gap of at most 2.051 nm within 1 µs. The [two solver visits](window.csv) can register an impulse out to about 26.61 nm in the default order and 38.81 nm with contacts last. These are calculated thresholds for this specific one-pass test. The RTX trial sampled discrete gaps. In particular, the 29.80 nm case sits between the two predicted thresholds. The default order measured zero left impulse there.

## What changed when we disabled only the late decision

We reran the exact same executable with the existing ENDPOINT diagnostic. It blocks a new impulse during the final velocity pass if the pair began clear, is still clear and has no accumulated impulse. We predicted the eight outcomes that would change before running it. [All eight changed](late-scores.csv), and the far impulse went to zero every time. The other 824 entry and exit records matched. None of the measured positions changed.

The diagnostic removed lane 18’s late push and left lane 16’s earlier push intact. It also exposed a problem. In lane 18 the two linked fingers ended with a speed mismatch of **11.98 mm/s**, up from **3.35 mm/s**. The changed contact impulse came after the last linkage correction. The mechanism needs a joint solution of contact and linkage before movement, plus a check on what is still touching after the advance. This diagnostic fails the linkage test.

## What should be preserved

With exact simultaneous contact, the inelastic calculation leaves the plate at rest. With one side even slightly ahead, the second impact releases the first finger. In the limit of a very short delay, 0.572 µJ remains from the original 16.563 µJ. These small alternating movements are possible under the rigid model. The first four return times after the second hit are 1.201, 2.279, 3.247 and 4.119 ms. The independent hand calculation agrees to its reported timing precision. For a finite 1 nm offset, drive action raises the immediate opening speed from the limiting 0.941 to 0.942 mm/s.

The release depends on the masses. If the plate is lighter than the linked 53 g pair, both contacts can stay engaged after the second hit. At equal mass the first contact takes zero impulse. With the heavier plate in this experiment the first contact must release because keeping it loaded would require a pull. We checked both directions at six masses.

A simultaneous solve of the linkage, drive and both contacts correctly gives zero left impulse at 1 µs in the two cases above. It has its own limit. At a 3.725 nm initial gap and 62.5 µs elapsed, a single coupled endpoint gives a plate speed of 29.8 µm/s. Resolving the actual two impacts gives 846.0 µm/s. Coupling helps with the first decision. Timing matters after that.

Across the V5 GPU runs the measured change in kinetic plus drive spring energy was always negative. These early impulses alter motion and load distribution. This test alone cannot account for the energy gain seen in the separate overlap experiment. The original gripper also has rotation, friction and multiple contacts. Actual pad compliance would require additional data. No production correction has passed regression testing.

## Included tables

[endpoint.csv](endpoint.csv) · [late-scores.csv](late-scores.csv) · [limit.csv](limit.csv) · [mass_boundary.csv](mass_boundary.csv) · [stages.csv](stages.csv) · [timed.csv](timed.csv) · [window.csv](window.csv)

Assisted by Codex
