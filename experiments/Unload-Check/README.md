# What the unloading calculation can explain

[Experiment index](../README.md) · Historical simulation notes · Unload-Check

The independent symmetric calculation checks out. The pitch rate stays within **±44.72 µrad/s**. The strongest evidence about the measured response is a paired experiment on the first unloaded call. In the CPU +0.30° history, changing only how the solver handles newly selected friction anchors **reversed the normal angular impulse** at the same entering state. The normal and friction responses must be examined together.

## First unloaded call

The plate entered call 300 at +0.084266 µrad and +44.72384 µrad/s. The central 0.9 N load had been removed and the jaws remained closed. Off used the original calculation. Fresh omitted the initial mismatch for newly chosen friction anchors. Both runs matched through 299 and had identical reported incoming state, commands, contact geometry and anchor sites on 300. Later inputs can diverge.

| CPU +0.30° | Normal Y impulse | Friction Y impulse | Measured ΔHᵧ | Outgoing rate |
|---|---:|---:|---:|---:|
| Off | +4.9644 | −6.4225 | −1.4581 | −109.825 |
| Fresh | −0.2327 | −0.3486 | −0.5814 | −16.894 |
| Fresh minus off | −5.1971 | +6.0738 | +0.8768 | +92.930 |

Angular impulses are in µN·m·s and rates in µrad/s. The measured changes include nominal damping. The two changes in contact impulse partly cancel. The experiment identifies sensitivity to friction preparation. It cannot resolve the order of pushes within the solve.

## Could the proposed normal spring produce these impulses?

For each 4 ms call, start the planar model at the measured incoming pitch and rate. Use the specified normal torque −Kₙθ with Kₙ = 280.576817 N·m/rad. Let the two shear forces vary arbitrarily within ±0.5 N per pad. Their combined torque u has magnitude at most 0.005 N·m. This gives the model more freedom than any particular shear spring.

The planar equation is Iθ″ + Kₙθ = u. Put k = √(Kₙ/I), h = 0.004 s and x = kh. With zero shear torque, the mean pitch over the call is

θ̄₀ = θin sin(x)/x + ωin (1 − cos(x))/(k x).

A torque applied at time s contributes to mean pitch with nonnegative weight (1 − cos(k(h−s)))/(Kₙ h). The largest changes in mean pitch therefore come from constant positive and negative torque at the limit. The radius about θ̄₀ is

r = (0.005/Kₙ) (1 − sin(x)/x).

Multiply both extremes by −Kₙh to bound normal angular impulse. This calculation uses only the entering state and allows unobserved motion within the call. A value inside the interval meets a necessary condition only.

- **Call 300** permits −1.732 to +1.365 µN·m·s. Off lies outside by 3.599. Fresh lies inside.
- **Call 309 off** permits −3.067 to +0.031. The measured −4.041 would require a mean pitch of +3.600 µrad. The measured endpoint pitches were +1.602 and +0.253 µrad. Even the most favourable shear history in this model falls short by 0.974 µN·m·s.
- Across calls 300–309 the number outside this interval was 10 of 10 off and 8 of 10 fresh at +0.30°. At −0.30° it was 9 and 6, and at −0.25° it was 9 and 6.

These are independent one-call consistency tests for the specified planar law. The native system has other rotational axes, drive reactions, changing contact patches, discrete updates and no demonstrated fixed normal stiffness or fixed per-pad force limit. The comparison rules out this reference as a full account of the impulses. It does not establish a defect.

## Pitch, rate and work over the ten calls

As a separate descriptive check, fit mean normal torque through the origin to either the arithmetic mean of the endpoint pitches or the arithmetic mean of endpoint Y rates. Each regression uses ten calls from one run. The fixed comparison uses −280.58 times mean endpoint pitch. Errors below are RMS angular impulse errors in µN·m·s. The two fitted coefficients have units of N·m/rad and N·m·s/rad respectively.

