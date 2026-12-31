# Phase040 — When a supported plate reaches the opposite jaw

[Experiment index](../README.md) · Historical simulation notes · Phase040

This is a reduced simulation only.

**Knowing the correct impact visit still leaves a motion error to fix.** With centered motor travel the mass-weighted observer finds all 30 visits, including 24 in the first call and six in the second. Yet waiting until that visit to correct the left support fails a necessary speed and position check in all 30. Matching the independently calculated physical arrival requires revisiting at least two to four earlier visits. All six later strikes require motion to change before the call boundary. The condition is necessary and does not guarantee that a candidate recovery will work.

## Two studies

In Phase039 the raw gap observer misses the ordinary centered visit in 169, 190 and 191. With the projected drive, 195 constructed near ties at 318 g expose 96 wrong deadline decisions for the raw observer, 24 for the mass-weighted one and 13 for the separate drive estimate. Replaying the ordinary schedule from clean support with the projected motor and paired reaction puts all 30 strikes in their correct visits. Peak timing error is 3.62 ps and peak normal impulse error is below 0.0000188 µN·s.

In Phase040 the bounded first-arrival calculation agrees with the independent continuous solution on all 780 first-call boundary cases, 630 later boundaries and 30 ordinary cases. At 318 g it separates the 99 first-call strikes from the 96 later strikes. All 1,440 first-hit visits agree. None of those inputs needed precision beyond the binary64 test. All 180 extra binary64 speed probes deliberately straddling the boundary required the exact fallback. Exact comparisons resolved 90 at degree ten and 90 at degree eleven. Six out-of-contract probes were rejected.

## Limits

The arrival test requires a verified, unchanged initial state on the compressive left support and an isolated geared axial branch with the specified unsaturated linear drive. It only classifies the first strike. A stored position rounded mid-step can lose much more clearance than separates these boundary cases. The C++ header returns a refinement status for ambiguity. The exact path runs in the Python harness. Neither study establishes a general solution for overlap, changed contact sets, off-axis motion, repeats or native CPU or GPU behavior. The designed boundary cases cannot estimate real-world frequency.

## Included tables

[phase039-challenge.csv](phase039-challenge.csv) · [phase039-comparison.csv](phase039-comparison.csv) · [phase039-necessary.csv](phase039-necessary.csv) · [phase039-oracle-target.csv](phase039-oracle-target.csv) · [phase039-repaired.csv](phase039-repaired.csv) · [phase039-speed.csv](phase039-speed.csv) · [phase040-deadlines.csv](phase040-deadlines.csv) · [phase040-stress.csv](phase040-stress.csv) · [phase040-visits.csv](phase040-visits.csv)

Assisted by Codex
