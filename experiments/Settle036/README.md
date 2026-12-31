# Bounded continuation to double support

[Experiment index](../README.md) · Historical simulation notes · Settle036

All 4,605 existing Return035 rows reproduce exactly in the original columns. We extended the 195 first-deadline cases with 106 g plates through calls four and five. Every fourth call has an accumulation of alternating strikes between 15.20955 and 31.13596 µs into the call. A two-sided compressive reaction then balances the closing drive. Call five remains stationary with a nonzero support impulse of 62.50000157 µN·s per face for the binary32 setup.

The event list contains only the first explicitly resolved impacts. The interval of unresolved alternating motion still contributes both load and dissipation. The solver encloses the time of accumulation instead of assigning a fictitious last strike. It uses five explicit strikes by default in call four. The maximum interval width is 29.98 ps. The remaining moving-phase impulse across both contacts is at most .375835 µN·s, of which at most .093960 µN·s is due to impacts. The largest possible remaining excursion of the opening coordinate is .00003124 nm.

## Worked case b0

Call four starts on R. Its fifth explicit strike occurs at 15.14619603 µs, then L begins a fresh opening leg. The unresolved moving impulse lies between .0703996 and .0704024 µN·s on L and between .0422389 and .0422417 µN·s on R. These totals include .0281593 to .0281612 µN·s of residual impacts across the two sides. Static support begins in [15.20955548, 15.20955819] µs. Each face receives an additional 47.2904437 to 47.2904465 µN·s from static support. The complete call gives 57.5615272 and 64.1454597 µN·s including its earlier motion.

## Bounds after the last explicit projection

The model is rigid, axial, perfectly geared and plastic, without other loads. The combined jaw mass is m. The plate has M > m and B = m + M. At time t in a call of length H, let T = H−t, d = q−R = 0, opening speed a > 0, plate speed u = ±a and F = KR. D is viscous damping. All bounds below are evaluated by exact rational arithmetic on the local numerical state. Endpoint conversion to binary64 rounds outwards.

Mechanical energy bounds the speed by a until the next strike. Plastic projection reduces each successive starting speed by at least the contraction factor ρ = (M−m)/B in the sense that a_next ≤ ρ a. Require A = (F−Da)/B > 0. Excursion is at most a²/(2A). The maximum inward acceleration is C = (F + K a²/(2A) + Da)/B. Force and speed caps must remain inactive. Each flight duration lies between twice its starting speed divided by C and twice that speed divided by A.

Damping in one flight removes at most 2Da³/A. Therefore the next outgoing speed is at least λ a, with λ = ρ max(0, 1−4Da/(BA)). This conservative bound follows from √(1−x) ≥ 1−x on [0,1]. Summing geometric series encloses the remaining transient time τ between 2a/[C(1−λ)] and 2a/[A(1−ρ)]. Only an upper bound strictly below T permits completion. Otherwise the solver keeps resolving the motion or refuses the call if its event cap is exhausted.

For Z = ∫ d ds, integrating the first lower parabola and all upper parabolas gives

Displacement starts and ends at zero. The total closing motor impulse magnitude is U = FT + KZ. Its remaining-time weighted counterpart is V = FT²/(2H) + KY + DZ/H by integration by parts. The damped motion contributes zero net motor impulse from velocity, but generally nonzero weighted impulse.

The two momentum equations and two travel equations now determine the contact totals. With sign σ = +1 for L and −1 for R,

The static contribution per face is F(T−τ)/2 and its weighted impulse F(T−τ)²/(4H). Subtract these intervals to bound the remaining moving load by face. During motion alone let U_m and V_m be the motor magnitudes with the static motor removed. The accumulated impact impulse is m(U_m/B−a). Its weighted value is m(V_m/B−aT/H). This follows by integrating the opening acceleration and the jumps in velocity, using the combined mass on sustained legs and the geared jaw mass for instantaneous jumps.

The remaining kinetic energy Ba²/2 is completely dissipated. Viscous loss is bounded below by Da³/(3C) from the first ascent and above by min(Ba²/2, 2Da³/[A(1−ρ³)]). The complement is the plastic loss. Spring work over the unresolved part is zero. The interval midpoints are representative estimates. The endpoints describe separate ranges, not a set of independently selectable realizations.

## Checks and limitations

The independent tailref036 comparison verifies the conditional intervals from the computed transition onward. The intervals exclude errors in the preceding floating-point solver. Comparing the complete trajectories with the independent continuous solution requires allowing earlier numerical differences of approximately 1.15×10⁻¹² µN·s on L and 6.23×10⁻¹³ µN·s on R. The fourth-call midpoint estimates have maximum internal momentum and weighted-travel residuals below 5.5×10⁻¹⁴ µN·s and energy residual below 2.1×10⁻¹⁸ µJ.

Across 975 checks with 1, 3, 5, 7 and 9 explicitly resolved strikes, completion intervals nest. With one strike the widest interval is 197.26 ns, falling to 0.00457 ps after nine. The earlier finite strikes survive even when the branch is enabled after a single event. Event limits 0, 1 and 4 refuse the default five-event computation on every fourth call. Failed attempts leave the supplied state unchanged. Tests also reject unsupported mass regimes, invalid static states and nonpositive opening speeds. Insufficient time or force bounds disable the shortcut.

This model has no native engine integration. Face 2 is a special resting state with d = v = 0 under the unchanged closing drive. A changed drive, new force, friction, rotation or loss of gearing would require a fresh active-set decision.

In the original calculation, calls.csv contains all 4,995 calls and extended.csv isolates the 390 new rows. Field suffixes _lo and _hi are conditional intervals for the whole call. The tail_ prefix denotes the remainder starting at tail_s, including static support where applicable. transient.csv isolates only the moving remainder. Time is in seconds, loads in µN·s, energy in µJ, area in metre-seconds and peak excursion in nm. cutoff.csv, sensitivity.csv and rejections.csv record the controls.

## Included tables

The original analysis also used `calls.csv`, `extended.csv`, `sensitivity.csv`. Those tables are omitted from this selection.

[clean-tail-si.csv](clean-tail-si.csv) · [clean.csv](clean.csv) · [comparison.csv](comparison.csv) · [conditional.csv](conditional.csv) · [cutoff.csv](cutoff.csv) · [rejections.csv](rejections.csv) · [transient.csv](transient.csv)

Assisted by Codex