| +0.30° | RMS normal impulse | Fixed error | Pitch coefficient | Pitch error | Rate coefficient | Rate error |
|---|---:|---:|---:|---:|---:|---:|
| Off | 10.247 | 9.385 | −1762.50 | 6.874 | −2.19 | 10.065 |
| Fresh | 6.802 | 6.823 | +3.82 | 6.802 | −2.07 | 6.659 |

The pitch relationship changes substantially between the two runs. The rate relationship is weak. Endpoint means include the response itself. A rate coefficient alone cannot identify an energy source.

Use each Y angular impulse times mean endpoint Y rate as a work proxy. On call 309 off, the normal term contributes **+0.984 nJ** and friction −0.164 nJ. For the full ten calls the signs reverse.

| +0.30° | Normal Y | Friction Y | Nominal damping Y | Change in ½Iωᵧ² | Plate kinetic change | Plate + jaws + nominal drive spring change |
|---|---:|---:|---:|---:|---:|---:|
| Off | −4.217 | +5.047 | −0.00082 | +0.830 | +3.940 | +3.941 |
| Fresh | −2.336 | +2.384 | −0.00053 | +0.048 | +0.332 | +9.643 |

All entries are nJ. Using pitch travel divided by time instead gives off Y estimates of −6.441 and +8.594 nJ. Even the **sign** of full normal pair work can depend on the proxy. For off, the average endpoint velocity method gives +127.23 nJ while transported point travel gives −1.13 nJ. The full pair includes translation, all rotations and both bodies. These are approximations from reported impulses and endpoints. They cannot measure instantaneous power or separate drive input, contact storage and numerical effects. The final column excludes unmeasured contact storage.

## Independent planar replay

The unloaded vertical and pitch modes have frequencies 1270.001 and 187.185 rad/s. The initial signed shear forces are −0.447636 and −0.452364 N. The symmetric maximum tension is bounded by 0.45358943 N, leaving at least 0.04641057 N before slip. At 40 ms the pitch rate is +16.029 µrad/s. Vertical mode energy is 202.527 nJ and the decoupled pitch mode holds 0.009434 nJ. A rate of 421.83 µrad/s requires 0.839412 nJ.

The first-order coupling estimate of 0.2548 µrad/s per newton is dimensionally consistent. **An 18% split is insufficient in these simulations.** With K left and right equal to 10⁶(1+e) and 10⁶(1−e) N/m, the elastic-plastic solutions give the following rates.

| e | Peak absolute rate | Signed rate after 40 ms |
|---:|---:|---:|
| +0.01 | 55.08 | +38.37 |
| +0.10 | 215.45 | +160.68 |
| +0.18 | 319.86 | +219.77 |
| −0.18 | 279.03 | −195.15 |
| +0.50 | 777.57 | +672.51 |

At ±0.183 both peaks also remain below 324 µrad/s. These comparisons assume a particular stiffness scale, excitation, cap and duration. At equal stiffness with left and right arms 5.5 and 4.5 mm, recalculating the static preloads gives a peak of 297.20 µrad/s without sliding. An arm difference of 1.8 mm at fixed 10 mm span would require one initial force of 0.5334 or 0.5286 N depending on direction. Both exceed the 0.5 N cap, so that proposed static start is infeasible under these assumptions.

symmetric.csv and coupling.csv cover the planar calculations. onset.csv pairs the three first calls. calls.csv includes 299 for context. windows.csv covers 300–309 and includes fits against incoming, outgoing, averaged and travel-based rates. Pitch is in µrad and rates in µrad/s. A positive mechanical_loss_nJ denotes a decrease in the measured mechanical energy for this zero-load interval.

## Included tables

[calls.csv](calls.csv) · [coupling.csv](coupling.csv) · [onset.csv](onset.csv) · [symmetric.csv](symmetric.csv) · [windows.csv](windows.csv)

Assisted by Codex
