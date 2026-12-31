# The jaw offset follows the motor

[Experiment index](../README.md) · Historical simulation notes · Distribution

We moved the same drive to the opposite finger, then shared it equally between both fingers. In the ideal mechanism these arrangements deliver the same effort because the coupling forces the fingers to move together. The GPU reproduced all eight predictions for the four new arrangements. The two original controls matched their earlier histories.

| Order | Drive location | Joint offset, µm | Normal sum, N | Opening lost per call, µm |
|---|---|---:|---:|---:|
| Default | Left | −1.166 | 1.974 | 0.981 |
| Default | Right | +1.167 | 1.974 | 0.982 |
| Default | Shared | 0.000 | 1.974 | 0.989 |
| Contact last | Left | −1.079 | 1.827 | −0.00002 |
| Contact last | Right | +1.077 | 1.827 | −0.00014 |
| Contact last | Shared | −0.002 | 1.827 | 0.032 |

The joint offset is q7 + q8. Sharing the drive almost eliminated it while leaving the pressure error. On the default order, the plate centre still averaged 2.20 µm to the left of the jaw midpoint with shared drive. All six cases released and the free plate gained 0.016129 m/s under load.

## A push while both sides are still clear

With the shared drive, the first nonzero impulse moved from frame 144 to 143 in both orders. Reconstructing the box poses after 143 gives **0.818 µm clearance on each side**. The combined impulse was **0.622 mN·s**. The simple centred spring model predicts touch about 32 µs into the next frame.

We replayed 64 implicit drive updates from the measured entry state with contact omitted. The remaining gap was 0.8176 µm. The closing speed would have been 25.087 mm/s. Instead it was 13.347 mm/s. Multiplying the difference by the two finger masses gives 0.622233 mN·s, matching the reported impulse. This supports a speed correction after the poses have advanced. A direct trace would be needed to identify the precise solver visit.

With default order the shared-drive impulses over both frames add up to 9.254 mN·s, close to the centred prediction of 9.265 mN·s. A total over both frames hides the early push. The approach already differs between the original and shared drives, so the change in timing alone cannot establish a physical fix.

## Included tables

[comparison.csv](comparison.csv) · [onset.csv](onset.csv)

Assisted by Codex
