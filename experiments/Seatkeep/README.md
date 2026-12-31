# Correct exit speeds can hide incorrect impulse timing

[Experiment index](../README.md) · Historical simulation notes · Seatkeep

**All 24 driven strikes passed the speed screen over both calls with both changes enabled. All 24 still delivered the earlier left support too early on average.** The left impulse was within 0.00353 µN·s of its expected amount. Yet its contribution to travel exceeded the upper bound from the drive by 0.559 to 0.775 µN·s when weighted by time remaining. An exit-speed check alone would have missed this.

## First call on the 24 driven strikes

| CPU mode | Lost left support | Speed misses | Impulse misses | Timing misses | Stored overlaps |
|---|---:|---:|---:|---:|---:|
| Off | 24 | 24 | 24 | 24 | 18 |
| Neutral right velocity bias | 24 | 24 | 24 | 24 | 18 |
| Keep earlier left support | 0 | 10 | 17 | 24 | 17 |
| Both | 0 | 0 | 7 | 24 | 17 |

Every right strike remained positive. The combined worst gap-rate error fell from 1.289 to 0.00615 mm/s or less. Peak impulse error fell from 99.934 to 0.321 µN·s. In ID 176 the first positive right estimate occurred on visit 61, one visit before the interval containing the impact. This happened in all four modes.

## Regressions and what carries forward

Both changes together introduced first-call overlaps in IDs 151 and 152. Second-call overlaps grew from 15 to 18, including four new ones in 166, 167, 175 and 178. Peak second-call depth rose from 0.833 to 1.596 nm. Nine second-call impulse errors exceeded 0.1 µN·s. The largest total two-call impulse error was only 0.0724 µN·s. Errors can cancel between consecutive samples.

In the 24 combined histories the plate momentum residual stayed below 0.00019 µN·s and mechanical energy decreased. Twelve second calls fell short of the displacement-based minimum damping loss by up to 0.00290 µJ. That calculation is sensitive to stored coordinate rounding. It deserves a separate check using internal travel.

The host changed only the guarded CPU cases. All 171 other CPU histories and every RTX endpoint matched across modes. All 80 initially omitted contacts returned with a positive impulse in call two. Off repeated LASTGAP late byte for byte. We checked the 332 manifest entries and reconstructed 201,600 CPU contact updates. This comparison isolates the effects on one axial fixture. It does not establish a production patch or a GPU fix.

## Included tables

[compiled.csv](compiled.csv) · [energy-local.csv](energy-local.csv) · [packet-pairs.csv](packet-pairs.csv) · [packet-switches.csv](packet-switches.csv) · [prefix.csv](prefix.csv) · [reference.csv](reference.csv) · [seat-armed.csv](seat-armed.csv) · [seat-changes.csv](seat-changes.csv) · [seat-history.csv](seat-history.csv) · [seat-summary.csv](seat-summary.csv)

Assisted by Codex
