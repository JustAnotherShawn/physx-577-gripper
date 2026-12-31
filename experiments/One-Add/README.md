# ONEADD577 · what happens when a plate keeps its accumulated motion?

[Experiment index](../README.md) · Historical simulation notes · One-Add

**The CPU solver lost real calculated displacement when it added small updates to a much larger world coordinate.** Accumulating the translation first and adding it to the starting position once produced the predicted world coordinates in all 72 tests. Correcting the stored position can change the following contact impulses substantially. It also increased subsequent rotation in some cases.

## What the engine stored

Each 4 ms call uses 64 position visits followed by one velocity visit. The control uses the world position after 64 separate binary32 additions. A diagnostic switch uses the same displacement accumulated near zero for contact calculations and adds it once at writeback. No contact calculation changes within the intervention call. The earlier transform saved for collision detection, orientation, velocities and sleep logic remain intact. The switch is process-wide and identifies the only rigid dynamic by mass in a single-scene fixture. It is unsuitable for general use.

At the +0.30° crossing on call 173, the off control recorded −119.209 nm in Z despite −830.822 nm of relative motion. One addition produced −834.465 nm, leaving 3.643 nm of rounding error. In the altered closing history the solver integrated −884.808 nm, stored zero, then stored −894.070 nm under one addition. All these values use the mass-frame coordinate from the next call's anchor preparation. A single addition still loses changes smaller than half the local spacing.

Changes to all axes and to Z alone gave the same immediate vertical impulse difference to six decimals in the ordinary +0.30° crossing. Later histories diverged. At the first touch on call 136, +0.30°, the world Z correction was just +29.802 nm. The next vertical contact impulse changed by −0.456 µN·s. The RMS pitch rate under load later increased from 66.09 to 210.73 µrad/s while the peak overlap decreased from 1.613 to 1.592 µm. A better position estimate by itself does not establish a better trajectory.

## The larger response came from a smaller position change

In the −0.25° precross case, relative to its preclose control, call 184 shifted stored Z upward by 149.012 nm. Two left friction anchors originally created on call 182 persisted. Their vertical error components changed from +148.964 and +145.243 nm to −0.047 and −3.769 nm. The other two anchors were new. A Z shift of 149.012 nm changes the input correction speed by about 2.384 mm/s at the measured scale, before projection and limits.

| Change on the plate | Vertical impulse difference (µN·s) |
|---|---:|
| Call 185, normal | +0.003423 |
| Call 185, friction | +187.941361 |
| Call 185, total | +187.944784 |
| Call 186, total | −188.147720 |
| Sum of both calls | −0.202935 |
| Sum of the first ten following calls | −0.122826 |

The +0.30° precross case shifted Z by 894 nm but retained no matching anchor pair from the preceding call. Its next vertical impulse changed by only −0.319 µN·s. The −0.30° case had retained anchors and a 149 nm shift yet changed by just −0.732 µN·s. Retention alone cannot predict the response. A separate test will swap only the two retained errors to measure their contribution. A large individual impulse change need not survive the next call.

## Load and regression checks

For the six histories with the intervention enabled throughout 250–309, all six loaded pitch RMS values decreased. The absolute improvement ranged from 0.004 to 20.96 µrad/s. Three histories had higher RMS vertical speed. In −0.25° prehold that speed rose from 16.24 to 22.92 µm/s and peak held overlap grew from 0.655 to 0.695 µm. These are mixed outcomes.

All 24 interventions passed the predeclared paired capture, peak energy, support, endpoint overlap, opposition, travel, release and free-pulse screens. Peak pre-load plate kinetic energy changed by at most 0.00221%. The largest increase in peak full-run overlap was 0.0358 µm. Opposition ranged from 180.014 to 180.036 mN·s against the 180 mN·s command. The hold checks use the original actor-based estimates for comparison with past screens. Read the direct mass-frame measurements for nanometre-scale travel. Interior penetration maxima remain unobserved. This CPU diagnostic does not establish the cause of the earlier GPU launch.

Ten serial invocations used one checked host. All 30 original GPU controls matched. Both CPU controls reproduced their prior stdout and three traces byte for byte. Every captured solver packet through the first intervention's final output matched its paired control. The 72 precomputed coordinate words all matched, including the 48 that differed from their controls. All 720 observed axis updates matched direct binary32 replay against the next preparation.

The replay matched 117,000 normal updates, 58,500 tangent pairs and 29,250 jaw visits, including velocities and break flags. The maximum vertical momentum residual at the observed visits was below 0.000598 µN·s. Maximum work disagreement per subupdate was below 0.00676 nJ. The separate complete-call work ledgers agreed on losses to within 0.0001 µJ.

## Included tables

[anchor-shifts.csv](anchor-shifts.csv) · [energy-calls.csv](energy-calls.csv) · [events.csv](events.csv) · [friction-sites.csv](friction-sites.csv) · [handoff.csv](handoff.csv) · [oneadd_cases.csv](oneadd_cases.csv) · [oneadd_rows.csv](oneadd_rows.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv) · [world.csv](world.csv)

Assisted by Codex
