# Twelve premature contact impulses began after travel stopped

[Experiment index](../README.md) · Historical simulation notes · Frontier

In a passive two-jaw CPU test, 13 of the 49 contacts due in the second call received an impulse in the first. Twelve started on the first velocity-only visit, after position integration had finished. The remaining case began one visit earlier. These are two distinct failure paths.

## One observed sequence

In ID 241 the right face carried no impulse over 64 position visits. At visit 64 its internal clearance was still +0.424279 nm and its relative speed was −5.000001 mm/s. The bias requested −0.434462 mm/s, calculated as if the gap could be closed over another 0.976563 µs. The solver applied 103.702943 µN·s on this visit. At visit 71 that total was 226.857097 µN·s. No position travel occurred during these eight visits. This is a time allowance in the calculation. It does not require a slow processor or a delayed sensor.

ID 287 instead first loaded at visit 63 with 18.375460 µN·s. Its prepared clearance at visit 64 was already −0.323354 nm. A rule restricted to fresh starts on velocity visits would miss this case. The initialized positions also move the second hit of IDs 287, 310 and 333 beyond the sample despite the nominal inputs. All timing claims here use the actual initialized geometry.

## Two independent changes

All modes retained the same checked CPU core, local motion and pose calculation. Off uses the earlier selector. Select widens the starting coordinates before computing encounter order and timing. Horizon adds a first-call contact callback that disables the later face only for 67 certified future hits. The 49 due in the next interval all loaded then. The other 18 all stayed unloaded. Removing a row can also clear contact cache state.

| CPU screen across 337 cases | Off | Select | Horizon |
|---|---:|---:|---:|
| First call speed errors over 0.01 mm/s | 43 | 13 | 0 |
| Second call speed errors over 0.01 mm/s | 43 | 13 | 0 |
| Premature first-call loads | 13 | 13 | 0 |
| Largest second-hit impulse error (µN·s) | 174.411 | 174.411 | 0.417 |
| First call stored overlaps | 241 | 226 | 226 |
| Second call stored overlaps | 196 | 181 | 183 |
| First call timing violations from packets | 8 | 3 | 0 |
| Second call timing violations from packets | 51 | 51 | 54 |

The worst second-call speed error fell from 2.501 to 0.00840 mm/s. Yet overlap worsened in 18 cases versus off and the peak rose from 1.058 to 1.217 nm. The second-call timing check got worse. In 43 cases, even the plate displacement alone demands travel that the reported compressive impulses cannot explain within the screen. The two-call total hides all 43. No gross energy or impulse balance screen failed. Correct end speed is insufficient.

This is a mechanism test on an already modified baseline. All RTX controls were unchanged, with 189 speed failures per call. The passive timing formula has no validity guarantee under drive. Second-call boundaries and moving frames still need dedicated controls.

## Evidence

All 252 manifest entries verified. The 468 original matching endpoints and 44,928 CPU packets reproduced LOCALSTEP both for the common cases. Independent CPU arithmetic replay checked 286,344 contact updates. The largest discrepancy between packet and endpoint plate moments was below 0.00138 µN·s.

## Included tables

[moment-summary.csv](moment-summary.csv) · [packet-later.csv](packet-later.csv)

Assisted by Codex
