# What changes when contact takes time?

[Experiment index](../README.md) · Historical simulation notes · Contact-Duration

**The 1.25 mm/s jump at simultaneous impact depends on the contact law.** An ideal rigid plastic collision gives a sharp change at exact symmetry. Two illustrative models with a finite response time both approached zero plate speed continuously as the gaps became equal. Neither model is calibrated to physical pads. Changing a physical response time is different from changing how long a computer takes to run a solver.

## Same incoming motion, different duration

Each 26.5 g jaw moves inward at 10 mm/s toward a stationary 159 g plate. The ideal gear keeps the jaws moving equally. With mean clearance 156.25 nm and an extra 1 nm on the right relative to the left, the left strikes first. The table gives plate speed after both contact forces cease for the spring model, or its limiting value for the purely dissipative model. The time scale is a material parameter in this comparison. It is neither the integration step nor the full duration of a hit.

| Response scale | Spring and damping, mm/s | Damping alone, mm/s |
|---|---:|---:|
| 0.1 µs | 1.28548 | 0.56550 |
| 1 µs | 0.43592 | 0.01975 |
| 10 µs | 0.01660 | 0.000625 |

The instantaneous plastic result is 1.25 mm/s at all three scales. At exactly equal gaps all three laws give zero plate speed. Reversing the geometry reverses the plate motion. The spring model can rebound slightly. The damping-only model cannot restore compressed material. Their different answers show why agreement with a rigid reference alone cannot establish physical behavior at near-simultaneous impacts.

## Spring and damping

Write g for signed gap, s for gap rate, μ = 1/(1/m + 1/M) with m = 53 g and M = 159 g, and τ for response scale. At positive clearance force is zero. During compression or recovery take the positive part of −μg/τ² − 2ζμs/τ. The clamp prevents tensile force. Switching off the force during recovery can discard stored energy. This is an illustrative contact law. The table uses damping ratio ζ = 4, whose isolated rebound speed is about 1.41% of approach speed.

Use units τ for time, cτ for length and c for velocity, where c = 10 mm/s. Begin at first touch with gaps (0,x) and rates (−1,−1), x the clearance difference divided by cτ. Each gap acceleration is its own pressure plus half the opposite pressure. During single contact a damped oscillator drives the active gap. The other gap follows from free flight plus half the response. While both act, the half-sum and half-difference obey independent equations y″ + 2ζλ y′ + λ y = 0 with λ equal to 1.5 and 0.5 respectively. The code evaluates exponential or sinusoidal solutions and locates contact entry and loss of positive force by bracketed root finding. The impulse totals follow from the measured speed changes in each phase.

Over 30 shared cases with ζ equal to 1, 4 and 10, the largest difference in dimensionless velocities, individual impulses or peak compression was below 8×10⁻¹⁴. This checks numerical consistency between implementations. It cannot identify the right material parameters.

## Included tables

[contact.csv](contact.csv) · [dash.csv](dash.csv) · [rk.csv](rk.csv) · [scale.csv](scale.csv)

Assisted by Codex
