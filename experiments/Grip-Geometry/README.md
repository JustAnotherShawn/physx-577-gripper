# Separating the wrong face from the remaining tilt

[Experiment index](../README.md) · Historical simulation notes · Grip-Geometry

**The V5 contact changes alone prevented the launch in all six native GPU runs.** The rotation change had a different effect. Adding it to V5 reduced overlap at rest in every tilted case. On one flat trial it also left substantially more spin before release. Neither package has passed the full regression programme.

Each of two retained native hosts ran the same three starts with the original GPU module, geometry-only V5 and V5 plus ROT. All six CPU histories from each replacement module reproduced their stock controls exactly. One trial per combination gives six comparisons, with shared approach histories across the two hosts. The reported contact directions and motion show the change before any difference due to the host's sleep handling.

## What stopped the launch

On the original GPU, contact with the far side of the plate occurred on calls 135, 140 and 143 for flat, positive and negative quarter-degree starts respectively. The first of these had 0.991 mm of left clearance and 10.991 mm of reported penetration. Each wrong-side event added over 1.85 J to the measured mechanical ledger in one call.

Geometry-only V5 produced no reversed reports. First positive impulses came at 144 flat and 137 for both tilts. The tilted approaches still transferred energy, peaking at 110.91 and 111.07 µJ of plate kinetic energy before the applied load, about 2.1% above ROT V5. The largest single-call gain in the pre-load mechanical ledger was 0.5072 µJ or less. Small positive residuals remain. This ledger cannot account for unmeasured energy stored in the contact.

V5 modifies plane selection, witness retention and contact reconstruction together within cudaGJKEPA.cu. The test isolates this file as a group. It does not identify which line is sufficient or guarantee the physically correct manifold in other geometries. The checked module had been staged in AXIAL577. AXIAL577B recorded its live load. Both return manifests here verify the GPU actually loaded and each exact executable.

## What the rotation change affected

In the table each pair reads geometry-only V5 → V5 with ROT. Overlap is the larger penetration inferred from the two oriented end-state gaps at 249. Rate is the signed pitch rate at 309, immediately before opening. The syncpose host retains the solved pose at sleep and synchronizes velocities at actual sleep.

| Host | Start | Rest overlap, µm | Pitch rate, µrad/s |
|---|---|---:|---:|
| Original | Flat | 0.541 → 0.615 | −8.20 → +5.79 |
| Original | +0.25° | 4.039 → 0.580 | −10.44 → −76.58 |
| Original | −0.25° | 3.835 → 0.632 | +17.84 → +9.28 |
| Syncpose | Flat | 0.539 → 0.640 | −3.93 → +227.25 |
| Syncpose | +0.25° | 2.592 → 0.601 | +17.33 → −16.30 |
| Syncpose | −0.25° | 2.777 → 0.733 | −1.93 → −0.29 |

All four tilted geometry-only runs failed the ±2 µm gap screen over 249–309. Both flat runs and all six ROT V5 runs passed it. The hosts first disagree on the plate state at 212 for each replacement module. A smaller reported angle after opening is ambiguous because the original small-angle arithmetic can discard real rotation.

## What held

With geometry-only V5 both pads supported the plate on all 60 calls from 250 through 309. Peak vertical excursion was below 1.49 µm. The inferred opposition was 19.989–20.002 mN·s against 20 mN·s from the 0.1 N load. Each last positive support occurred at 309. The free pulse produced no contacts and the velocity increment was within 4.3 × 10⁻⁹ m/s of the expected 0.02/1.24. Endpoints cannot exclude larger excursions inside a call.

These are matched native fixtures. The initial captures agree with the imported scenes, but prior replay showed later divergence.

## Included tables

[comparison.csv](comparison.csv) · [scores.csv](scores.csv)

Assisted by Codex
