# How much of the real contact history can a centroid retain?

[Experiment index](../README.md) · Historical simulation notes · Centroid-027

For the 62.5 µs case, keeping the exact impulses and their time centroids preserves the left release. It invents a tiny positive gap and a small closing speed on the right, where both should be zero. At a longer sample time with identical inputs, it can reverse **a genuinely nonzero speed**. No comparison here depends on any simulator reading.

| Elapsed µs | True left gap nm | Centroid left gap nm | True left speed µm/s | Centroid left speed µm/s |
|---:|---:|---:|---:|---:|
| 62.5 | 48.3985 | 48.5736 | 2465.410 | 2465.147 |
| 125 | 164.1200 | 166.8524 | 1242.483 | 1238.372 |
| 190 | 204.3637 | 216.6370 | 0.858 | −17.606 |
| 500 | 9.0275 | 389.1265 | 322.164 | −249.673 |

Each row re-compresses the entire interval from the same start to its own end. Positive speed opens a gap. At 190 µs the jaw is near the peak of its excursion. At 500 µs four hits have occurred and the jaw is unequivocally opening. The compressed state has the wrong direction in both cases.

At 62.5 µs, 449.760469 µN s on the left and 253.760353 µN s on the right have respective centroids 16.595735 and 45.253925 µs, with standard deviations 4.714164 and 3.403254 µs. Placing a single kick on each side at those times shifts **both** gaps by +0.175154 nm and both rates by −0.263507 µm/s. The free evolution up to the first delayed kick has already penetrated by 12.800 nm. Even small endpoint errors cannot certify a valid path. This operation on exact impulses cannot explain a large negative gap in the short step.

## Two independent calculations

The fixture has geared mass m = 0.053 kg, plate mass M = 0.159 kg, opening q, plate position x and gaps q − 0.005 ± x. Initially q = 0.005000234375 m, x = −78.125 nm, q′ = −0.01 m/s and x′ = 0. The drive is −kq − dq′ with k = 400 N/m and d = 80 N s/m. Contacts are rigid, inelastic and frictionless.

The independent calculation uses a free opening until the left face hits. The first impulse is −mM q′/(m+M) with q′ taken immediately before impact. While one face is supporting the plate, its kinematic constraint increases the effective mass to m+M. The continuous pressure is −M q″. At the next closure the other face approaches at 2q′, so its plastic impulse is −2mM q′/(m+M). This sends the opening speed to −(M−m)q′/(M+m), positive here. The earlier face releases. This alternating solution is specific to the heavy plate, continuously positive pressure, and the sampled windows before final settling.

For one supported arc lasting b, the first three local pressure moments are M times

v_start − v_end
    q_end − q_start − b v_end
    2b q_end − 2 ∫q dt − b² v_end

Translate each triplet by the arc start using the binomial expansion. Add the point impacts separately. Coordinate and impulse differences are below 1e−36 in SI. The centroid result is also checked by evolving directly between the two kicks.

## Error signs and bounds

Let r > s be the two negative roots of mλ²+dλ+k = 0. A unit outward impulse aged z contributes to q and q′ through H and H′, with

H(z) = [exp(rz) − exp(sz)] / [m(r−s)].

A unit left or right impulse contributes to x and x′ through ±z/M and ±1/M. Therefore matching the impulse J and mean time μ on each face preserves the plate exactly. Only the common opening has an error.

For 0 ≤ z ≤ h < 2 log(s/r)/(r−s), about 7.608 ms in this fixture, H″ < 0, H‴ > 0 and H⁗ < 0. This follows directly by differentiating the exponentials. The magnitudes of H″ and H‴ attain their maxima at zero. Let S = Σ J variance(time). With Δ = centroid minus actual, Taylor expansion about each mean cancels the linear term and gives

−H″(h) S/2 ≤ Δgap ≤ −H″(0) S/2
     H‴(h) S/2 ≤ −Δspeed ≤ H‴(0) S/2.

Thus a strict positive physical gap cannot become negative in this range. A closed face can appear open. A positive speed can become negative. A negative speed cannot become positive. No assertion is made outside the curvature range.

Without variances, an upper bound for S is Σ J μ(h−μ) ≤ h² Σ J / 4, since t² ≤ ht on this interval. At 62.5 µs the coarsest bounds are 9.784 nm and 14.719 µm/s. Using the actual variances gives intervals [0.16765, 0.18419] nm for the gap increase and [0.25222, 0.27710] µm/s for the speed reduction.

## A sharper certificate with the same moments

For each face, pick an edge e = 0 or h. Put one impulse there and a second at b = μ + variance/(μ−e). Give the edge the fraction (μ−b)/(e−b) and the rest to b. The variance bound above guarantees nonnegative weights and nodes inside the interval. A zero-variance measure needs only its one atom.

These quadratures integrate every quadratic exactly. For f(t)=H(h−t), the quadratic matching f(e), f(b), f′(b) has pointwise remainder f‴(ξ)(t−e)(t−b)²/6. Here f‴ is negative. The edge at zero gives an upper bound for position and the edge at h a lower bound. For f(t)=H′(h−t), the third derivative is positive and the bounds swap. This comparison needs no assumptions on the timing of the impacts inside the interval.

At 62.5 µs the left gap falls between 48.39659 and 48.40194 nm. At 500 µs the left rate is bounded between +292.42 and +364.97 µm/s even though the single-centroid estimate is negative. At 190 µs the speed interval includes zero, so these moments alone give no certificate there. The two-node impulses are mathematical bounds and need not obey physical impact timing.

## Exact endpoint data for this linear drive

If actual contact history is available, record the differential total and first moment for x and x′. For q and q′ use the summed impulse measure on both faces to accumulate

I(λ) = ∫ exp[λ(h−t)] (dJ_left + dJ_right).

Add [I(r)−I(s)]/[m(r−s)] to the free opening and [r I(r)−s I(s)]/[m(r−s)] to the free opening rate. The code integrates each supported pressure exponential and adds each point impact at its actual time. The reconstruction errors are below 1e−48 SI on all 18 samples. These four quantities recover endpoints only. They do not determine the contact sequence, per-face loads or losses and cannot make an invalid impulse history physical.

## Included tables

[audit.csv](audit.csv) · [centroids.csv](centroids.csv) · [endpoints.csv](endpoints.csv)

Assisted by Codex
