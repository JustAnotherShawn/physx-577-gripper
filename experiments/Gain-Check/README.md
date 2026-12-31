# What the last velocity update can erase

[Experiment index](../README.md) · Historical simulation notes · Gain-Check

## Check of item 018

The single-stop result holds when the applied impulse starts from rest at the stop and the particle finishes touching or overlapped. In the exact arithmetic example a 1.24 kg particle initially closes at 2.087 mm/s. It reaches the surface, stops, then receives an inward impulse of 29.50208 mN·s. Its next position increment gives 1.487 µm overlap. With one remaining position visit the full gain requests +23.792 mm/s and the quarter gain +5.948 mm/s. The latter leaves 1.11525 µm overlap. Both end at rest after the velocity solve. The total reaction is 32.08996 mN·s in both cases. All 65 counts from zero through 64 remaining visits satisfy the momentum and work identities for both gains.

An added opposing row that repeatedly resets positive speed to zero keeps the overlap unchanged. For one remaining position visit it adds equal opposing impulses of 29.50208 mN·s with full gain or 7.37552 mN·s with quarter gain. The net momentum and total work still match. This construction is an extra numerical constraint. A second fixed stop far away cannot do this. Equality of the outgoing speeds alone cannot diagnose unequal loads.

Two limits apply to the submitted reasoning. In the observed plate solve, the effective row response and coefficient are stored through the call. Projected gap and velocities evolve. Also a positive accumulated impulse together with separation speed at the end of a finite call can reflect an earlier legitimate impact followed by another interaction. Complementarity at a single plastic impact cannot be imposed on a whole sequence of contacts without checking that history. The pre-contact speed limit is consistent with avoiding penetration in the next increment. It does not by itself prove the physical timing of impact.

## What one changed visit does

The control reproduces the full PUSHPATH off arithmetic for 2,145 jaw visits. Each probe begins again with the measured incoming packet, changes one rule only, then resolves all four normal rows and two tangent pairs for that jaw. It never feeds the result to later visits. Closing means a positive initial gap has become negative. Opening means a nonpositive initial gap has become positive. The final velocity solve is untouched.

Across the selected calls, 428 normal row evaluations met the closing condition. Changing their gain from 1/h to 0.25/h changed at least one impulse on 301 visits. In the converse test, 142 evaluations met the opening condition and 79 visits changed. Neither condition occurred on 299 or 300. At +0.30° call 173, right visit 63, the largest individual normal change was 414.64 µN·s but the sum across the jaw fell by only 67.80 µN·s. The changes redistribute load between rows. Earlier real impacts also respond to the intervention, so a smaller drive to correct overlap cannot be assumed to be safer or more accurate.

## Included tables

[changed.csv](changed.csv) · [plastic.csv](plastic.csv) · [summary.csv](summary.csv)

Assisted by Codex
