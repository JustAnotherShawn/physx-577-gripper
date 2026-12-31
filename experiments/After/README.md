# What powered the second push?

[Experiment index](../README.md) · Historical simulation notes · After

In two undriven impacts, **the prior overlap was enough to trigger another push while the gap was already opening**. Keeping the contacts active and removing that overlap from the normal calculation eliminated both extra impulses. One of those impulses had added 32.57 mJ in 4 ms.

We repeated the same 1,200 measurements on the same executable with a single GPU library change. In the diagnostic build, FLOOR, a hard contact with zero target velocity starts the solver at zero gap when it is already intersecting. Motion within the call still counts. The diagnostic also changes a friction estimate, but these spheres have zero friction. There is no motor, gravity, restitution or external load.

## What changed on the second call

Both cases use a 2.48 kg sphere, the default order, 32 position passes and a 0.1 m/s finger speed limit. The fingers remain linked. All values below were checked against the returned RTX 3090 observations.

| Measurement | Incoming +0.25 m/s | Incoming +0.50 m/s |
|---|---:|---:|
| Right overlap at start of call 2 | 237.30 µm | 635.65 µm |
| Gap opening speed at start | +0.02652 m/s | +0.07103 m/s |
| V5 impulse from the right | 0.146155 N·s | 0.309476 N·s |
| FLOOR impulse from the right | 0 | 0 |
| Object velocity at start | +0.04697 m/s | −0.04205 m/s |
| After V5 | **−0.01197 m/s** | **−0.16684 m/s** |
| After FLOOR | +0.04697 m/s | −0.04205 m/s |
| V5 kinetic energy change during call 2 | −2.697 mJ | **+32.567 mJ** |
| FLOOR kinetic energy change during call 2 | Within 0.000001 mJ of zero | Within 0.000001 mJ of zero |
| FLOOR overlap at end of call 2 | 131.24 µm | 351.54 µm |

The right point was still reported in both cases. All ten values predicted before the run met tolerance. The first case reverses direction on V5 even as it loses energy. The second gains energy on that call but remains below the original impact energy. A test for net energy gain over the full run would miss both failures.

## Why the diagnostic is insufficient

The first response stayed identical in all 120 GPU trials, including 36 reversals. FLOOR leaves the overlap to clear through subsequent motion. Across the full set, the deepest intersection remaining at the fourth call grew from 34.38 µm on V5 to **430.70 µm** on FLOOR. These maxima occurred in different trials. A repair must also stop the solver from creating the penetration during the original impact.

## Independent checks

All 55 returned files passed their manifest checks. The GPU and host matched their retained hashes. All 600 CPU observations, 120 GPU starting states and 120 first-call GPU results matched V5 at logged precision.

A separate Mac replay started each call from measured positions and velocities. It used the full inverse substep time for initially separated contacts and a smaller coefficient for contacts starting at or inside the surface. Across both builds, left-first contact processing missed two of 960 results and right-first missed sixteen. Keeping existing pairs ahead of newly discovered pairs matched all 960 object velocities and paired impulses to 0.00001 in SI units. We chose this ordering hypothesis after seeing the discrepancies. It needs an independent test. This checks one call at a time and does not predict four calls from scratch.

## Included tables

[after-forecast.csv](after-forecast.csv) · [after.csv](after.csv) · [after_all.csv](after_all.csv) · [pair_order.csv](pair_order.csv)

Assisted by Codex
