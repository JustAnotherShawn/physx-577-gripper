# The first ordinary call after release

[Experiment index](../README.md) · Historical simulation notes · Second-Call

For all 28 armed PROTECT Auto geometries both passive impacts should already be over at the start of the second call. The free plate and supporting face should move together without load. The actual stored starting state has residual errors. A solver response in this call could be correcting one of those inherited errors. The coasting controls below isolate what arithmetic alone can create.

| Second call | Histories with positive accumulator | Positive at exit | Endpoint overlaps | Peak gap error nm | Peak plate drift nm | Peak final impulse µN s |
|---|---:|---:|---:|---:|---:|---:|
| Measured CPU | 20 | 11 | 16 | 13.321 | 1.739 | 0.03106 |
| Reduced replay | 20 | 11 | 16 | 13.321 | 1.739 | 0.03108 |
| Local jaw travel | 14 | 14 | 14 | 2.145 | 0.314 | 0.04643 |

A positive accumulator is a solver estimate and can be withdrawn. Counts use strictly positive values. Exit impulse sums both magnitudes. Peak gap error compares either face against the exact solution from the original binary32 entry. Plate drift subtracts 62.5 µs of free travel at the actual velocity entering call two. The largest transient CPU estimate was 10.0561 µN s. The local variant changes only integration of the jaw coordinates in the second call. It improves the position statistics but worsens retained impulse.

## Coasting from an exact contact

Take a 159 g plate with x = 21 × 2⁻³⁰ m. The opening q = R+x is exactly representable with binary32 R = 0.005 m rounded to float. Set the plate and right jaw velocities to +1.25 mm/s and the left jaw to −1.25 mm/s. The left gap is positive and growing. Both the right gap and its speed are exactly zero. No external force or friction applies. The reference is constant velocity and zero impulse.

The first tick moves the plate 1.220703 nm. The right jaw's stored centre moves 0.931323 nm. On position visit 1, counting from zero, the resulting −0.289381 nm gap causes an artificial 1.682707 µN s impulse. Visit 2 withdraws the entire estimate. Reported loads and exit speeds match free flight but the right face ends 11.292 nm clear and the plate undershoots by 0.01033 nm. Starting at 20 rather than 21 spacings changes the first jaw increment to 1.862645 nm and removes the pulse.

Across 288 synthetic coasting controls (three masses, twelve speeds and eight signed positions) ordinary integration produced 216 positive accumulators and 144 nonzero exit impulses. Separate local accumulation produced neither. Its final stored gap still differed from zero by up to 0.6842 nm. These are model forecasts, not additional engine measurements.

The function `repeat(q7,q8,x,vx7,vx8,vx,M)` takes SI signed joint coordinates, plate position, jaw and plate world velocities and assigned plate mass. It returns a final state and 144 contact rows. It assumes the calibrated axial pair, 64 position passes then eight velocity passes, right row first, and rounded sphere distances. Initial positive gaps select −1/h and nonpositive gaps select −0.25/h throughout, with h the position tick. The ordinary model rounds the full prismatic coordinates at every tick. With local=True it instead accumulates jaw travel near zero and forms the stored pose from entry plus travel.

No intermediate measurements enter the replay. Across 78 ONSETS second calls the ordinary model matched all prepared gaps, coefficients and jaw displacements exactly. Peak impulse error was 0.000342 µN s. Peak final jaw speed error was 0.00000641 mm/s. Across the 28 PROTECT Auto cases peak accumulator error was 0.000118 µN s. Part of the articulation and velocity arithmetic is approximate. No claim is made for GPU row order, non-axial geometry or drive.

## Included tables

[auto.csv](auto.csv) · [coast.csv](coast.csv) · [parity.csv](parity.csv) · [replay.csv](replay.csv)

Assisted by Codex
