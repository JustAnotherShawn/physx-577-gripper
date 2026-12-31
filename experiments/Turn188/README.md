# When the left load disappears

[Experiment index](../README.md) · Historical simulation notes · Turn188

The 45 seated POINTTIME577 CPU histories show two distinct timing failures. A right impulse can first appear after all travel has stopped, before a real impact is due. A genuine impact can also erase earlier support. The second failure already begins during position updates in half the driven first-call strikes.

## Case 188

The left contact enters visit 64 with 100.321289 µN s accumulated. The right has zero and still has 0.487233 nm of solver clearance. The right closure speed is 3.488042 mm/s. Its gap bias allows 0.498927 mm/s of closing. The difference produces a 73.118354 µN s right increment. At this point no integration time remains.

This first push slows the plate from 1.744047 to 1.514115 mm/s. The left row adds 5.623195 µN s. The two outward jaw speeds now differ, at −1.531799 and +1.015189 mm/s. The next pair of contacts sees both at −0.258305 mm/s. That change corresponds to 33.747581 µN s transferred from right to left in opening coordinates. On visit 65 the right adds 31.584161 µN s and the left sees 1.174172 mm/s of opening, withdrawing 28.722061 µN s. The left accumulator hits zero on visit 69. In left-only drive case 187 it hits zero on visit 70.

Across the eight visits the right rows reduce kinetic energy by 0.269354 µJ, the left rows by 0.053007 µJ, and the changes between row pairs by 0.141580 µJ. The total drops from 0.564231 to 0.100290 µJ. The continuous reference ends at 0.564281 µJ. The lost energy matters even though no net gain was detected.

| ID 188 | Left µN s | Right µN s | Final kinetic energy µJ |
|---|---:|---:|---:|
| Recorded | 0 | 202.974363 | 0.100290 |
| Hold right from visit 64 | 100.318888 | 0 | 0.564231 |
| Continuous reference | 100.343826 | 0 | 0.564281 |

## Real impacts and release

The six premature first-call right loads occurred in two passive and four driven cases. Holding the right accumulator at its value entering visit 64 removes all six in this sample. The 20 first calls with a future impact then pass the 0.01 mm/s rate screen. The peak remaining face impulse error among them is 0.024938 µN s.

In all 24 driven first calls with a genuine right strike, the earlier left support contributed 43.68–51.05 µN s weighted by time remaining, yet the exit left impulse is zero. A contact can stop applying pressure at release, but previously delivered compressive impulse must still count. A nonnegative history requires the weighted impulse to lie between zero and the total delivered impulse.

| Initial spacing index n | Driven cases | First loss of all left impulse |
|---|---:|---|
| 95–100 | 12 | Position visits 60–63 |
| 101–106 | 12 | Velocity visits 64–68 |
| 107 | 2 | Velocity visits 69–70, premature right push |
| 108–109 | 4 | Some left impulse remains |

Holding right from visit 64 leaves all 24 real driven strikes outside the speed screen. For case 158 the right impact is due at 57.399615 µs. By visit 61 the left impulse has already fallen to zero. Right enters the velocity phase at 269.915879 µN s, finishes at 227.255310 µN s and should finish at 165.308179 µN s. Holding it high worsens that load error. Forcing it to zero instead raises kinetic energy from 0.108029 to 0.679006 µJ. A general rule forbidding late impulses would also need to preserve exact endpoint strikes outside this seated subset.

All 1,440 individual velocity contact updates reproduce the recorded binary32 values exactly when started at their measured input. Each autonomous replay starts at the observed visit 64 entry, keeps the measured geometry fixed, and projects the two outward jaw speeds to their mean after each right/left pair. Its baseline maximum error across the visits is 0.00001456 µN s in impulse and 0.000000524 mm/s in speed. Hold skips all new right updates. Zero cancels the accumulated right impulse on the first velocity visit and keeps it zero thereafter. Both leave position history untouched. No physical reference value feeds those changes. Each second call starts from its own recorded velocity-phase entry. The altered first-call endpoint is never propagated into the second. These are causal diagnostics on this solver trajectory, with no GPU replay or engine change.

## Included tables

[checks.csv](checks.csv) · [scores.csv](scores.csv)

Assisted by Codex
