# Corner045 · Why the 60 ms overlap peak changes

Assisted by Codex

The extra three points printed at frame 111 in V5 are separated, unloaded companions to the active plate corner through the detailed reporting window. The four-point displacement threshold allows the original contact normal to age longer. A geometric replay explains the additional 1.875 µm of overlap at 60 ms almost entirely by motion across the face combined with its rotation. The shorter window ends after control has refreshed once and before V5 refreshes.

| Trajectory | Contact reports by frame, inclusive | Worst overlap by 60 ms | Worst overlap by 125 ms | Final kinetic energy |
|---|---|---:|---:|---:|
| control, 0511, 063, 064 | 1 through 168, 4 through 496, then 1 | 1.662 µm @239 | 7.497 µm @362 | 2.74338 µJ |
| v3, v4, v5 | 1 through 110, then 4 | 3.537 µm @239 | 7.730 µm @494 | 2.74269 µJ |

Each row combines byte-identical whole logs. The underlying experiment is one moving, frictional, zero-restitution convex-box corner configuration at 250 µs. All 500 calls report count and minimum separation. All points have printed vectors through 260 inclusive, followed by no per-point rows. Counts are public observations and need not equal internal manifold occupancy.

## Independent checks

Frame f uses pose f−1 at entry. Pose −1 is the launch. Both report first motion of the plate on 118, ending at 29.750 ms, near an initial linear sweep intersection of 29.7631 ms. Entry gap is +3.975 µm, followed by 0.066 µm overlap at exit. The main tip impulses ‖mΔv‖ are 195.832 and 195.318 µN·s. Projections on the printed normal are 175.157 and 174.698 µN·s. The total includes tangential response. Rounded printed impulses can be zero while velocity changes.

Using entry poses, set r = Rplateᵀ(xtip − xplate), the translation of T1⁻¹T0. Frame 111 is a common normal change before the first impulse. Start there and compare maxᵢ |rᵢ − rᵢ,base| strictly against the PCM margin times the ratio for the base contact count. The 5 mm plate half-thickness sets the margin at 1.25 mm. Ratios 1/8 and 3/8 give 156.25 and 468.75 µm. Both trajectories would cross the small and large thresholds from 111 at 169 and 298 respectively. The replay updates the base only on a predicted trigger. The quaternion-dot and half-angle times bounding-radius tests do not trigger earlier.

| Family, frame | Base | Threshold µm | Previous → current displacement µm | Old witness → entry SAT → exit SAT, µm | Net tip µN·s |
|---|---:|---:|---:|---:|---:|
| control 169 | 111 | 156.25 | 154.674 → 157.133 | −0.760 → −1.273 → −0.764 | 0.430 |
| control 363 | 169 | 468.75 | 468.627 → 471.056 | −0.727 → −7.497 → −0.894 | 0.418 |
| control 497 | 363 | 468.75 | 316.769 → 319.168 | −0.798 → −4.087 → −0.876 | 2.462 |
| V5 298 | 111 | 468.75 | 468.567 → 470.996 | −0.733 → −6.707 → −0.865 | 1.542 |
| V5 495 | 298 | 468.75 | 468.567 → 470.966 | −0.734 → −7.730 → −0.889 | 1.751 |

All four threshold crossings coincide with an impulse outlier and a separation jump. After 119 all other net impulses except control 497 stay below 0.00589 µN·s. The flag at 0.02 µN·s simply separates the observed groups. Control 497 changes from four points to one well before its deadline. The source also checks point loss. Which internal trigger fired remains unobserved. The clock stays on the previous base even for 498–499 so its failure is visible. This is a conditional prediction using measured entry motion, not a free simulation.

## What the cached normal misses

Project the +++ plate corner orthogonally onto the tip's negative Y face at the base. Carry that tip material point forward. Let d be its vector from the corner in plate coordinates, n₀ the base tip +Y normal and n the current tip +Y normal in that frame. A separate 15-axis separating-axis test (SAT) on the cooked boxes identifies tip Y throughout this interval. Thus the current signed gap is n·d. The old prediction g = n₀·d misses exactly

    n·d − g = n·(d − g n₀) + g (n·n₀ − 1).

The first term combines lateral travel and tilt. The second is the change in projection of the old axial gap. At the 60 ms pose (entry 240) the control terms are −0.91335 and +0.000007 µm, versus V5 −2.77955 and +0.000019 µm. Their old gaps are −0.74876 and −0.75728 µm. On V5 entry 298 the lateral displacement is 568.817 µm and the tilt 10.593 mrad. This adds −5.974 µm to the old gap. STATE changes from −0.72 to −6.72 µm while count remains four. Before the unexplained control event, excluding predicted refresh calls, the inferred old gap reproduces every minimum separation from 111 within 0.029 µm.

At V5 298 tip speed falls from 12.5201 to 12.4621 mm/s while spin increases from 0.26356 to 0.26555 rad/s. Tip translation loses 19.2 nJ, tip rotation gains 9.1 nJ, and total kinetic energy falls by 8.84 nJ. Energy never increases in either logged history. Each step's linear momentum residual ‖m₁Δv₁ + m₂Δv₂‖ stays under 0.00054 µN·s. Angular damping is active. Angular velocities and reported orientation can evolve differently, so use the poses for geometry and inertia-frame spin for kinetic energy. The data establish neither a unique contact force split nor a validated change to the solver.

## Reproduce offline

Run `python3 -B audit.py` with standard Python 3.11 or later. The script verifies the eleven input files against the pinned manifest before importing the archived analysis. It recomputes the seven archived impact rows, compares SAT against the archived geometry, and writes `summary.csv`, `events.csv` and `frames.csv`. The first table maps all tags to the two full histories in the latter tables. Positive SAT is a separation lower bound. Negative SAT is signed overlap. Blank per-point columns after 260 indicate unavailable measurements. The current-Y impulse projection is geometric throughout. This subset has its own input manifest.

Source cross-check against the local PhysX 0.6.4 tree under `physx/source/gpunarrowphase` informed the formula. The engine files are unnecessary for replay. The double-precision pose reconstruction does not assert GPU instruction-level equivalence or direct access to retained witnesses.

* `include/cudaNpCommon.h` lines 315–384, SHA-256 `4cb337873ffde5e72d656b24c6f6ff713f577a9285511b1f60780e9527764934`
* `src/CUDA/cudaGJKEPA.cu` lines 2192–2323 on pristine stock, SHA-256 `efe48e450a0a98f1bcd034c7815d800dbfcab7ab5b63f9c9b96213a133dcfded`. The same lines are byte-identical at 2345–2476 on geometry V5, SHA-256 `8162eb0a39504f8cea49d4e8d3bfe8787e6bcbea04166401f91bfe82ebd3da15`.
