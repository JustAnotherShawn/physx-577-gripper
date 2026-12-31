# Independent calculation of two tip-on-edge impacts (cases A and B)

Independent blind calculation from `inputs.json`, `A-start.txt`, `B-start.txt` only. No dynamics or collision engine, no other folder, no earlier result was used. All arithmetic is in the enclosed plain-Python scripts.

## 1. Verdict

**Geometry (both cases).** The tip's front face (outward normal −n) approaches the plate's vertical edge P0–P5 with a 0.98999 mm gap at 20.000 mm/s. Flat against the edge it would touch along a 3.000 mm line that runs from the tip's bottom edge (z = −3.000 mm about the tip centre) up to the plate vertex P0 (z = −0.00002 mm, i.e. at the tip's centre height). Both load heights (−2.75 mm and −1.50 mm) lie inside that line, so in both cases a seated face **can** carry the push with no rotation at all.

**What decides the outcome.** The load starts at 0.048 s, when the gap is still 29.99 µm. The tip therefore flies 1.34 ms under force *and moment* before touching, and arrives pitched by 0.025° (A) or 0.014° (B). The first impact is a **point** (tip bottom edge crossing the plate edge), not a line; the top of the line is still 1.31 µm (A) or 0.74 µm (B) open and closes 0.147 ms (A) or 0.170 ms (B) later. For rigid bodies these are two separate inelastic impacts, and together they leave the tip rocking at −2.99 rad/s (A) or −1.50 rad/s (B). If the two touches are treated as one (exactly flat arrival, a contact compliance above about a micron, or a time step that cannot separate them, 0.5 ms or longer in my scheme) the same bodies seat without rocking. The result is discontinuous between the two; this is the non-uniqueness in the problem.

| | Rigid, event-resolved reference | Seated branch (my 4 ms scheme gives this) |
|---|---|---|
| **A** at 0.148 s | pitch **+7.8238°**, pitch rate **+2.58766 rad/s**; tip has tipped over its bottom edge and leaves the plate | pitch 0, rate 0; reaction 0.0530 N at −2.750 mm, vanishes at 0.148 s |
| **A** at 2 s | free spin 2.58766 rad/s; unwrapped pitch 282.405°, signed pitch **−77.595°**, 3D difference 77.595°, gap 12.34 mm | tip at rest on the edge, gap 0 |
| **B** at 0.148 s | pitch −0.5387°, yaw −0.4623°, relative pitch rate **+0.2328 rad/s** (mid-rocking on P0) | pitch 0.0000°, yaw −0.4880°, rate 0.0000 |
| **B** at 2 s | pitch **+23.316°**, yaw **−18.309°**, 3D difference 28.743°, rate +0.2025 rad/s, gap 6.61 mm | pitch +1.516°, yaw −18.267°, 3D difference 19.000°, rate +0.0051 rad/s, gap 5.77 mm |

- **A.** In the rigid reference the tip rocks (bottom, top, bottom impacts at 0.049343, 0.049490, 0.061663 s), then has 2.28 times the energy needed to pass the tip-over pitch of 2.824°, rotates away under the load and separates at 0.148 s. The numbers are exact to about 1e-8, but the whole branch exists only because of the 1.3 µm lead of the bottom corner.
- **B.** With friction 0.5 every impact sticks, the tip rocks slowly about stuck pivots (four impacts) and the push ends in the middle of a rocking swing. The plate's rotation (0.309 rad/s, mostly pitch) and the yaw (−18.3° at 2 s) are robust and agree between both branches. The relative pitch is not: it depends on the rocking phase at 0.148 s. Moving the starting gap by 1 µm changes the 2 s pitch by about 2°; 10 µm changes it by 20°.
- **For comparison with a 4 ms simulation.** A step of 4 ms cannot see the 0.15 ms between the two touches. A discrete scheme with both ends of the line in its contact set and a converged solve should land on the seated column. Rotation in A at 4 ms would then come from the contact set (for example one point instead of two) or the solver, not from the rigid sequence. Sub-stepping to 0.25 ms or below makes the rocking appear, and it converges to the reference column (table in section 7).

