# 029 · Finite contact duration and the tilt limit

[Experiment index](../README.md) · Historical simulation notes · Soft-029

**Finite compliance smooths the tilt response in this model.** The instant at which we read the result also matters. At zero tilt, one damped case is compressing the right pad at 62.5 µs. The other two reach it later. All three finish with the same impulses, velocities and energy. Increasing stiffness alone retains rebound and cannot reproduce the perfectly plastic 029 rule.

This is a hypothetical force law. No measured stiffness, damping or duration for the gripper is assumed. This exercise provides a simulation control for interpreting closely spaced impacts. It establishes neither a PhysX defect nor a fix.

## Setup and energy

Three fixed gap rows P = L+, M = L−, R act on a 53 g jaw coordinate and 159 g plate with inertia 0.000159 kg·m². Their rates are v+u+0.03w, v+u−0.03w and v−u+0.12w in SI. Initial rates are −10 mm/s. The gaps begin at 156.25+30x, 156.25−30x, 312.5+120x nm for angle x in µrad. There is no drive, preload or friction.

For gap g, compression q = max(−g,0), closing speed c = max(−ġ,0), the force is kq(1+dc). The damping term acts only during compression. In SI,

U = Σ k q²/2
    d(K + U)/dt = −Σ k d q c² ≤ 0

Thus kinetic energy can rise during unloading while total mechanical energy stays bounded by 2.65 µJ. Compression here stores energy and is intentional. It cannot be equated with rigid numerical penetration. For finite k and d the right-hand side is locally Lipschitz, including at zero gap and zero speed. The energy bound controls speeds over a finite observation time. Unique trajectories depend continuously on initial tilt, even if the set of loaded rows changes. The bound need not be uniform as stiffness grows.

## What the 62.5 µs snapshot misses

At x = 0 and d = 1000 s/m, the left pair first touches at 15.625 µs. The following times and final impulses come from the isolated-contact calculation below.

| k (N/m) | Left release (µs) | R starts (µs) | R releases (µs) | R impulse at 62.5 µs (µN·s) | K at 62.5 µs (µJ) | U at 62.5 µs (µJ) |
|---:|---:|---:|---:|---:|---:|---:|
| 10⁹ | 26.466994 | 59.918670 | 67.860512 | 21.395627 | 0.925907 | 0.013230 |
| 10¹⁰ | 19.053539 | 64.656941 | 67.168371 | 0 | 0.964684 | 0 |
| 10¹¹ | 16.709199 | 66.155313 | 66.949497 | 0 | 0.964684 | 0 |

At the sample the softest R compression is 5.143959 nm. For the two stiffer pads the gaps are still +6.579470 and +11.150063 nm. The stiffness at which R arrives exactly at the sample is about 2.539704 × 10⁹ N/m.

By 125 µs every zero-tilt damped run has impulses (276.247744, 276.247744, 42.064327) µN·s. The jaw and plate move at 1.218110 and 3.210259 mm/s, with w = 0.031746662 rad/s, K = 0.938752667 µJ, U = 0 and dissipated energy 1.711247333 µJ. Positions still reflect the different timings. Without damping the left pads each transfer 397.5 µN·s, both coordinates exit at 5 mm/s, spin is zero, K = 2.65 µJ, and R stays clear.

### Independent timing calculation

Use nm, µs and mm/s, with D = d/1000 and κ = k/10⁹. The symmetric left compression satisfies q″ = −ω²q(1+D max(q′,0)), ω² = 80κ/1590. For an isolated R strike replace 80 by 184. During compression integrate q′/(1+Dq′) against q′. Define H(c) = [Dc − log(1+Dc)]/D², taking H(c) = c²/2 when D = 0. For incoming speed c₀, the resulting rebound speed r and total contact duration h are

r = ω q_max = √(2 H(c₀))
    ω h = π/2 + ∫₀ᶜ⁰ dc / [(1+Dc) √(2(H(c₀)−H(c)))]

The integral uses c = c₀(1−s²) to remove the endpoint singularity and composite Simpson quadrature at two resolutions. The return stroke is an undamped quarter cycle. At D = 1 a 10 mm/s strike rebounds at 3.899257552 mm/s regardless of stiffness.

Until R touches, its gap equals 156.25 − 5τ + g_left/2 nm, with τ measured in µs from first left contact. This decreases through left release and is still positive there. Afterwards g_left = r(τ−h). Thus R arrives at τ = (312.5−rh)/(10−r) when r < 10. Its incoming speed is (10−r)/2. During its strike the left rows remain open. The maximum decrease of the M opening speed is 16 J_R/1590, less than r.

## The order of the limits matters

At each fixed stiffness the two sides approach the same zero-tilt value. Across both signs, three stiffnesses and both damping settings, maximum absolute differences from x = 0 at the 62.5 µs sample shrink as follows.

