# Changing the mass frame improves free rotation but changes the grip

[Experiment index](../README.md) · Historical simulation notes · Mass-Frame

**The forecast passed in all six native cases.** Changing the plate's local principal axes reduced the largest free-motion pitch error from 0.000325115° to 0.000003675°, about 88 times smaller. The original representation passed once in six. The rotated representation also made some loaded motions worse.

## What changed

The driver rotates the plate's local mass frame by +90° around Y and exchanges the X and Z principal moments. In exact arithmetic this keeps the world inertia identical at a given actor orientation. In the flat setup the original mass orientation was near −90° and the new one is near identity, where small turns are easier to represent. The requested mesh, centre of mass, actor pose and all solver settings stay the same.

The two actual starting states are very close. Across all six comparisons the largest initial vertex displacement was 3.84 nm, centre displacement 3.73 nm and world inertia column difference 6.93 × 10⁻¹² kg m². Those small initial changes can matter during contact. Each run has its own recorded rates and opening state.

## The recorded motion after opening

From the actor pose after call 310, integrate each run's own three-axis angular rates at the ends of calls 311–398 in double precision over 88 steps of 4 ms. Compare the result with the measured pitch after 398. All plates stayed awake with no reported contact or anchor impulse over this interval. The limit recorded before launch was 20 microdegrees of absolute error.

| Backend and initial tilt | Original error in microdegrees | Rotated error in microdegrees | Original to rotated peak vertical shift under load in µm |
|---|---:|---:|---:|
| CPU flat | +203.994 | −2.270 | 3.365 → 0.061 |
| CPU +0.25° | +223.998 | +2.682 | 1.520 → 0.122 |
| CPU −0.25° | +310.733 | −0.036 | 0.053 → 0.030 |
| GPU flat | −289.907 | +3.205 | 0.036 → 2.979 |
| GPU +0.25° | +325.115 | −3.675 | 1.329 → 2.978 |
| GPU −0.25° | +5.813 | +2.578 | 1.338 → 2.964 |

The test checks consistency between angular velocity and recorded orientation. It cannot establish that the angular velocity itself is physically correct. The earlier offline forecast used the old velocity histories. Its predicted angles were never required to match new contact trajectories.

## Contact and load checks

Both pads carried positive normal impulse on all 50 loaded calls, 250–299, in every case. The table measures peak absolute centre displacement along Z relative to call 249. Every GPU case shifted further after the change. RMS pitch rate over 250–309 decreased in five cases, but increased from 263.48 to 422.57 µrad/s on the negative-tilt GPU case. The flat GPU rate just after 310 changed from 227.12 to 3.22 µrad/s.

Mean combined normal force remained between 1.99948 and 1.99964 N. The largest reported overlap during the loaded window decreased from 0.722 to 0.660 µm. First and last nonzero normal impulse calls agreed in all pairs. During the later free 0.1 N load, every case gained 0.01612903 m/s along Z. The contact regressions and changed starting states rule out calling this a general gripper fix.

The study used one launch with the original SYNCPOSE static libraries and ROT V5 GPU module. The original records include driver and forecast hashes. All 57 listed files were checked locally. The largest difference between the two calculations was under 3 × 10⁻¹³ degrees on this replay.

## Included tables

[equivalence.csv](equivalence.csv) · [massframe577-forecast.csv](massframe577-forecast.csv) · [predictions.csv](predictions.csv)

Assisted by Codex
