# A smaller correction left the plate moving faster

[Experiment index](../README.md) · Historical simulation notes · Gain-Path

PhysX 577 simulation.

At all three selected crossings, quartering the correction for points that started clear and then penetrated left **more kinetic energy in the plate**. At −0.30° the overlap also increased from 0.458 to 2.140 µm in one call. This rules out treating a lower correction speed as a safe fix. The test changes one 4 ms CPU call at a time in an instrumented research build. It does not yet explain the original launch.

## What changed in one call

Each comparison starts with identical states, geometry, prepared constraints and directions. Close quarters the coefficient after a positive gap becomes negative. Open separately quadruples the coefficient after a nonpositive gap becomes positive. Touch applies the close rule at first positive contact instead of at the later crossing. The last velocity pass is always untouched. Depth is measured from the two hulls after the call. Energy is the plate's translational and rotational kinetic energy at exit.

| Tilt and call | Change | Depth before and after change, µm | Plate energy before and after change, µJ | Change in vertical impulse, µN·s |
|---|---|---:|---:|---:|
| −0.30° 189 | Close | 0.458 → 2.140 | 15.268 → 17.669 | −346.17 |
| +0.30° 173 | Close | 1.613 → 1.430 | 25.457 → 30.156 | −142.22 |
| −0.25° 184 | Close | 1.236 → 1.060 | 13.260 → 16.289 | −27.83 |
| −0.30° 189 | Open | 0.458 → 0.429 | 15.268 → 13.632 | +271.95 |
| +0.30° 173 | Open | 1.613 → 1.647 | 25.457 → 24.421 | +27.85 |
| −0.25° 184 | Open | 1.236 → 1.259 | 13.260 → 13.014 | +6.46 |
| −0.30° 136 | Touch | 0.226 → 0.924 | 14.914 → 15.008 | −4.60 |
| +0.30° 136 | Touch | 0.210 → 0.888 | 15.189 → 15.294 | −6.71 |
| −0.25° 137 | Touch | 0.252 → 1.093 | 7.675 → 7.586 | +11.23 |

First impact is a separate warning. All three depths more than quadrupled even though first-call energy stayed within 1.2% of the control. The maximum pre-load kinetic energy barely moved. A test that only watches peak energy would miss the deeper impact.

## Why the last pass did not undo the push

On +0.30° call 173 the right upper sites went from carrying 100% of that jaw's final normal impulse in the control to 42.0% with Close. The resultant moved from 140.03 to 116.27 mm in the recorded height coordinate. The pressure distribution and the resulting moment both changed. Pitch speed at exit increased from 33.46 to 37.36 mrad/s.

The first difference was on the left jaw at position visit 51. The final vertical impulse dropped from 237.75 to 95.54 µN·s. Normal impulse contributed +1.56 µN·s to the change, friction −143.77. Most of the energy difference came through the normal updates in three dimensions. Their work on the plate shifted from −1.436 to +3.236 µJ. Friction's contribution changed from −0.792 to −0.765 µJ. Both runs entered with 27.685 µJ. This measures energy in the plate, which can receive work from driven jaws. It does not establish a violation of conservation.

In the control, right row 0 ended its last position update separating at 22.047 mm/s. Subsequent rows and intervening changes left it closing at 1.295 mm/s by its next turn. The zero-bias pass added 31.63 µN·s on that row. It gave back nothing on the entire right patch and added 42.72 µN·s. A zero correction target alone cannot force the earlier impulse to be returned.

## Regression checks

All nine changes survived into at least one reported normal impulse. Eight met the forecast limits. Close at −0.30° failed both the event and peak overlap limits. Its pre-load peak grew from 0.857 to 2.140 µm. All nine passed first-support timing, capture, loaded support, release and free-motion checks. Opposition to the 180 mN·s load ranged from 180.014 to 180.029 mN·s. The largest centre Z excursion during the hold was 0.020 µm rounded up.

Rocking must be assessed separately. Close at −0.25° reduced RMS pitch rate after load removal from 28.3 to 8.2 µrad/s but raised it under load from 50.1 to 157.7 µrad/s. Open reduced crossing energy at all three angles but increased unloaded RMS pitch rate at two. Neither intervention is a verified remedy. A sustained run tests whether repeated gain selection amplifies these effects.

All four launches used the same checked host and core. Off reproduced the prior PUSHPATH console log and all three observer files byte for byte. All twelve GPU histories matched their unchanged controls. The CPU gain experiment did not run on the GPU. All 8,580 captured jaw visits, comprising 34,320 normals and 17,160 tangent pairs, matched the PRE-only numerical reconstruction exactly. On the feedback paths there were 173 changed coefficient evaluations for Close, 67 for Open and 94 for Touch. Counts based on frozen input were 122, 67 and 73.

The largest single-update work discrepancy was below 0.0064 nJ. Across the 72 captured calls, endpoint kinetic energy from the solver and independent rigid-body calculation agreed within 0.032 nJ. The largest within-call vertical momentum residual was below 0.00115 µN·s. Before loading, peak linear and angular momentum accounting residuals across trial histories were below 0.039 µN·s and 0.042 µN·m·s. These tests check arithmetic, matching and accounting. They cannot validate unknown contact compliance or the exact timing of a physical impact.

## Included tables

[energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [gainpath_cases.csv](gainpath_cases.csv) · [gainpath_rows.csv](gainpath_rows.csv) · [handback-totals.csv](handback-totals.csv) · [normal-sites.csv](normal-sites.csv) · [tangent-pairs.csv](tangent-pairs.csv) · [tangent-slots.csv](tangent-slots.csv) · [tangent-totals.csv](tangent-totals.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