## 2. Files

| File | Content |
|---|---|
| `checkpoints_reference.csv`, `checkpoints_discrete_4ms.csv` | the supplied checkpoint rows, filled; same first 13 columns, extra columns after `notes` |
| `tables/frames_*.csv` | all 501 states: poses, velocities, impulse vectors, reaction heights, gap, energy (B reference: the h = 61 ns run, plus a file of extrapolated scalars with error estimates) |
| `tables/events_reference.txt` | impact and separation times, impulse vectors, heights, velocity jumps |
| `tables/hand_calc_output.txt`, `tables/geometry_output.txt` | the hand calculations written out |
| `tables/convergence.txt`, `conservation.txt`, `penetration.txt`, `sensitivity_A.txt`, `sensitivity_steppers.txt` | checks |
| `code/` | `geometry.py`, `hand_calc.py`, `planar_A.py`, `sim3d.py`, drivers, `jobs.txt`, `run_all.sh` |

Three independent calculations support each other: closed-form hand calculations (`hand_calc.py`), an event-resolved planar solver for A (`planar_A.py`), and a general 3D time stepper (`sim3d.py`) used for B, for the 4 ms comparison and as a cross-check of A.

## 3. Inputs, conventions, assumptions

- SI units, gravity zero, identity shape transforms, quaternions normalised (both become exactly identity). World COM = actor origin + R·local COM. Inertia = R_actor·R_principal·diag(I)·R_principalᵀ·R_actorᵀ.
- All 288 binary32 words in the two start records equal the JSON values (`geometry.py`).
- Hull = convex hull of the stored vertices; face planes are rebuilt from the vertices. The stored planes differ from them by at most 2.6 nm (plate) and 0.38 nm (tip) in offset and 4e-8 rad in direction, which moves the gap by 0.06 nm. This is far below anything that matters.
- A: plate inverse mass and inverse inertia zero. B: both bodies free, no joint.
- Load: constant world force F = 0.05300000 N along −n on the tip COM plus a constant world moment about +t (A: +1.457500e-4 N·m, B: +7.950001e-5 N·m), on for 0.048 ≤ t < 0.148 s. Identity: r × F with r = z·k gives −F z t, so the wrench equals the force −F n acting at height z = −2.750000 mm (A) or −1.500000 mm (B) on a lever that stays in world axes. The moment is added once.
- Contact: non-penetration at zero geometric gap, no spring, no adhesion. Restitution 0 (Newton, per contact, with complementarity; this is Moreau's law and equals the kinetic-energy-minimising admissible velocity). Coulomb friction with μ = 0.5 for B (both bodies 0.5, static = dynamic), frictionless for A.
- Angular damping (B, 0.05 s⁻¹): interpreted as dω/dt = −c·ω for each body, an external torque −c·L; over one step L is multiplied by exp(−c·h). Linear damping is zero.
- Gyroscopic term: included. Angular momentum L about the COM is the state and ω = I_world⁻¹ L is recomputed from the current orientation each step, which is I·dω/dt + ω × Iω = torque.
- Angles as requested: u = R_tip n, a = R_plate n, b = R_plate t, c = R_plate k; pitch = atan2(−u·c, u·a), yaw = atan2(u·b, u·a), pitch rate = (ω_tip − ω_plate)·b, 3D difference = 2·acos|q_tip·q_plate|. Positive pitch is a rotation of the tip about +t, which swings its top edge away from the plate.

## 4. Geometry and first contact

Values from `geometry.py` (exact rational arithmetic) and `hand_calc.py`. Vertices are numbered as in the input (T0–T7 tip, P0–P7 plate).

| Quantity | Value |
|---|---|
| Opposing features | tip face 2 (T4, T3, T2, T6; outward normal −n) and plate edge P0–P5 (between plate faces +x and +y; direction exactly k; length 18.898 mm) |
| Contact normal | n = (0.8, 0.6, 0); it lies inside the edge's normal cone between +x and +y. For the edge–edge point contact the normal is t × k = n exactly, for any pitch about t while the plate has not turned |
| Initial gap | 0.98998790 mm (vertex-defined plane), 0.98998796 mm with the stored plane |
| Projected overlap | along k: z from −3.0000000 mm to −0.0000177 mm about the tip COM (2.99998 mm); along t: the edge passes 7 nm from the face centre line, face half-width 3 mm |
| Approach | 20.0000007 mm/s along −n; no-load touch would be at 0.04949939 s |
| Gap when the load starts | 29.98787 µm |
| Tip | m = 26.49999782 g; I_n, I_t, I_k = 1.5900, 3.003333, 3.003333 ×10⁻⁷ kg·m²; principal axes are n, t, k; COM to front face a = 5.000 mm, to bottom face b = 3.000 mm |

Free flight under load for τ = t − 0.048: cn = cn₀ − v₀τ − (F/2m)τ², pitch θ = (M/2I_t)τ², with F/m = 2.000000 m/s² and M/I_t = 485.294 rad/s² (A) or 264.706 rad/s² (B). The bottom-front edge gap is g_B = cn − a·cos θ − b·sin θ − n_edge. Its small-angle form is the quadratic g_on = v₀τ + (F/2m + bM/2I_t)τ².

| | A | B |
|---|---|---|
| First touch (exact root) | τ₁ = 1.343477 ms, **t₁ = 0.049343477 s** | τ₁ = 1.368568 ms, **t₁ = 0.049368568 s** |
| Pitch, pitch rate at touch | 4.37961e-4 rad (0.02509°), +0.651981 rad/s | 2.47894e-4 rad (0.01420°), +0.362268 rad/s |
| COM velocity at touch | −22.68695 mm/s along n | −22.73714 mm/s along n |
| Gap still open at P0 | 1.3129 µm | 0.7434 µm |
| Contact point | z = −2.997810 mm about the tip COM | z = −2.998760 mm |
| Relative velocity there | normal −24.64147 mm/s, tangential (k) +3.26076 mm/s | normal −23.82349 mm/s, tangential (k) +1.81161 mm/s |

The first impact is therefore a point (edge–edge) in both cases.

## 5. Case A

### 5.1 Statics: when the support can balance the load

Frictionless line from z_B = −3 mm to z_T ≈ 0: R_T + R_B = F and z_B·R_B = F·h. For h = −2.75 mm, R_B = F·|h|/b = 0.048583 N and R_T = 0.004417 N, both positive. A seated face needs no rotation. It must rotate only if the load height leaves the interval [−3.000, 0] mm, and then about the nearer end (check: at 4 ms a load at −3.1 mm rotates the tip at 1.81 rad/s, at −3.5 mm at 12.8 rad/s; `sensitivity_steppers.txt`).

### 5.2 Rigid reference by hand

Single frictionless point with normal n at height r_k about the COM: effective inverse mass W = 1/m + r_k²/I_t, impulse P = −u_n/W, Δv_n = P/m, Δω = r_k·P/I_t.

1. **Impact 1, bottom edge, t = 0.049343477 s.** W = 37.7359 + 29.9230 = 67.6588 kg⁻¹ (effective mass 14.78 g). P₁ = 3.642019e-4 N·s along +n at z = −2.997810 mm. After: v_n = −8.943486 mm/s, ω = −2.983340 rad/s. Energy lost 4.487235e-6 J.
2. **Impact 2, P0 on the face, t = 0.049490214 s.** P0 is at the tip's centre height (lever −1.8e-8 m), W = 1/m. P₂ = 2.373831e-4 N·s. After: v_n = 0, ω unchanged = −2.985983 rad/s; the bottom edge leaves at +8.96 mm/s. Keeping both points closed would need P_B = −2.99e-4 N·s (tension), so the solution with P0 alone is the only admissible one. Energy lost 1.063222e-6 J.
3. **Pivot on P0, 12.17 ms.** The reaction passes through the COM, so the pitch acceleration is M/I_t = 485.29 rad/s². Pitch reaches −0.525° and returns with ω = +2.985663 rad/s.
4. **Impact 3, bottom edge, t = 0.061662925 s.** P₃ = 1.322589e-4 N·s at z = −3.000000 mm. Identity: ω_after/ω_before = I_t/(I_t + m·b²) = 0.557377. After: ω = +1.664542 rad/s, v_n = +4.993627 mm/s. Energy lost 5.921402e-7 J.
5. **Rocking on the bottom edge under load.** With the corner on the edge, cn = a·cos θ + b·sin θ and the load has the potential V(θ) = F·cn − M·θ. The torque is restoring while b·cos θ − a·sin θ > |h|. Tip-over pitch θ_c = 0.049291 rad = 2.82418°. Barrier V(θ_c) − V(0) = 3.2808e-7 J. Kinetic energy after impact 3: ½(I_t + m·b²)ω² = 7.4647e-7 J, which is 2.28 times the barrier. The tip passes θ_c between 0.096 and 0.100 s and the load then drives it on.
6. **Release, t = 0.148 s.** Pitch 7.823798°, ω = 2.587662 rad/s, COM velocity +5.929468 mm/s along n and +0.1471 mm/s along k. The reaction was 0.055708 N just before (mean per frame during the push 0.0521 to 0.0556 N, against 0.0530 N applied); with the load gone the required reaction would be negative, so it vanishes at once and the gap opens.
7. **Free flight to 2 s.** Constant spin 2.587662 rad/s (148.26°/s) about t. Unwrapped pitch 282.4052°; signed pitch −77.5948°; 3D difference 77.5948°; hull gap 12.339 mm. No further contact: the 3D stepper finds none after release, and the hull gap is positive at all 463 remaining frame ends (smallest 0.29 µm at 0.152 s). For |pitch| above 90° the yaw formula returns ±180° although the lateral tilt asin(u·b) is zero; the checkpoint notes mark those rows.

Tip-over criterion in general (frictionless, fixed edge): the tip tips over its bottom edge if ½(I_t + m·b²)·ω₃² > F·[a(cos θ_c − 1) + b·sin θ_c − |h|·θ_c], with ω₃ the pitch rate after the first rocking impact on the bottom edge. Here that needs ω₃ > 1.1035 rad/s, i.e. more than 1.980 rad/s left by the first double impact.

### 5.3 The 4 ms frames by hand

Scheme: load impulse first, then all contact candidates within the margin (sum of the two contact offsets, 1.111 mm) with the condition u_n + g/dt ≥ 0, then positions. Two candidates exist from the first frame on: P0 at z_T ≈ 0 and the bottom edge at z_B = −3 mm.

| Frame | By hand | Result |
|---|---|---|
| 0–11 | g/dt always exceeds the closing speed | no impulse; gap 29.98787 µm after frame 11 |
| 12, first loaded step | v_n = −v₀ − (F/m)dt = −28.0000 mm/s, ω = (M/I_t)dt = +1.941177 rad/s; both points closing; 2×2 solve | P_T = 3.489991e-4, P_B = 1.943313e-4 N·s, total 5.433304e-4, height −1.073012 mm; after: v_n = −g/dt = −7.496967 mm/s, ω = 0, gap 0 at frame end |
| 13, first full step in contact | v_n = −15.49697 mm/s, ω = +1.941177 | P_T = 2.163375e-4, P_B = 1.943321e-4, total 4.106696e-4 N·s, height −1.419633 mm; after: at rest |
| 14–36, incl. final loaded step | v_n = −8.0000 mm/s, ω = +1.941177 | P_T = 1.766676e-5, P_B = 1.943332e-4, total 2.120000e-4 = F·dt, height −2.750000 mm |
| 37, first free step | nothing to remove | impulse 0, reaction height undefined, tip stays at rest |

The stepper reproduces these to all printed digits. The pre-touch rotation never exists at 4 ms because load and contact meet in the same step.

### 5.4 Checks

Momentum along n: m·Δv_n = +6.871309e-4 = load −5.300000e-3 + support +5.987131e-3 N·s (residual 5e-15). Moment about the tip COM: I_t·ω = 7.771610e-7 = load 1.457500e-5 + support −1.379784e-5 N·m·s (residual 9e-17). Energy: 5.300000e-6 + load work 2.314250e-6 − impacts 6.142597e-6 = 1.471653e-6 J (residual 2e-14). The 3D stepper, extrapolated to zero step, gives the same release state within 2.9e-6 rad/s and the same 2 s pitch within 3e-4°. Lateral effects from input rounding stay below 0.004° (yaw) at 2 s.

## 6. Case B

### 6.1 First impact by hand (3D, both bodies free)

Contact point levers in (n, t, k): from the tip COM (−5.000744, 0.000007, −2.998760) mm, from the plate COM (+28.000, +4.000, −38.905) mm. Contact inverse-mass matrix W = W_tip + W_plate in (n, t, k), kg⁻¹:

```
W_tip   =  +67.6778   +0.0001  -49.9313      W_plate =  +3.2319  -0.0898  +1.7363
            +0.0001 +177.5805   +0.0001                 -0.0898  +3.8478  +0.2480
           -49.9313   +0.0001 +121.0015                 +1.7363  +0.2480  +2.0816
```

Sticking impulse P = −W⁻¹u = (+4.441756e-4, +1.8e-9, +1.592048e-4) N·s. |P_tan|/P_n = 0.3584 < 0.5, so it sticks. Incremental (Routh/Stronge) check: the initial slip is removed after 1.65e-5 N·s of normal impulse, and holding stick then needs |W_tt⁻¹W_tn| = 0.3916 < μ. An impact that ends in stick has a unique impulse, so Newton, Poisson and Stronge laws with e = 0 agree here. It would slip for μ < 0.3916.

After impact 1: tip v = (−5.9758, 0.0001, +6.0077) mm/s, ω = (0.0000, −1.4219, 0.0000) rad/s; plate v = (−0.3582, 0.0000, −0.1284) mm/s, ω = (−0.0024, +0.0344, +0.0034) rad/s. Energy 6.869657e-6 → 1.722959e-6 J. The stepper gives the same impulse to 5 parts in 10⁶.

Stuck-pivot identities (plate motion neglected): pitch acceleration F(b − |h|)/(I_t + m(a² + b²)) = 66.18 rad/s² toward closing on the bottom edge, M/(I_t + m·a²) = 82.57 rad/s² on P0; pitch-rate ratio across a stuck bottom impact (I_t + m·a²)/(I_t + m(a² + b²)) = 0.801471, across a P0 impact 1. The tip-over pitch on a stuck bottom pivot is 16°, far above the rocking amplitude (0.9°), so B cannot tip over.

### 6.2 Events of the rigid reference

From `sim3d.py` with landing at h = 61 ns. Times agree with the h = 244 ns run to 0.02 µs for the first two impacts and to 0.2 and 0.7 µs for the next two. The graze at 0.194 s is nearly tangential and its time differs by 24 µs between the two runs; its effect on the motion does not. Impulses on the tip in (n, t, k).

| t [s] | Contact | Mode | Impulse [N·s] | Height z | Relative pitch rate |
|---|---|---|---|---|---|
| 0.04936856 | bottom edge × plate edge | stick | (+4.44178e-4, 0, +1.59206e-4) | −2.99876 mm | +0.3623 → −1.4563 |
| 0.04953811 | P0 on tip face | stick | (+1.08448e-4, 0, −1.40e-6) | −0.0012 mm | −1.4680 → −1.4977 |
| 0.09236004 | bottom edge × plate edge | stick | (+8.6888e-5, 0, +3.3648e-5) | −2.98051 mm | +1.5058 → +1.1982 |
| 0.12871561 | P0 on tip face | stick | (+8.7650e-5, 0, −2.11e-6) | +0.0548 mm | −1.1867 → −1.2108 |
| 0.14800000 | load off; reaction vanishes, contact opens | | | | +0.2328 |
| 0.19401393 | bottom edge grazes the plate edge | slide | (+1.1444e-5, +2.7e-7, +5.274e-6) | −2.83872 mm | +0.2327 → +0.2130 |

Between impacts the tip pivots on one stuck point, so the whole normal reaction (mean 0.0496 N) sits at that point: at P0 (z ≈ 0) or at the bottom edge (z ≈ −2.93 mm in world k). The moment balance is closed by the tangential (friction) force on the face, whose lever is the 5 mm from the COM to the face. The files give both the normal-impulse height and the equivalent height of the whole reaction (moment about t divided by normal impulse); the latter is about −1.14 mm while on P0 and ranges from −0.93 to −2.25 mm over the push.

State at release (0.148 s), extrapolated, in (n, t, k):

| | Tip | Plate |
|---|---|---|
| ω [rad/s] | (−0.051387, +0.537676, −0.131448) | (−0.016671, +0.305135, +0.044818) |
| v [mm/s] | (−15.6685, −0.0371, −10.8786) | (−4.3668, +0.0008, +0.2325) |

After release both rotate freely with damping. At 2 s: tip ω = (−0.032124, +0.477454, −0.110429), plate ω = (−0.009673, +0.276363, +0.064247) rad/s; relative pitch +23.3156°, yaw −18.3094°, 3D difference 28.7433°, pitch rate +0.202452 rad/s, gap 6.607 mm. The yaw formula mixes with pitch; the lateral tilt asin(u·b) is −16.90°.

### 6.3 The 4 ms frames

Frame 12 by hand is a 6×6 sticking solve at the two points (matrix and solution in `hand_calc_output.txt`): P0 (+4.426065e-4, +5.7e-7, −1.2042e-5), bottom (+6.2921e-5, −9e-8, −1.2042e-5) N·s; total normal 5.055270e-4 N·s; normal-impulse height −0.373411 mm; equivalent height −0.612341 mm. Friction ratios 0.027 and 0.191, both stick. The stepper gives the same digits. Frame 13: 3.819888e-4 N·s at −0.576667 mm. Frames 14–36: 1.970e-4 falling to 1.965e-4 N·s per frame at −1.353 to −1.366 mm (equivalent −1.60 mm). Frame 37: no impulse. The face stays seated on the edge (relative pitch below 2e-6°) while the plate is pushed and turned.

A continuous-type run in which the tip starts 31 µm closer, so that it touches flat before the load begins, gives at 2 s pitch +1.5275°, yaw −18.367°, 3D difference 19.101°. The 4 ms scheme gives +1.5155°, −18.267°, 19.000°. The 4 ms result is thus the seated branch, resolved accurately; it differs from the reference by the branch, not by step error.

### 6.4 Checks

Linear momentum: final (−5.830000e-3, 0, 0) N·s = initial −5.300000e-4 + load −5.300000e-3 (residual 1e-13). Impulse passed from tip to plate: (−5.426229e-3, +7e-7, +2.830e-4) N·s. Angular momentum about the world origin changes only by the load and the damping torques (residual 1e-14 N·m·s). Energy: 5.300000e-6 + load work 4.721513e-5 − contact 5.741260e-6 − damping 5.211483e-6 = 4.156239e-5 J (residual 2e-16). No step of an audit run (6314 contact solves) had a second self-consistent stick/slip solution.

## 7. Convergence and numerical error

Values at 0.148 s and 2 s versus step h = 4 ms/nsub (full table in `convergence.txt`).

| h | A rate(0.148) | A pitch(2 s) | B rate(0.148) | B pitch(2 s) | B yaw(2 s) |
|---|---|---|---|---|---|
| 4 ms (discrete comparison) | 0.000000 | 0.000 | +0.000016 | +1.5155 | −18.2674 |
| 1 ms | 0.000000 | 0.000 | +0.000004 | +1.5170 | −18.2918 |
| 0.25 ms | −0.765776 | −65.301 | −0.238502 | −24.165 | −21.296 |
| 62.5 µs | +2.346844 | −103.642 | +0.291146 | +27.725 | −18.364 |
| 3.9 µs | +2.575400 | −78.921 | +0.238407 | +23.815 | −18.321 |
| 0.98 µs, landing | +2.586298 | −77.742 | +0.233200 | +23.353 | −18.310 |
| 0.24 µs, landing | +2.587337 | −77.630 | +0.232889 | +23.325 | −18.309 |
| 61 ns, landing | +2.587578 | −77.604 | +0.232811 | +23.318 | −18.309 |
| Richardson to h = 0 | +2.587659 | −77.5951 | **+0.232785** | **+23.3156** | **−18.3094** |
| Event-resolved (A only) | **+2.587662** | **−77.5948** | | | |

"Landing" ends a step exactly when a gap closes, so the impact is applied at touching. The remaining error is then first order and smooth: successive differences shrink by 4.0 for a 4 times smaller step in both cases.

Exact identities used (no numerics): the wrench-to-height equivalence; the static end reactions R_B = F|h|/b, R_T = F − R_B; the point-impact relations P = −u_n/W, W = 1/m + r_k²/I_t; the rocking ratios I_t/(I_t + m·b²) = 0.557377 and (I_t + m·a²)/(I_t + m(a² + b²)) = 0.801471; the tip-over condition of section 5.2; free flight under constant force and moment. Numerical: event times (root finding), the motion while a contact is closed, and all of case B after the first impact.

Numerical error bounds:

- A reference: event times move by less than 4e-10 s when the gap tolerance is changed tenfold and by less than 2e-14 s when the integration step is changed fourfold; pitch at 2 s is good to 3e-5°, the pitch rate to 3e-7 rad/s.
- B reference: |last difference|/3 gives ±1.4e-5° pitch and ±2.6e-5 rad/s at 0.148 s, ±0.0023° pitch, ±3e-5° yaw and ±2e-5 rad/s at 2 s. I would quote twice these as bounds.
- Peak penetration: 5e-17 m (A, 4 ms), 0 (B, 4 ms), below 1e-16 m in the fine runs, zero by construction in the event-resolved solution.

## 8. Sensitivity and non-uniqueness

**Impact sequencing (dominant, both cases).** Within rigid-body mechanics the supplied data do determine one result, the reference. What they do not contain is a contact stiffness or impact duration, and that is what would decide whether two touches 1 µm and 0.15 ms apart act as two impacts or as one. Sequential rigid impacts give ω = −m·b·v/(I_t + m·b²) = −147.5·v after a corner-first touchdown however small the tilt, here −2.986 rad/s. One simultaneous line impact gives 0, with the whole impulse at P0. The planar solver confirms the jump: touching 0.4 µs after the load starts (gap 8 nm) still gives the full tip-over, touching before the load gives nothing. I cannot prove where a compliant contact would fall between the two, so I give the family: if a fraction λ of the sequential pitch rate survives the touchdown, A stays seated for λ ≤ 0.2 (rocking dies out during the push), is released mid-rocking for λ between about 0.3 and 0.68, and tips over for λ ≥ 0.70 (`sensitivity_A.txt`, part 4).

**Starting gap.**

| Tip shifted along n by | A, rigid | B, rigid |
|---|---|---|
| −31 µm (touch before load) | seated, no rotation | seated: pitch(2 s) +1.53°, yaw −18.37° |
| −10 µm | rate(0.148) 2.5888, pitch(2 s) 282.54° | rate +0.458, pitch(2 s) +40.5° |
| −1 µm | 2.5878, 282.42° | +0.256, +25.2° |
| 0 | 2.5877, 282.41° | +0.233, +23.3° |
| +1 µm | 2.5875, 282.38° | +0.211, +21.3° |
| +10 µm | 2.5854, 282.14° | +0.007, +1.5° |
| +40 µm | 2.5722, 280.68° | −0.678, −70.8° |

A is insensitive once it rocks. B's pitch follows the rocking phase at release.

**Load height.** A: for −2.5 mm and above the tip does not tip over (it is released while still rocking); −2.6 mm is marginal; from −2.7 mm down it tips over (rate 1.63, 2.59, 3.63 rad/s at −2.70, −2.75, −2.80 mm). B: −1.4, −1.5, −1.6 mm give rate −0.030, +0.233, +0.440 rad/s at release.

**Friction (B).** For μ ≥ 0.40 everything during the push sticks and the release state is identical to all digits. Only the sliding graze at 0.194 s depends on μ: pitch(2 s) = 21.79°, 22.53°, 23.35°, 23.68° for μ = 0.40, 0.45, 0.50, ≥ 0.55. Below 0.3916 the first impact slips and the rocking changes (μ = 0.35: 23.9°; 0.30: 47.9°; 0.20: seated; 0: 23.8°).

**Damping, gyroscopic term, rounding (B, at 2 s).** No angular damping: pitch +24.52°, yaw −19.07°. Factor (1 − c·h) instead of exp(−c·h): no change at the sixth digit. Gyroscopic term dropped: pitch +22.78°, yaw −18.00°. Frame length taken as the binary32 value of 0.004: +0.0001°. A with the binary32 frame length: 3e-5° at 2 s.

**4 ms scheme.** Its results do not move with μ (0.4 to 0.6), the detection margin (0.5 to 2 mm), the binary32 frame length or the damping form, and move by less than 0.1° for a ±60 µm starting shift.

## 9. Uncertainty statement for later comparison

| Quantity | Reference | Numerical error | What else moves it |
|---|---|---|---|
| A impact times | 0.049343477, 0.049490214, 0.061662925 s | < 1e-9 s | starting gap: 0.04 ms per µm |
| A release pitch, rate | 7.823798°, 2.587662 rad/s | 1e-6°, 3e-7 rad/s | exists only on the sequential branch; otherwise 0 |
| A pitch at 2 s | −77.5948° signed, 282.4052° unwrapped | 3e-5° | 106° per rad/s of release rate |
| B first impacts | 0.04936857, 0.04953811 s | 2e-8 s | as A |
| B plate ω at release | (−0.01667, +0.30514, +0.04482) rad/s | 2e-7 | robust: within 0.6% on the seated branch |
| B yaw at 2 s | −18.309° | 6e-5° | damping −0.76°, gyroscopic +0.31°, branch ±0.06° |
| B release pitch rate | +0.232785 rad/s | 5e-5 | rocking phase: 0.022 rad/s per µm of gap, 2.3 rad/s per mm of load height; seated branch 0 |
| B pitch at 2 s | +23.316° | 0.005° | 2° per µm of gap; μ 0.40–0.55: 21.8–23.7°; damping +1.2°; seated branch +1.52° |

I would compare a simulation first on what is robust: impact time, impulse totals per frame, plate velocity and rotation, yaw. The relative pitch then tells which branch the simulation is on.

## 10. Reproducing

`sh run_all.sh` inside `code/` regenerates every table from `inputs_unchanged/` (or from a folder given as argument). It takes about 10 minutes on 9 cores and needs only the Python 3 standard library. Use a scratch copy. The quick verifier checks the recorded arithmetic and checkpoints independently of this longer sweep.
