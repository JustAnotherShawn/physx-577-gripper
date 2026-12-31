# Removing the early push exposes the next error

[Experiment index](../README.md) · Historical simulation notes · Birth-Endpoint

**Delaying the first right impulse fixed its timing to within one step in all 32 RTX approaches. Every one penetrated farther during the impact step.** The right jaw and plate should meet 15.625 µs into step 5. ENDPOINT prevents a velocity pass from starting a new pressure on an unloaded row with positive initial and adjusted clearance, zero target and no restitution term. Step 4 ended with the same positions as V5, now with the correct incoming velocities. Step 5 then left between 87.70 and 456.45 nm more overlap than V5.

| RTX result | V5 | ENDPOINT |
|---|---:|---:|
| Early right pushes in step 4 | 32/32 | 0/32 |
| Maximum overlap after step 5 | 224.15 nm | 458.19 nm |
| Maximum overlap after step 7 | 163.14 nm | 268.97 nm |
| Wrong left opening at step 7, 10 nm threshold | 2/32 | 4/32 |
| Mean absolute final plate speed error | 0.1312 mm/s | 0.1443 mm/s |
| Mean absolute final right impulse error | 7.576 µN·s | 18.046 µN·s |
| Largest single-step increase in kinetic energy | 0.01270 µJ | 0.05445 µJ |

The worst final plate speed error fell from 1.522 to 0.779 mm/s, but 26 of 32 individual errors increased. All 32 final right impulse errors increased. The largest per-step momentum discrepancy across both builds stayed below 0.002 µN·s on the plate and 0.00017 µN·s on the geared sliders. The timing diagnostic still misses a real boundary contact in a separate test. It is unsuitable as a repair.

## Why the overlap grows

The position pass solves a contact against a single jaw, then the gear shares the jaw's speed change with the other finger. The plate has already received its whole change. In a frictionless first-pass model with nominal entry speed c = 10 mm/s, jaw mass b = 26.5 g, and plate mass M, the right jaw must remove 1.5c of relative approach to close a quarter-step gap over a whole step. The impulse is J = 1.5c / (1/b + 1/M). When the left row went first it had no closing speed. When it goes second it sees the plate slow, giving I = (J/M) / (1/b + 1/M). Reconciling jaw speeds gives v = −c + (I+J)/(2b) and u = c + (I−J)/M. The new right gap is h(0.5c + v − u), before the velocity passes can revise pressures.

For 1.24 kg, original order, 300 µm margin and eight velocity passes, the left-first model predicts 458.94 nm penetration. The RTX result was 458.19 nm, versus 1.74 nm with V5. The final velocity revisions cannot alter that step's written pose. Using left first except for reversed creation at the large margin, this model reproduces both gaps and plate position across all 32 ENDPOINT histories within 0.843 nm. The opposite-order model misses by at least 9.77 nm in one of those coordinates per case. This is an explanation fitted after seeing endpoints. GPU visits remain unobserved. Both libraries show reversal sensitivity in eight of eight large-offset pairs and none at the small offset.

## Included tables

[compare_pairs.csv](compare_pairs.csv) · [position.csv](position.csv)

Assisted by Codex
