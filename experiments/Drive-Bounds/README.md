# Does the original 4 ms motion require more push than the drive can supply?

[Experiment index](../README.md) · Historical simulation notes · Drive-Bounds

**Yes for the two ±0.30° starts on CPU and RTX under the physical assumptions below.** This check uses the original unsplit call 146 in the instrumented test fixture, before changing scene boundaries. It does not rely on either jaw's reported contact impulse. It also does not claim the underlying GPU binaries are unmodified stock.

For a possible trajectory, the two measured finger speed changes and the configured left-hand drive put a ceiling on the sum of both horizontal contact pushes. The plate's translation, change in momentum and pitch moment put a floor on that same sum. The table compares the two after allowing for uncertain contact timing, slider motion and state precision. All numbers are µN·s.

| Start | Maximum available | Minimum required | Shortfall | Shortfall with wider contact region |
|---|---:|---:|---:|---:|
| CPU −0.30° | 6440.74 | 6765.51 | 324.77 | 301.75 |
| CPU +0.30° | 6407.26 | 6615.73 | 208.47 | 185.92 |
| RTX −0.30° | 6371.51 | 6628.49 | 256.98 | 234.43 |
| RTX +0.30° | 6373.21 | 6451.14 | 77.94 | 55.95 |

Using exit momentum alone excludes none. The difference appears when the same contacts must also produce the distance traveled. At −0.25° neither unsplit run is excluded. Failure is conditional on compressive contact, dry friction, no independent torque at a point, passive linkage and contact within the stated energy reserve, and the continuous 400 N/m, 80 N·s/m drive law.

## Could a velocity limit be providing a hidden reaction?

A single finger would need 132.50 µJ just to reach the 0.1 m/s cap. Adding a further 5 µJ still leaves more than 50 µJ of headroom. A physical speed-limit reaction therefore cannot make up the difference in these intervals. A solver could still clamp an intermediate trial velocity. The calculation does not show whether that occurred.

## The eight-piece experiment exposes a different timing restriction

Across the 90 individual scene calls in the four schedules, the horizontal drive test with a 2 µJ reserve rejects exactly the six fifth pieces of the eight-piece runs. This is when the returning jaw reaches the plate. The same six fail at 5 µJ. At −0.25°, the total push alone looks sufficient. Applying a weight t/T to momentum changes shows too much push is required late in the piece. CPU needs at least 696.46 against 659.94 available, RTX 692.58 against 652.00. This conclusion uses no angular or vertical measurement. It holds independently of the stricter tests for the ±0.30° cases.

Over all 300 contiguous windows, three additional overlapping windows following piece five fail at 2 µJ but cease to fail at 5 µJ. No full 4 ms window is excluded by the horizontal test alone. The separate vertical and pitch test above is essential to the unsplit result.

The earlier small energy discrepancies in pieces 500 and 505 are sensitive to assumptions about the linkage and prior stored energy. They are distinct from the pressure contradictions. These checks cannot select the correct contact sequence or validate an engine change.

## Included tables

[cap.csv](cap.csv) · [controls.csv](controls.csv) · [pivot.csv](pivot.csv)

Assisted by Codex
