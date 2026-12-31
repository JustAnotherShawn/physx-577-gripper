# A stationary grip can lose pressure inside a solver step

[Experiment index](../README.md) · Historical simulation notes · Pressure

**All ten new predictions passed** on the RTX 3090. Our calculation predicted the force sum to within 0.00115 N and the joint coupling offset to within 0.00241 µm. The largest loss of pressure reached 22% even though the plate stayed almost still.

These results apply to the aligned 10 mm FLOOR simulation with dynamic contact solved last. The offset is q7 + q8. The normal reaction is the sum of the magnitudes reported at the two sides. The net force on the plate can be close to zero.

| Position passes | Stiffness, N/m | Damping, N·s/m | Predicted N | Measured N | Predicted offset, µm | Measured offset, µm |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 400 | 80 | 1.82754 | 1.82733 | −1.0776 | −1.0788 |
| 32 | 400 | 80 | 1.68237 | 1.68123 | −2.8057 | −2.8052 |
| 128 | 400 | 80 | 1.90990 | 1.90977 | −0.3981 | −0.3981 |
| 64 | 200 | 80 | 0.91378 | 0.91372 | −0.5388 | −0.5383 |
| 64 | 400 | 0 | 1.99994 | 1.99970 | −1.1792 | −1.1810 |
| 64 | 400 | 240 | 1.55879 | 1.55866 | −0.9191 | −0.9215 |

The first row informed the calculation. We saved the other five rows and tolerances before running them. Each case changed one setting at step 250 after a shared approach. The comparison uses steps 260–289. We checked the scene, source, live modules, all readbacks, shared history, contact throughout the load, and free motion after release. At 32 passes the opening still shrank by 1.83 µm across the 30 steps.

## Why damping can matter at rest

Consider one position pass of duration h. Each finger weighs 0.0265 kg. Call that mass m. The joint coupling acts first. In the balanced model it gives both joint coordinates a positive impulse J/2. The single motor then subtracts J from joint 7. That leaves the driven coordinate moving at −J/(2m) just before the two contacts stop both fingers.

A damper that responds to this temporary velocity reduces the motor impulse even when the fingers end each pass stationary. With stiffness k, damping d, extension q and P position passes, the resulting model gives

h = 0.004 / P
    F = J/h = k q / (1 + h (d + h k) / (2m))
    q7 + q8 = −F h² / (m β), where β = 2 / √P

We used q = 5 mm for the original forecasts. The GPU schedules the coupling before the motor in PxgArticulationCore.cpp lines 636–704. Reversing those two operations in the ideal model gives a different prediction. At the measured extension and damping of 240 N·s/m the motor-first model gives 1.277 N, the coupling-first model gives 1.559 N and the GPU reports 1.559 N.

These are measurements at the call boundary. We have not measured the intermediate velocity directly. A separate experiment will limit the motor for a single call to check whether it is already delivering the lower impulse. Removing damping would also alter real motion and is unsuitable as a fix.

## Included tables

[comparison.csv](comparison.csv) · [orders.csv](orders.csv) · [pressure-forecast.csv](pressure-forecast.csv)

Assisted by Codex
