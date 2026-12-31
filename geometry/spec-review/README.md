# Checking contacts against the geometry

Assisted by Codex

**The proposed check catches the two original false contacts in the archived GPU traces.** The crucial loaded contact still lacks the internal data to test it. Start with an observer that leaves every contact unchanged. No new GPU build or simulation was run for this review.

## What the recordings already show

For a truly separated pair the proposal requires each valid clipped separation to be at least the true closest distance. As a first check, subtract the minimum reported clip separation from the positive witness distance in two archived GPU traces. A positive result is the size of the disagreement. The sign reversal is large enough here to see without choosing a tolerance.

| GPU trace | Prior points | Query distance | Minimum clipped separation | Disagreement |
|---|---:|---:|---:|---:|
| Original 10 mm, frame 135 | 0 | +0.991424 mm | −10.991426 mm | **11.982851 mm** |
| 9.999999 mm, frame 140 | 4 | +0.419544 mm | −10.419545 mm | **10.839089 mm** |

Both traces show four clipped points. A check restricted to a one-point history can miss the delayed failure. These two records establish that the reported depth contradicts a positive witness gap. The trace does not contain every input to the proposed eligibility test.

The same analysis checked the positive-distance part on the two fixed-pose **host** replays. Each mode had 97 nondegenerate positive seeds with a stock output, selected from 220 evaluations. Some starting poses already reflect earlier bad motion.

| Floating-point contraction | Largest small positive miss | Smallest large miss | Large misses |
|---|---:|---:|---:|
| Off | 0.00493 µm | 11.059 mm | 11 |
| Fast | 0.00830 µm | 12.256 mm | 3 |

There were **zero misses between 1 µm and 1 mm** in this filtered comparison. The two modes use the same inputs. The counts differ and the empty band cannot set a production margin. This compares query seeds with final manifold minima from the host adapter. It omits degenerate and nonpositive seeds, has no live cache, and does not reproduce the full per-point GPU test. The negative-offset impact is among the large discrepancies in both modes. A matching stock trajectory can still be wrong.

## Why the loaded step needs a different check

At frame 250 the reconstructed overlap is about 0.457 µm on the left and 0.546 µm on the right. The reported −9,999.55 µm lies within the alternative left-face projection interval, −9,999.556 to −9,999.543 µm. That numerical match suggests a bad face. It does not determine the actual normal, query depth, clipping reference, cached points or code path. The five reported points are an aggregate. How many of those points were newly clipped in one manifold remains unknown.

The exact stock original has already left the jaws by 250. The observer therefore needs the two stock centre-of-mass variants that hold until loading, their unforced controls, and a separately identified capture of the PLANAR046 failing hold. A comparison of stock and candidate from the same saved state would require the joint velocities and internal cache as well as the printed transforms. See [stock evidence](../stockwake/README.md) and [entry geometry](../onset/README.md).

## Conditions for the inequality

Use a common coordinate system. Let A be incident and B the reference, swapping the roles if required. Let n point from A toward B as in the distance query. Let m be the reference normal oriented from A toward B, opposite B's outward face normal. Write c = n·m and use the incident point x before projection. If the witness on B lies on that plane, the signed separation is s = m·(wB − x). If wA supports A along n, then n·(wB − x) ≥ d where d = n·(wB − wA). Split m into its normal and transverse components. With c ≥ 0 and r the transverse length of wB − x, this gives

**s ≥ c d − r ‖n × m‖** for unit n and m.

Keep the signed alignment before taking any absolute value. A reversed face is important evidence. The multiplication of a lower bound by c requires c ≥ 0. Capture the reference-plane offset and the support residual separately. A legitimate oblique feature can place the witness off the chosen plane. A rounded or approximate witness pair can also overestimate the true distance. Neither should silently authorize replacing a manifold.

For a second consistency check, project both actual vertex sets onto n. Let g be the minimum B projection minus the maximum A projection. For a proposed pair of surface anchors x in A and y in B, n·(y − x) ≥ g by construction. If y − x = s m, this becomes s c ≥ g. This audit needs anchors on the two finite surfaces and a separate orientation check. It is independent of the closest-point estimate. Keep it diagnostic.

## Amendments to the proposed observer

1. Distinguish newly clipped, retained, reduced and averaged points. Record the pair, side, witness, signed alignment, reference plane, normal, both anchors and separations before solver input. A skipped path is an unknown result. A missing trigger alone cannot locate the error upstream.
2. Use the actual tilted fixtures. The two Y starts first cross −5 mm on frame 140. The two Z starts cross on 137. All four are failed controls. Requiring no trigger on all 13 stock-identical histories would preserve those failures and conflict with the proposed positive tests.
3. Include the supplied neighbours, delayed case, both yaw cases and all moving impacts. Check correct contacts as well as errors. Require identical original simulation channels with diagnostics collected separately. If tracing changes motion, record that result and withhold attribution.
4. Measure misses on held-out rotations, edges, scales and cache states before choosing any margin. Validate both surface anchors and moment arms after any proposed repair. A stale manifold may already contain the offending point. A single witness can apply torque through an offset lever arm, but cannot reproduce every multi-point pressure distribution.

## Reproduce this review

Run `python3 -B spec-review/check.py` from the geometry directory. It reads the [fixed-pose tables](../host-replay/expected/), [trace excerpts](../host-replay/inputs/traces.txt), [entry reconstruction](../onset/witness.csv) and [load measurements](../loaded.csv). It checks digests for the trace, both archived host comparisons and the entry reconstruction, recomputes the [trace disagreements](trace-misses.csv) and [filtered evaluations](fixed-poses.csv), and verifies the frame numbers in the tilted cases. The proposed observer is a diagnostic design. No observer was deployed at frame 250.
