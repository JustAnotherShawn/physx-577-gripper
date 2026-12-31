# The force shortfall shows up at the motor

[Experiment index](../README.md) · Historical simulation notes · Bracket

At the same grip, a one-step motor limit of **1.84 N changed nothing** with contact last. At **1.82 N** the total normal impulse fell by 29.53 µN·s. That puts the effective threshold around the 1.827 N predicted from the solver order. Under the default order even 1.90 N affected the result.

We changed only joint 7's maximum force for step 270. The motor was restored to 100 N before step 271. Both 100 N controls went through the same setter and reproduced the earlier runs. The host checked the force units and disabled performance envelope. All eight predictions about the effect of the limit passed.

| Order | Limit, N | Drop in combined impulse, µN·s | Estimated motor effort, N | Last step with difference above 5 µN·s |
|---|---:|---:|---:|---:|
| Default | 100 | 0 | 1.97439 | — |
| Default | 1.90 | 299.21 | 1.90001 | 271 |
| Default | 1.70 | 1103.47 | 1.70001 | 271 |
| Contact last | 100 | 0 | 1.82735 | — |
| Contact last | 1.90 | 0 | 1.82735 | — |
| Contact last | 1.84 | 0 | 1.82735 | — |
| Contact last | 1.82 | 29.53 | 1.82000 | 270 |
| Contact last | 1.70 | 510.05 | 1.70000 | 272 |

For inactive limits all 500 logged steps matched their control across the motion, contact and force channels, apart from the deliberately changed limit. All eight runs kept contact points on both sides throughout the 50 loaded steps, released and gained the expected 0.016129 m/s under a second load in free motion. After the active 1.70 N limit the default-order opening was still 0.79 µm wider than its control at the end of the hold.

## Independent check on the size of the effort

The coupling applies the same impulse to both joint coordinates. Subtracting their momentum equations cancels it. For equal finger mass m, we estimated the positive closing effort from

(sum of normal impulse magnitudes − m × change in (q̇7 − q̇8)) / 0.004 s

This assumes axial contact, negligible axial friction, and no other active limit. All four active cases agree with their set limits within 0.00001 N. The estimate uses reported contact impulses, so it shares measurement uncertainty with the original force observation. The independent evidence is the switch between unchanged and altered motion when we change the motor limit. We have no direct trace of motor impulse inside a pass.

This supports a motor contribution to the pressure error in this aligned test. It leaves the original overlap and impact problems open.

## Included tables

[comparison.csv](comparison.csv) · [recovery.csv](recovery.csv)

Assisted by Codex
