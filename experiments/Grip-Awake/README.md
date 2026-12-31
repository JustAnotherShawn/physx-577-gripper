# Keeping the grip awake moves the largest release error

[Experiment index](../README.md) · Historical simulation notes · Grip-Awake

We extended both wake counters once at call 180 after the plate was captured. The same ROT V5 GPU module, original static core, geometry, motor, loads and opening time remained in use. The new approach history matched both earlier hosts up to the counter write. Both pads then reported positive impulses on every call from 180 through 309 in all six continuous-contact runs. The first difference in plate state from the earlier controls occurred at their sleep boundary.

## GPU comparison

| Initial tilt | Host and sleep | RMS pitch rate, µrad/s | Last rate, µrad/s | Final pitch, ° |
|---|---|---:|---:|---:|
| Flat | Original | 271 | +5.79 | +0.000019 |
| Flat | SYNCPOSE | 229 | +227.25 | +0.004376 |
| Flat | Original kept awake | 229 | +3.01 | +0.000010 |
| +0.25° | Original | 278 | −76.58 | −0.001724 |
| +0.25° | SYNCPOSE | 247 | −16.30 | +0.000014 |
| +0.25° | Original kept awake | 267 | +17.55 | +0.000053 |
| −0.25° | Original | 300 | +9.28 | +0.000024 |
| −0.25° | SYNCPOSE | 263 | −0.29 | +0.000024 |
| −0.25° | Original kept awake | 259 | +168.79 | +0.003521 |

The root mean square spans calls 250–309. The load acts for the first 50 calls, followed by 10 calls of squeeze alone. The last rate is the Y angular velocity at the end of 309. Both new flat GPU comparisons have almost the same RMS, yet one plate opens with about 75 times the spin of the other. The flat CPU control kept awake left with −244.76 µrad/s. Keeping the grip awake did not consistently improve the result. The available histories suggest that the moment of release matters.

The continuous-contact GPU controls still show 0.579–0.637 µm maximum pad overlap immediately before loading. Their measured change in mechanical energy minus load work was +0.018 to +0.150 µJ over the 200 ms hold. The spring ledger excludes elastic energy of contact. These small residuals need investigation. The six free pulses gave vertical speed changes within 5×10⁻⁹ m/s of 0.02/1.24. The mean summed normal force during loading was within 0.0008 N of 2 N.

## Recheck

Rates added to scores.csv with wy in the field name use µrad/s. The component wy in states.csv uses rad/s. For kept-awake runs first_sleep is −1 and wake fields in scores.csv refer to the first load call. One run per condition cannot rank general accuracy or establish a unique physical pose.

## Included tables

The original analysis also used `states.csv`. That table is omitted from this selection.

[differences.csv](differences.csv) · [scores.csv](scores.csv)

Assisted by Codex