| Angle magnitude (µrad) | Either speed (mm/s) | Spin (rad/s) | Any impulse (µN·s) | K (µJ) |
|---:|---:|---:|---:|---:|
| 10⁻⁴ | 0.003395 | 0.00013925 | 0.369048 | 0.00014069 |
| 10⁻⁵ | 0.000338 | 0.00001393 | 0.036902 | 0.00001388 |
| 10⁻⁶ | 0.00003379 | 0.000001393 | 0.003690 | 0.000001386 |

These differences come from the separate adaptive reference. Some individual differences in the fixed-step output fall below its numerical uncertainty.

With d = 1000 s/m, taking x to zero first and then k to infinity gives K = 0.964683663 µJ at 62.5 µs. Taking k to infinity first at small fixed nonzero tilt lets each contact finish before the next. The separate-impact limits as tilt then vanishes are different.

| Law at 62.5 µs | From below (µJ) | Exactly zero (µJ) | From above (µJ) |
|---|---:|---:|---:|
| Rigid plastic 029 | 0.808611633 | 0.551327055 | 0.453404365 |
| Compliant, stiffness sent to infinity first | 1.264081862 | 0.964683663 | 0.712065185 |

For the latter row, an isolated left hit transfers 1590(10+r)/49 = 451.016725 µN·s. The other left row still closes at 1.206592 mm/s and receives 68.720199 µN·s by the same rebound rule. From below, P precedes M and R opens at 5.193342 mm/s. From above, M precedes P and R closes at 12.118199 mm/s across a limiting 156.25 nm, receiving 142.471138 µN·s before the sample. All rows then separate. These impulse predictions agree with the added ±0.001 µrad runs at 10¹⁵ and 10¹⁷ N/m. Extreme stiffnesses serve only to probe the mathematics.

For comparison, the rigid plastic row uses the same impulse calculation with zero rebound. Near zero the ordered left pair give 324.489796 then 119.200333 µN·s, with R adding 78.351185 only from above. At the exact tie both left pads receive 198.75, then M adds 14.520548 while R adds 44.469178. That discontinuity can arise without any time discretization.

## Numerical checks

The C++ program uses fixed-step RK4 in body coordinates. The Python reference advances the three gaps, three impulses and accumulated loss with adaptive Dormand–Prince 5(4), drifting exactly in free flight. It reconstructs velocities from impulse balance. The table gives worst absolute discrepancies across all 90 cases at each resolution. Drift is the original maximum sampled |K+U+loss−2.65| in µJ.

| Steps | Step (ns) | Either speed (mm/s) | Spin (rad/s) | Any impulse (µN·s) | K (µJ) | Drift (µJ) |
|---:|---:|---:|---:|---:|---:|---:|
| 16,384 | 3.815 | 2.10e−5 | 3.50e−7 | 8.77e−4 | 7.40e−6 | 9.18e−6 |
| 32,768 | 1.907 | 5.76e−6 | 1.62e−7 | 2.55e−4 | 2.55e−6 | 2.55e−6 |
| 65,536 | 0.954 | 1.23e−6 | 6.27e−8 | 7.92e−5 | 1.07e−6 | 1.07e−6 |

The finest sampled mechanical-energy excess was 6.54e−7 µJ, about 2.47e−7 of the initial energy, all in undamped cases. The damped runs showed no sampled excess. Sampled extrema can miss peaks between steps. Contact and damping switches are only piecewise smooth. The error envelope shrinks, with individual exceptions such as the worst loss error increasing slightly at the final refinement. A uniform fourth-order claim would be unsupported.

Tightening the adaptive tolerance tenfold changed either linear speed by at most 1.80e−9 mm/s, any impulse by 1.19e−7 µN·s and K by 9.52e−10 µJ over both sample times. Its largest sampled energy residual was 1.25e−10 µJ. These are empirical checks. The script also checks linear and angular impulse balance, geometric consistency and energy accounting in all 270 input rows.

The original C++ sweep and adaptive Python calculation are summarized here. The full programs and the two adaptive snapshots are omitted.

* convergence.csv contains maximum errors by stiffness, damping and step count. k = 0 and d = −1 mark the combined envelope.
* zero.csv contains analytical zero-tilt timing and impulse predictions. Infinity marks absent R contact. A zero crossover marks no applicable threshold.
* approach.csv compares both signs with zero at each angle magnitude and lists their separate R impulses.
* stiffer.csv probes the order of limits for d = 1000 s/m.

## Included tables

[approach.csv](approach.csv) · [convergence.csv](convergence.csv) · [stiffer.csv](stiffer.csv) · [zero.csv](zero.csv)

Assisted by Codex
