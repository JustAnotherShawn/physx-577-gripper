# Can the jaws launch a plate on their own?

The original 20 tests started both jaws at rest. Here the jaws carry all the incoming energy. Is there enough to explain the response? For one stock trial that starts with clearance, the answer changes between the first and eighth samples.

Each slider has a mass of 0.0265 kg. Both move at 0.1 m/s towards or away from a stationary 1.24 kg plate. Gravity and drive effort are zero. The fixed support can exchange momentum, but its velocity is zero. We count no elastic energy for an initial geometry error.

```text
Initial kinetic energy = 2 × ½ × 0.0265 × 0.1² = 0.000265 J
Plate speed if all of it became plate translation = √(2 × 0.000265 / 1.24)
                                                ≈ 0.02067 m/s
```

This bound is for coasting jaws of finite mass. A motor maintaining an imposed speed could also supply work. A kinetic energy increase needs a source in the stated model.

## The first millisecond

In case 20 the cooked left gap is +10.00194 µm. A constant approach at 0.1 m/s would use that distance in about 100 µs. The first two calls remove kinetic energy in both builds. The stock result starts to grow while the overlap is still measured in micrometres.

| End time (µs) | Stock gap left (µm) | Stock impulse sum left (mN·s) | Stock energy (µJ) | V5 energy (µJ) |
|---:|---:|---:|---:|---:|
| 0 | +10.0019 | — | 265.00 | 265.00 |
| 100 | −0.0042 | 2.5039 | 84.24 | 76.39 |
| 200 | −1.1013 | 2.0244 | 38.58 | 26.48 |
| 300 | −1.2177 | 0.0000 | 38.58 | 26.48 |
| 400 | −1.2531 | 0.1205 | 40.66 | 26.48 |
| 500 | −1.3458 | 0.3175 | 46.41 | 26.48 |
| 600 | −1.5572 | 0.8604 | 63.88 | 26.48 |
| 700 | −2.0680 | 2.0758 | 117.49 | 26.48 |
| 800 | −3.2212 | 6.4642 | 388.40 | 26.48 |
| 900 | −4.4631 | 15.5587 | 1685.15 | 26.48 |

The first rise above the running minimum by more than 1 µJ is at **400 µs**. The first sample above the entire incoming energy budget is at **800 µs**. Stock peaks at **4.323235 J at 28.8 ms**. The corresponding near-right trial stays within the budget. The two measured clearances differ slightly, so this comparison alone cannot isolate which geometric detail triggers the change.

Inspect the [paired energy history](../tests/coast/raw/coast-stock-20/energy.csv) and [summaries](../tests/coast/coast.csv). Gap is measured from the cooked boxes at the endpoint. The impulse column adds the magnitudes reported for that interval. It gives no direct measurement of either force history or contact duration.

## Reverse the jaw motion

Cases 22 and 23 keep the initial 0.5 mm intersection and reverse both jaw speeds. At 100 µs, V5 reaches 1.854555 J closing and 1.854180 J opening. In the opening case the stationary plate is already moving at +1.0679 m/s by then. The direction of approach has little effect on this first kick. Both poses were invalid initially. Case 20 tests the separate and more demanding question of whether an ordinary impact can lead to excess energy.

| Case | Start | Stock peak after start (J) | V5 peak after start (J) |
|---|---|---:|---:|
| 20 | Left gap, closing | 4.323235 | 0.00007639 |
| 21 | Right gap, closing | 0.00009472 | 0.00009192 |
| 22 | Left intersection, closing | 2.872423 | 1.854555 |
| 23 | Left intersection, opening | 3.865369 | 1.854180 |
| 24 | Left gap, opening | 0.00026500 | 0.00026500 |
| 25 | Equal gaps, closing | 0.00000785 | 0.00000635 |

These peaks exclude the initial sample. Each run covers 50 ms. In case 24 both builds report contacts but no impulse over the reporting threshold. The recorded plate stays at rest. A fix must still allow braking and off-centre torque in the closing controls.
