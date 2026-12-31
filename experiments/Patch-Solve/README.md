# The same incoming contact can gain or lose energy in one sweep

[Experiment index](../README.md) · Historical simulation notes · Patch-Solve

PhysX 577 simulation.

The right pad at +0.30° call 173, position visit 63, gives a controlled test of ordering. Keep the incoming packet, geometry, four normal targets, carried impulse, friction settings and response vectors fixed. Change only the order in which the four normal rows read and update the shared velocity. The measured order removed 0.282 µJ from the jaw and plate during these normal updates. Replaying the same input in reverse order added 6.520 µJ. These are local calculations. Only the original order was observed in the native solver.

| Normal solve | Total impulse, mN·s | Normal work, µJ | Slower upper targets, mN·s | Slower work, µJ |
|---|---:|---:|---:|---:|
| Recorded order 0123 | 3.780207 | −0.28150 | 3.712407 | −0.13621 |
| Reverse 3210 | 4.222934 | +6.52048 | 3.794696 | +0.45223 |
| Lower first 2301 | 4.253347 | +7.30267 | 3.804544 | +0.53837 |
| Simultaneous unilateral solution | 4.243132 | +7.02843 | 3.806024 | −0.25522 |

Row 3 can withdraw a carried impulse before or after the upper rows act. With one pass through the rows, that timing controls how much closing the other points perceive. Both friction anchors hit their limits for every order at this visit. The normal sum sets these limits. Replaying the tangent updates in their original order gives a span of 252.799 µN·s in combined vertical impulse on this jaw.

## Independent check of item 019

All 16 active sets were checked in exact rational arithmetic at the printed and captured precisions. In each trial only the two upper rows carry positive normal impulse in the simultaneous solution. Both lower speeds exceed their respective targets. Even quadrupling the two lower targets leaves the original simultaneous solution unchanged. The independently calculated totals and work agree with the submitted answer. Each normal impulse in all 24 original-gain sweeps agrees within 0.001 µN·s with the separate binary32 replay. The stored row multipliers affect each sequential increment. They do not change the physical response matrix used for velocity updates.

Two qualifications to the archived answer matter. The ideal planar velocity field has three degrees of freedom. The recorded response matrix has algebraic rank four, with an effectively negligible fourth eigenvalue near 1.2 × 10⁻²³ inverse kg. The slow targets also have a small nonzero discrepancy. Treating a corner combination as exactly invariant would overstate the precision. At fixed mean upper target a 0.01 mm/s increase in the difference transfers about 0.015 mN·s from one row to the other. The difference between the impulses changes by about 0.030 mN·s.

This checks an isolated numerical mechanism. A simultaneous solution can deliver more positive work than the native update. Neither a converged solve nor a change of order guarantees a physically correct result. The next test must carry the change into the final velocity pass, other constraints and later calls while retaining the initial history.

## Included tables

[order-focus.csv](order-focus.csv) · [order-summary.csv](order-summary.csv) · [solutions.csv](solutions.csv)

Assisted by Codex
