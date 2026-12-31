# The same jaws, created in the opposite order

[Experiment index](../README.md) · Historical simulation notes · Sibling-Order

**Changing the creation order of two physically identical jaw links changed the pose in all 36 RTX cases. Every CPU endpoint stayed identical.** The 26.5 g undriven plate should stop after a plastic impact. At 64 velocity iterations it went from rest on RTX to moving backward at 1 mm/s. The initial pose, velocities, mass, drive assignment and contact geometry were unchanged. The one-line source change reverses how the two child links are constructed. The physical left joint is still the driven one.

## What changed

The plate starts moving right at 10 mm/s, carried by the closing left jaw. The two jaws each weigh 26.5 g. Both gaps start at zero. Each scene advances 62.5 µs with one position pass and either one, eight or 64 velocity passes. These examples use 64 velocity passes. Positive left gap means clearance and negative means overlap. Values that round to zero are shown as zero.

| Motor | Plate, g | Correct speed, mm/s | Original RTX | Reversed RTX | CPU both runs | RTX left gap before → after, nm |
|---|---:|---:|---:|---:|---:|---:|
| Off | 26.5 | 0 | 0 | −1.0000 | −0.9986 | −313 → +156 |
| Off | 52 | 0 | 0 | −0.0952 | −0.0952 | −7 → +275 |
| Off | 53 | 0 | 0 | 0 | 0 | 0 → +278 |
| Off | 106 | 3.3333 | 3.3333 | 3.3333 | 3.3333 | +250 → +400 |
| On | 54 | 0 | 0 | −0.2815 | −0.2784 | −207 → +43 |

The right face still overlaps the plate in all 72 new endpoints. Across the driven cases, changing creation order moves the RTX plate speed or projected jaw rate by up to 4.117 mm/s and changes an individual push by up to 88.072 µN·s. Momentum still balances to within 0.0021 µN·s on the plate. At 53 g the undriven plate speed appears correct even though one jaw is about 278 nm clear and the other is about 416 nm inside the plate.

## Where the forecast failed

We predicted a swap on both devices. Only the RTX outcome followed that prediction. CPU link indices swapped in all 3,648 packets. Every other field matched. The right contact still came first in all 912 paired visits. The stored CPU state and impulses were unchanged.

RTX has no internal trace here. The initial RTX displacements fit the left-first sequential calculation. The reversed displacements fit right-first. On the reversed fixture CPU and RTX give the same plate displacement and gaps in every tested case. Their speeds can still differ. It was selected after seeing these data. Endpoint agreement cannot prove the exact GPU implementation.

A consistent contact sort alone would reproduce one of the two paths. Both leave penetration and at least one physically incorrect trajectory. With the motor on, timing remains important because the first impact must be distinguished from the force acting over the rest of the step.

## Included tables

[arithmetic.csv](arithmetic.csv) · [compare.csv](compare.csv) · [driven.csv](driven.csv) · [errors.csv](errors.csv) · [swap.csv](swap.csv)

Assisted by Codex
