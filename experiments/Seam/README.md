# A boundary between impacts restores opening

[Experiment index](../README.md) · Historical simulation notes · Seam

With the same 64 position visits and eight requested velocity passes, ending one scene call halfway through the first 62.5 µs recovered the release on CPU and RTX. Both left impulse and opening speed moved closer to the reference for every motor placement and for the unpowered pair. Splitting before either hit or well after the second left the passive jaw moving the wrong way.

| Unpowered case | Left impulse µN s | Left opening mm/s |
|---|---:|---:|
| Ideal | 397.500 | +2.500 |
| CPU unsplit | 253.203 | −0.220 |
| CPU split at 32 | 403.910 | +2.621 |
| RTX unsplit | 253.567 | −0.214 |
| RTX split at 32 | 397.303 | +2.496 |

In the passive reference the two hits occur at ticks 16 and 48. Cuts 24, 32, 40, 44, 45, 46 and 47 improved both first-endpoint measurements in all eight configurations, including the driven cases. At cut 32 only two of eight still improved both cumulative impulse and instantaneous opening speed by 187.5 µs. The boundary also refreshes geometry, iterations and drive state. Only 44 of 88 per-face CPU prefixes matched all sampled quantities exactly. A split is a diagnostic here.

The engine launch passed all 72 manifest entries, 32 unchanged endpoints and 3,456 unchanged CPU packets. All 20,736 local CPU contact updates reproduced exactly and no first piece had extra velocity visits. GPU visits are unobserved.

## Why storing a push still leaves an error

An independent Mac model reproduced the four unsplit CPU histories to within 0.00081 µN s per local accumulator update. Freezing whatever is currently applied can invent a release. In a passive 53 g example both sides should stop, yet the frozen estimate produced 37 nm of opening at 0.911 mm/s. Net kinetic energy still decreased.

A second experiment supplied the model with the physical first impact impulse in 162 passive two-impact cases. **Even given that answer, 60 still missed the exit speed by more than 0.01 mm/s.** A tiny remaining gap can let the second jaw keep closing after impact. At the tested tick length, 1 nm permits 1.024 mm/s of closing speed.

I then changed only the second face's velocity-pass target to zero, leaving every position visit intact. Peak relative speed error fell from 0.820 to 0.00137 mm/s and peak impulse error from 41.67 to 0.070 µN s. All 162 passed the speed screen with nonnegative impulses and no net energy gain. The maximum gap error remained 3.273 nm. This is a conditional result with known impact history. It does not tell a general solver when the second face has truly hit. Applying that rule to a merely predicted contact could start pressure early.

## Included tables

[baseline.csv](baseline.csv) · [prefix.csv](prefix.csv) · [residual.csv](residual.csv) · [seams.csv](seams.csv)

Assisted by Codex
