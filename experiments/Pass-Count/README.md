# The second contact changes what remains of the first push

[Experiment index](../README.md) · Historical simulation notes · Pass-Count

With 64 position passes the two geared jaw coordinates match at the first endpoint in all six driven CPU and RTX cases. **All six miss the release.** After 62.5 µs the left face should be 48.398 nm clear and opening at 2.465 mm/s. Instead it is in slight overlap and closing at 0.010 to 0.021 mm/s. Left impulse falls short by 128.34 to 129.71 µN s. Later RTX endpoints can have 0.466 nm of gear mismatch.

## Where the difference appears

The CPU default left drive, ID 20, first call offers a particularly clear view. The continuous reference hits left at 15.360 µs and right at 44.215 µs. First positive CPU updates begin on the visits starting at 14.648 and 43.945 µs. Each visit covers 0.97656 µs, so both nominal hits lie inside the corresponding intervals.

| Visit start µs | Left accumulated µN s | Right accumulated µN s |
|---:|---:|---:|
| 42.969 | 443.215 | 0 |
| 43.945 | 475.136 | 93.436 |
| 44.922 | 410.547 | 201.290 |
| 45.898 | 321.245 | 296.678 |
| 48.828 | 209.616 | 399.767 |
| End after velocity visits | 320.758 | 311.466 |
| Continuous reference at end | 449.760 | 253.760 |

On the 44.922 µs visit the left solver gap is +1.671 nm and the rate is already opening at +1.133 mm/s. The left contact revises its accumulated impulse down by 64.589 µN s. At 45.898 µs the gap has grown to +2.956 nm and another 89.302 µN s comes off. These are revisions to a solver estimate. They cannot be interpreted as physical tensile impulses. The question is which part of an earlier impact must be preserved once its displacement has been applied. Freezing the largest estimate would also be wrong here.

The signed travel weights predict measured plate displacement to within 0.000162 µN s in equivalent impulse over all near CPU calls. In the unpowered CPU control at P=64, left weighted impulse 266.529 exceeds its total 253.203 µN s. No purely compressive history on that face has those two moments. The first-call speed error persists without a motor on both backends. This separates the release failure from the motor alignment mechanism. GPU internal revisions are unmeasured.

## Scope and methods

One checked host launch, original core and GPU, eight calls per scene, P=1,4,5,8,16,64, eight velocity passes. All 75 manifest members were checked. All 144 unchanged control rows and 1,152 CPU packets matched after relabelling. The blind free-motion predictions reproduce both jaw coordinates in all 384 CPU and GPU endpoints. The contact-conditioned CPU calculation reproduces both coordinates for 192 near endpoints and the local replay verifies 9,344 contact updates. See sweep.csv for load, travel, impulse, damping and timing checks. Neither higher P nor sharing the motor is a verified fix.

## Included tables

[centroids.csv](centroids.csv) · [endpoints.csv](endpoints.csv) · [far.csv](far.csv) · [predict.csv](predict.csv) · [sweep.csv](sweep.csv) · [time.csv](time.csv)

Assisted by Codex
