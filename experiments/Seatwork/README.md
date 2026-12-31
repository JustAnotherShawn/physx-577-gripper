# Suppressing overlap correction conceals a different failure

[Experiment index](../README.md) · Historical simulation notes · Seatwork

On the 24 CPU cases with continuous right support, the engine lost less mechanical energy than the prescribed damper requires in 12 second calls. Those were exactly the 12 negative prepared gaps. Replacing just those negative inputs with zero cleared all 12 internal energy discrepancies. It also made the stored overlap worse in every affected case. This rules out clipping as a satisfactory correction.

| Second-call measure | Off | World | Clip |
|---|---:|---:|---:|
| Internal damping misses | 12 | 11 | 0 |
| Stored overlaps | 18 | 15 | 21 |
| Deepest stored overlap in nm | 1.596 | 0.951 | 2.231 |
| Per-face impulse misses | 9 | 9 | 7 |
| Net timing moment misses | 21 | 24 | 21 |
| Peak two-call impulse error in µN·s | 0.0723 | 0.0684 | 0.1389 |

Mechanical energy decreased in every one of these calls. The concern is a shortfall in the amount dissipated, reaching 3.004 nJ in the control. The internal ledger uses unrounded travel increments. Using stored world positions for the same estimate changes the counts to 15, 15 and 6. A correction needs to keep travel, stored pose and work consistent.

World remeasured the right gap from widened stored centres. It changed the contact coefficient in three cases and added one new stored overlap. Clip preserved the coefficient and changed the first right update in all 12 affected cases. It introduced overlaps in IDs 176, 184 and 185. The remaining 12 second-call traces matched the control exactly. None of the 24 missed the speed screen in any mode.

The off run repeated SEATKEEP combined bit for bit. All first calls, 171 unaffected CPU histories and the RTX controls matched. All 151,200 CPU contact updates passed replay. The pre-run numerical forecast matched all 72 right gap inputs. These are controlled axial tests on a modified CPU build. They do not establish a fix for the original plate or explain all GPU behavior.

## Included tables

[compiled.csv](compiled.csv) · [energy-forecast.csv](energy-forecast.csv) · [energy-ledger.csv](energy-ledger.csv) · [energy-pressure.csv](energy-pressure.csv) · [packet-pairs.csv](packet-pairs.csv) · [packet-switches.csv](packet-switches.csv) · [reference.csv](reference.csv) · [seat-armed.csv](seat-armed.csv) · [seat-changes.csv](seat-changes.csv) · [seat-summary.csv](seat-summary.csv)

Assisted by Codex
