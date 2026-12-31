# The launch is gone in these runs, but a flat plate leaves with more spin

[Experiment index](../README.md) · Historical simulation notes · Grip-V5

The two retained native executables each ran with the original GPU module and with ROT V5. Switching the GPU library prevented all six launches. The six CPU histories matched the earlier runs exactly. With ROT V5 each of the six GPU trials reached contact at call 144 for flat or 137 for the tilted starts. Every reported normal points toward the correct jaw. Both hosts held the 0.1 N load, released after call 309 and reproduced the free pulse within 2×10⁻⁸ m/s.

This comparison uses ROT V5, which includes both the contact change and a small-angle integration change. It does not separate their effects.

## Effect of the sleep changes on the GPU

With ROT V5 the two host traces first differ in the plate pose on call 212 when the assembly sleeps. The original core rolls back the plate one step. The other retains its solved pose and also synchronizes velocities at actual sleep. Both return to motion under the load at 250.

| Start | Overlap at rest, µm, original → combined | Pitch rate before opening, µrad/s, original → combined | Final pitch, degrees, original → combined |
|---|---:|---:|---:|
| Flat | 0.615 → 0.640 | +5.79 → +227.25 | +0.000019 → +0.004376 |
| +0.25° | 0.580 → 0.601 | −76.58 → −16.30 | −0.001724 → +0.000014 |
| −0.25° | 0.632 → 0.733 | +9.28 → −0.29 | +0.000024 → +0.000024 |

The flat case already has 227.25 µrad/s at the end of call 309. The first open call ends at 227.12 µrad/s with zero reported contact impulse. Nearly all the final pitch accumulates after the last impulse, before the plate sleeps again at 399. The release command itself cannot explain the earlier spin. Rest overlap is slightly higher on all three GPU starts. A greater residual angle in one trial cannot tell us whether the alternate motion is physically better. An independent reference with the assembly kept awake through the loaded hold would help.

Mean summed normal force over the 200 ms hold was 1.99955 to 1.99960 N. Mechanical change less load work ranged from +0.0026 to +0.0972 µJ across those GPU holds. These small positive residuals deserve investigation. The spring ledger and geometric overlap alone do not quantify elastic contact energy.

## Boundaries of this evidence

Initial plate, finger and joint capture lines match the three original imported DOCK scenes exactly. The first difference in the measured GPU plate state relative to the importer occurs at call 145 flat and 137 tilted. The first joint differences are at 145, 138 and 139. The native reconstruction isolates the host change. It cannot establish identical behavior in the importer.

## Included tables

[comparison.csv](comparison.csv) · [scores.csv](scores.csv)

Assisted by Codex
