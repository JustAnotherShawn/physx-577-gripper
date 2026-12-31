# Lowering the correction throughout capture increased rocking under load

[Experiment index](../README.md) · Historical simulation notes · Gain-Run

PhysX 577 simulation.

Quartering the gain after a clear point entered overlap failed the settling forecast on all three starts. With a sustained 0.9 N load the plate rocked 6.1 to 7.2 times as fast as in the reference, measured by RMS pitch rate. Peak plate energy before loading stayed within 0.11% of the reference. The peak-energy check missed both a deeper overlap and a change in the way the plate supported a load.

The CPU control was the ANCHORSTART whole research build. Close quartered the coefficient on eligible initially clear points that penetrated during a call. Open separately quadrupled it on initially nonpositive gaps that became positive. Each rule was enabled for the entire 500-call run. The two rules were never applied together. All three starts had gone to sleep before the load began.

## Motion and contact checks

| Start | Rule | Peak depth through 249, µm | Settling RMS, mrad/s | Loaded RMS, µrad/s | After load RMS, µrad/s |
|---|---|---:|---:|---:|---:|
| −0.30° | Off | 0.857 | 26.059 | 50.5 | 29.1 |
| −0.30° | Close | 2.067 | 26.503 | 308.0 | 8.7 |
| −0.30° | Open | 0.862 | 25.847 | 83.1 | 56.6 |
| +0.30° | Off | 1.613 | 25.243 | 66.1 | 3.7 |
| +0.30° | Close | 1.853 | 26.486 | 474.2 | 39.5 |
| +0.30° | Open | 1.657 | 24.862 | 12.8 | 3.4 |
| −0.25° | Off | 1.236 | 22.399 | 50.1 | 28.3 |
| −0.25° | Close | 2.134 | 23.112 | 321.0 | 97.8 |
| −0.25° | Open | 1.161 | 22.226 | 281.5 | 93.2 |

Rates are post-call Y angular velocities over calls 146–210, 250–299 and 300–309, respectively. The −0.30° Close result exceeded the allowed increase in peak depth by 0.210 µm. Its peak occurred on call 189. All six trials preserved first contact timing within one call, two-sided capture, loaded support, release and free pulse. Resistance to a 180 mN·s external impulse ranged from 180.0195 to 180.0200 mN·s. The largest centre Z excursion was 0.115 µm rounded up.

Open passed the preset physical screens and reduced settling RMS slightly on all three starts. Its response under load depends strongly on the start. The −0.25° loaded pitch rate increased more than fivefold while the +0.30° rate fell by about 81%. Neither rule warrants adoption. A smaller pitch rate alone would not prove a more accurate physical response.

## What remains to separate

The probes found 508 changed coefficient evaluations for Close and 112 for Open. None were on the last loaded call 299 or the next call 300. These samples cannot establish what happened during the other loaded calls. Compare two complementary switches at 250. Retaining the rule only before the load tests whether a different captured state carries through sleep. Turning it on only when the load begins tests direct sensitivity to that same rule under load.

Off matched GAINPATH and PUSHPATH stdout and all three observer streams exactly. Each Close run matched GAINPATH Touch through the first impact. All nine GPU histories matched the unchanged GPU control. Only the checked CPU core exercised the intervention. The retained core and new host have separate source proofs, both verified against the archived manifests. Replay matched all 6,435 observed jaw visits, 25,740 normal rows and 12,870 tangent pairs. No nonzero arithmetic discrepancies were found in outgoing velocities or stored impulses.

Across 54 sampled calls the maximum within-call vertical momentum residual was under 0.00059 µN·s. Endpoint kinetic energy agreed with the independent calculation within 0.039 nJ. Maximum local work residual was below 0.0068 nJ. Peak pre-load linear and angular impulse accounting residuals were below 0.033 µN·s and 0.090 µN·m·s. The independent loss calculations agreed within 0.0000025 µJ. These are numerical checks on this simulation. The experiment cannot yet identify a physically correct correction law or resolve the original launch.

## Included tables

[energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [gainrun_cases.csv](gainrun_cases.csv) · [gainrun_predictions.csv](gainrun_predictions.csv) · [gainrun_rows.csv](gainrun_rows.csv) · [handback-totals.csv](handback-totals.csv) · [normal-sites.csv](normal-sites.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
