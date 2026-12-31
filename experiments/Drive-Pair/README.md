# The motor leaves a measurable jaw offset

[Experiment index](../README.md) · Historical simulation notes · Drive-Pair

**Enabling the left motor alone moved the paired jaws out of alignment by up to 328.29 nm.** Their signed speeds agreed with ideal gearing to within 0.000001 mm/s at the sampled exits. The earlier undriven run had zero position mismatch.

The first-step position error is almost exactly the travel one jaw would gain from the inferred drive impulse before sharing it with the other. Let B be the drive impulse inferred from the mean slider velocity change and both reported pad impulses, b = 26.5 g, h = 62.5 µs, and e the sum of the two signed joint coordinates. On the first step e agrees with h B/b to within 0.351 nm. On later steps, adding 10% of the previous mismatch reproduces every endpoint across both devices within 0.434 nm. See gear.csv. The 10% is a fit from these observations. This does not establish the internal order of GPU updates or independently measure the force. It provides a specific prediction to challenge with other durations and drive settings.

## The old jaw should release

The 159 g plate initially has left and right clearances of 156.25 and 312.5 nm. The continuous model predicts impacts at 15.360 and 44.215 µs. By 62.5 µs the left pressure has stopped. The earlier left impulse remains in the balance.

| First endpoint | Left gap, nm | Plate speed, mm/s | Left and right cumulative pushes, µN·s |
|---|---:|---:|---:|
| Continuous reference | 48.398 | 1.23271 | 449.760 and 253.760 |
| Standalone C++ step | 48.395 | 1.23275 | 449.765 and 253.758 |
| CPU, either creation order | −291.548 | 0.19342 | 321.462 and 290.708 |
| RTX, left created first | −298.166 | 0.33418 | 327.134 and 273.999 |
| RTX, right created first | −291.548 | 0.19782 | 321.683 and 290.230 |

The same geometry with a 1.24 kg plate gives a later right hit at 161.46 µs, in step 2. Both backends report a right impulse in step 0. No history fails the separate drive or passive energy screen. The CPU traces reproduce all 4,608 contact updates. Reversing link creation changes motion in 16 of 16 RTX pairs and none on CPU.

## Keeping motion and pushes together

The separate C++ step in linked.hpp advances the gear as one coordinate, shortening a segment for each impact and reversal. It retains earlier impulses, projects the actual contact and then resumes the finite motor load. Against 128 continuous reference samples in the driven pair fixture, the largest absolute gap error was 0.597 nm and the largest cumulative normal impulse error was 0.583 µN·s. The step uses nominal decimal geometry, binary64 calculation and additional work at events. It runs outside PhysX.

We also tested closed pairs and the 24 µm approach. The 54 g closed pair exposes a trap. A single midpoint segment through an entire opening and return can dissipate zero motor energy. Splitting at the turning point found a 0.4664 nm excursion and a first return at 9.9907 µs, against 0.4661 nm and 9.9876 µs in the continuous reference. At bilateral rest the two sides each carry 1 N. Across all 149 sample points the maximum gap error fell from 1.805 nm with the nominal interval to 0.113 nm at fourfold refinement.

## Included tables

[gear.csv](gear.csv) · [pairs.csv](pairs.csv) · [summary.csv](summary.csv) · [trace-first.csv](trace-first.csv) · [trace-pairs.csv](trace-pairs.csv)

Assisted by Codex
