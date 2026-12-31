# WAKEFORCE577 · one motion, two position calculations and a final friction correction

[Experiment index](../README.md) · Historical simulation notes · Wake-Force

**All 24 loaded wake calls accumulated movement along the external force. None changed the stored vertical coordinate of the plate's centre of mass. All 24 exited with velocity opposing the load.** These are three different measurements. The experiment locates two numerical mechanisms. Their importance to the original gripper failure remains open.

## Checking the position that reaches the next call

The plate's centre of mass is near Z = 0.25 m. The CPU source in physx/source/lowleveldynamics/src/DyTGSDynamics.cpp at commit 6dc53585d7db07346f53d0598a5fd3bfdce47d8d computes one small translation per position visit in integrateCoreStep. Around lines 1183 and 1221 it adds that same translation twice, first into the world position and then into a relative displacement starting at zero. Around 1313–1319 it uses relative displacement for motion velocity and writes the world position back to the body. Source SHA256 d29f2e0fa24d62c7a6541d3a30902d1d19aba96c3d136d6b640e27928c817035. The contact row motion used for friction also sees the accumulated relative displacement.

It starts at bodyFrame1 in the observed anchor preparation, takes each plate velocity after the second jaw, checks the relative sum before every update, then checks the final world sum against the **next call's observed bodyFrame1**. All 216 axis comparisons matched exactly at calls 250, 251, 299 and 300. All 4,608 Z increments were nonzero and individually rounded away when added to world Z. In the same calls all 4,608 X additions changed world X. These repeated captures share histories.

For +0.30° preclose, call 251, +0.9 N, the relative sum was +60.743 nm. Each increment was at most 8.896 nm in magnitude. Adjacent world coordinates were 29.802 nm apart. The world value stayed at 0.2500528395175934 m. Adding the total displacement once to that start would give +59.605 nm. This arithmetic comparison held the incoming velocities fixed. It would move in the correct load direction in 16 of 24 loaded calls and still round to zero in eight. No later contacts were recomputed for this comparison.

The centre reconstructed from the reported actor pose and local offset is a separate estimate subject to coordinate conversion and rounding. It suggests −13.580 nm in this example. Use the direct bodyFrame1 comparison for stored motion. The endpoint work and displacement tables retain the original actor estimates for historical comparability. Their nanometre-scale differences are unreliable measures of external work. The interior force and kinetic energy checks use solver velocities.

## Reversing the command

Two closing histories, three starting tilts and three commands give 18 CPU histories. Comparisons within a family match through call 249. On 250 the first packet changes only in plate Z velocity. The zero command explicitly wakes the plate. The ±0.9 N commands supply ±56.25 µN·s before each of 64 position visits. There is no extra increment on velocity visit 64.

| Across 24 loaded calls on 250 and 251 | Result |
|---|---:|
| First cumulative opposing contact impulse | Visit 0–2 |
| First opposing plate velocity | Visit 4–8 |
| Net integrated translation along load | 24 |
| Opposing velocity after visit 63 | 4 |
| Reversals on visit 64 | 20 |
| Already opposing and magnified on visit 64 | 4 |
| Opposing velocity at exit | 24 |

With no vertical command, all six starts initially rotated toward level and reduced their absolute pitch. The contacts can generate that motion on their own. On 251 only three of six exit rates pointed toward the entering level target. These measurements leave room for physical rotation and subsequent oscillation.

In direction.csv, odd is half the positive trial minus half the negative trial. Even minus zero is their mean less the independent unloaded trial. On 251 the first call's changes are already part of the trajectory. The odd component of vertical velocity aligns with the force in 11 of 12 paired observations before the final update and opposes it in all 12 afterwards. The unloaded response can differ substantially from the mean of the two loaded responses.

## What produces the last change

For +0.30° off, call 250, +0.9 N, the solver integrated +4.409 nm. The outgoing speed changed from −0.174 to −28.977 µm/s during visit 64. Friction supplied −35.71546 µN·s. The four unconstrained anchor proposals contributed −39.01282 from error correction and +3.29739 from relative velocity, with the small remainder from rounding. No anchor hit its limit. The normal contribution was less than 0.000001 µN·s in this example.

Across the 24 loaded observations, three would still exit opposing the load. The odd component would align with the load in all 12 pairs. On 250, retaining just travel in the error reproduces all 18 actual final vertical velocities exactly. Retaining only the initial error gives the same vertical velocity as zero bias. This equivalence is lost on 251. The native one-call test LASTVISIT577 will check the predictions under the original positive load. The arithmetic here cannot prove a physically correct treatment, or establish that rounding is the cause of the velocity reversal.

## Checks and limits

Six verified invocations shared one checked host, the GAINPATH core and an unchanged ROT V5 GPU. Both control histories and all their traces matched GAINHOLD. All 18 GPU histories matched the GPU reference, with no GPU intervention. The CPU replay matched all 70,200 normal updates, 35,100 tangent pairs and 17,550 jaw visits, including velocities and break flags. Maximum vertical momentum residual across observed visits was below 0.000582 µN·s. Maximum per-update work residual was below 0.00676 nJ. The independent work estimates agreed on loss to within 0.0001 µJ.

All 18 CPU histories passed their paired capture, energy, endpoint overlap, support, signed impulse, release and free-pulse screens. Load opposition was within 0.033 mN·s of nominal. Full-run peak overlap reached 2.1344 µm in the preclose family, inherited from closing. Passing against each family's own control does not approve preclose. Only wake commands changed. The first impacts were preserved and there is no evidence here for a general correction of impact behaviour.

## Included tables

[bias.csv](bias.csv) · [direction.csv](direction.csv) · [energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [handback-totals.csv](handback-totals.csv) · [normal-sites.csv](normal-sites.csv) · [response.csv](response.csv) · [substep-calls.csv](substep-calls.csv) · [visits.csv](visits.csv) · [wakeforce_cases.csv](wakeforce_cases.csv) · [wakeforce_rows.csv](wakeforce_rows.csv) · [work_signs.csv](work_signs.csv) · [world.csv](world.csv)

Assisted by Codex
