# Relative pose and work at the gripper handoff

[Experiment index](../README.md) · Historical simulation notes · Repose035

A shared closure frame with compensated displacement and speed preserved all 1,440 impact calls, kept the active gap exactly zero and kept the other gap positive across 3,825 call endpoints. Repeated compensated accumulation on all 64 position visits also passed. The force and crossing calculations still use binary64. This result concerns the local axial model. Ordinary single-float world readers still lose geometry.

## Coordinate contract

Let O be the common gear origin and R the binary32 sphere radius. At full closure the left jaw, plate and right jaw centres are O−2R, O and O+2R. Store signed offsets from these three known reference centres, all in the same frame. For a currently seated plate they are −d, s d and d, with s = −1 on L and +1 on R. Velocities are −v, s v and v. Across a switch the plate offset changes sign and travel is x_new−x_old, including that change of sign. This representation retains exact gearing and the plate's freedom to move between sides at the strike.

Read gaps by subtracting relative offsets. The common origin and fixed 2R terms cancel before any world pose is formed. Read spring extension as R+d and changes of spring energy as K(d_new−d_old)(2R+d_new+d_old)/2. Split both d and v into a binary32 high part and the binary32 residual of the high part. Preserve both through integration, state exchange, energy accounting and further contact work. Ordinary world positions can still be generated for display. Feeding them back into the solver discards the tested consistency.

Moving the origin to the plate while still rounding jaw centres roughly 2R away closes the loaded gap. The other gap collapses on 1,410 outputs and the midpoint of the jaws drifts by up to .233 nm. Reconstructing closure-relative offsets from world positions already rounded loses the low bits permanently. Moving the entire setup one metre from zero and rounding the three centres once produces 3,623 active overlaps. A common origin by itself is insufficient.

## Limits of pure binary32 world positions

At the original origin, jaw centres near ±2R lie on a binary32 lattice of spacing G = 2⁻³⁰ m = .931322575 nm. Exact symmetry and exact active contact then require |x| = d = kG. Distinguishing the opposite free gap requires k ≥ 1, hence a smallest positive free gap of 1.862645149 nm. The scheduled case 184 needs only .640159 nm after call one. Snapping both bodies to the first positive lattice point is already too far. Rounding to the nearest point without the positive constraint collapses 1,412 free gaps.

Even the positive lattice with a separate binary32 correction can cancel to zero. For b32 at call one, d = 8.21068×10⁻¹⁸ m. The residual rounded around the chosen positive anchor is exactly −G. The decoded gap vanishes despite the impact being assigned correctly. A split of the small displacement d itself preserves it. See examples.csv.

## Reading the same motion through different encodings

The input is the frozen resolve034/calls.csv. Each representation first reads the same endpoint sequence, independent of whether it will subsequently change the dynamics. Values below are independent maxima across 3,825 calls. A lost free gap includes touching or crossing the opposite side. Travel and momentum residuals use µN·s, work uses nJ.

| Encoding | Active overlap count | Lost free gap | Max free-gap error nm | Jaw travel | Plate travel | Energy residual |
|---|---:|---:|---:|---:|---:|---:|
| Legacy rounded joint then centre | 2605 | 0 | .6983 | 1.068 | .000396 | 2.518 |
| One rounding of each centre | 2568 | 0 | .4647 | .6706 | .000396 | 1.582 |
| Nearest paired grid | 0 | 1412 | .9294 | .6706 | 12.46 | 1.582 |
| Positive paired grid | 0 | 0 | 1.863 | 1.183 | 27.63 | 2.790 |
| Origin follows plate | 0 | 1410 | .4652 | .3717 | .000396 | .877 |
| Positive paired grid with tail | 0 | 1 | 5.55e−8 | 3.49e−8 | 7.70e−7 | 8.24e−8 |
| Relative binary32 | 0 | 0 | 2.84e−5 | 1.78e−5 | .000396 | .000755 |
| Relative high and low | 0 | 0 | 8.48e−13 | 6.26e−13 | 1.08e−11 | 1.78e−11 |

For the 30 original scheduled inputs, 18 legacy readings overlap at the end of call one, hence also at entry to call two. Twelve overlap at the end of call two. All three counts are zero with relative high and low coordinates. Maximum relative plate-travel residuals are 2.56e−13 and 7.61e−13 µN·s for calls one and two respectively. The maximum corresponding stored speed errors are 1.52e−15 and 8.68e−16 mm/s. The legacy reading's implied mean speed error reaches .02014 mm/s even though the stored exit speed differs by less than .00000012 mm/s across all groups.

## Work and travel checks

Compare m(Δd/H−v₀) with W_L+W_R+W_drive, and M(Δx/H−u₀) with W_L−W_R. The implied speed error is the absolute travel residual divided by the appropriate mass. It compares average velocity with the impulse history. Instantaneous endpoint velocity is scored separately. Body momentum uses J instead of W.

Each sustained support impulse is −M Δv. Its exact work on the geared pair is J_support(v_start+v_end)/2, with equal and opposite work on the plate. We split any strike call into the two sustained legs and the instantaneous collision. The arriving velocity follows from the recorded plastic impulse and masses. Impact work on each body uses its own average of pre- and post-impact velocity times the signed impulse. The two body work residuals include spring, damping, kinetic change and contact transfer. For relative high and low they stay below 1.70e−11 nJ even though absolute sustained transfer reaches 305.8 nJ. Legacy jaw work misses by up to 2.518 nJ. A separate driftWork_nJ column measures the apparent work of a linear gap drift over each loaded leg using its mean support force. This is a diagnostic assumption about interpolation. It is zero for compatible relative coordinates.

## Feeding stored values back into motion

The frozen replay reproduces all original displacements, speeds and faces exactly. The following tests feed values back either after each call or on every position visit. The latter recompute the two-stage Gauss increments and locate the strike afresh. No supplied hit time determines a branch. The original supported-phase conditions remain in place. A collapsed nonpositive support coordinate in the repeated update declines the trial.

| Feedback | Correct | Early | Late | Declined |
|---|---:|---:|---:|---:|
| Single binary32 d and v each call | 1419 | 9 | 12 | 0 |
| Relative high and low each call | 1440 | 0 | 0 | 0 |
| Single binary32 state and increments each visit | 1152 | 132 | 154 | 2 |
| Compensated state, single binary32 increments | 1434 | 2 | 3 | 1 |
| Compensated state and increments each visit | 1440 | 0 | 0 | 0 |

The last row splits each position and velocity increment into two binary32 components. TwoSum accumulates the high components and renormalizes the rounded error plus both low components. It recombines the pair for the next binary64 force and crossing calculation. Maximum feedback differences from the original motion are 1.61e−11 nm in position and 1.49e−13 mm/s in endpoint speed. Comparing the entire recomputed trajectory with the frozen impulse and work ledger gives at most 1.22e−10 µN·s travel residual, 9.53e−11 µN·s momentum residual and 2.04e−10 nJ individual body work residual.

This supports a compensated local pose interface on this isolated geared system. Additional constraints must consume the same frame and compatible high and low values. Rotations, moving frames, independent external contacts, actual native body storage and GPU arithmetic are outside the evidence.

## Included tables

The original analysis also used `calls.csv`. That table is omitted from this selection.

[encoding.csv](encoding.csv) · [examples.csv](examples.csv) · [repeat.csv](repeat.csv) · [worst.csv](worst.csv)

Assisted by Codex
