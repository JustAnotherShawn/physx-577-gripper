# Body038 · Detecting an impact that a later command cancels

[Experiment index](../README.md) · Historical simulation notes · Body038

Mac simulation only.

The two passive model variants predict that a solver can apply part of a contact impulse before contact. If the plate keeps moving, the total over two calls looks correct. If a command brakes the plate between calls, the jaws retain motion from an impact that never occurs in the free-flight reference.

## What the independent check found

At a nominal delay of half a position interval, deferred ID 1 has a reference gap of 4.993523 nm at the first endpoint. The simulated local gap is 4.993407 nm. The 4.994 nm figure in the original study describes the rounded reference. Both gaps are positive. The velocity passes have already transferred 180.677889 µN·s. After the brake there is no second impulse, yet the jaws retain a 3.409017 mm/s speed error. The brake uses a fixed velocity increment applied to the actual plate velocity. Its work depends on that velocity.

The independent audit imports no model code. It reconstructs jaw and plate speeds after the first 32 calls by summing the reported contact impulses and momentum residuals from their initial states. Using rational arithmetic on the exported values, it checks the linear clearances and solves the one-impact projection independently. It also checks the command work and transfer time. The reference depends on the supplied body records and momentum fields. This is a consistency check of predictions from those records.

- For 900 fixed commands, the independently reconstructed reference impulse and its time moment match the recorded values to within 4 × 10⁻¹⁴ µN·s. A further 120 commands bracket the opposite-face deadline.
- For 420 deadline and 360 interruption cases, the continued-motion two-call impulse and time moment errors are below 0.002 µN·s.
- For all 360 interruptions, both physical clearances remain nonnegative throughout both linear segments if the same realized command is applied. The retained impulse agrees with jaw mass times speed error within 0.000045 µN·s. Each of the 180 cases at nominal delays 0.25, 0.50 and 0.75 position intervals retains more than 0.1 µN·s.
- A separate free-flight counterfactual avoids contact in all 360 stopped runs and retains all 360 continued impacts. For the latter, maximum errors are 0.002448 µN·s in impulse and 0.000581 µN·s in its time moment divided by the call duration. This result covers only the fixed passive axial fixture. The calculation assumes reliable body records and excludes other interactions or a motor.

## Included tables

[kick-summary.csv](kick-summary.csv) · [summary.csv](summary.csv)

Assisted by Codex
