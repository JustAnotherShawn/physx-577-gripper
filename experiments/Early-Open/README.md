# Earlier opening moves the alignment error

[Experiment index](../README.md) · Historical simulation notes · Early-Open

Opening the jaws 12 ms earlier brought the GPU flat plate much closer to level. It also took the +0.25° GPU case from almost level to −0.005356°. Both changes were predicted from the pitch and spin measured on call 306 in the earlier experiment. This supports release timing as an explanation for where the residual pitch shows up. It leaves open how that spin arose while the plate was clamped.

## Six precommitted predictions

All six final angles fell within the ±0.0001° tolerance. The largest absolute error was 0.000009674° or less. No forecast was exact. Values below are degrees, rounded to nine decimal places, with error equal to observed minus predicted.

| Device | Start | Original opening 310 | Forecast for 307 | Observed for 307 | Signed error |
|---|---:|---:|---:|---:|---:|
| CPU | Flat | +0.001700048 | +0.003544980 | +0.003554649 | +0.000009669 |
| CPU | +0.25° | +0.003443551 | −0.002690129 | −0.002680456 | +0.000009673 |
| CPU | −0.25° | −0.004293582 | −0.004467447 | −0.004457796 | +0.000009650 |
| GPU | Flat | +0.004375665 | +0.000057956 | +0.000067615 | +0.000009658 |
| GPU | +0.25° | +0.000014475 | −0.005365766 | −0.005356107 | +0.000009659 |
| GPU | −0.25° | +0.000024150 | +0.000014488 | +0.000014485 | −0.000000003 |

## What the prediction missed

Five cases had an extra positive increment of exactly 2⁻²⁴ in both the Y and W quaternion components on call **307**. These increments together correspond to approximately +0.00000966° of pitch at this attitude. The GPU −0.25° case had no such increment. All 546 updates from 308 through 398 matched the predicted integer changes in both components. Using measured end-of-call Y rates instead of nominal damping produces the same rounded step predictions for all 552 updates. No correction was applied to the forecast.

On GPU flat, integration of the measured rate gives about +0.00017833° of drift. The measured pose gained only +0.00000966°. The rounded forecast gave zero drift. The rate and the stored pose can therefore tell different stories at this scale. The unrounded model missed the final angle tolerance in all six cases.

Eight contact records per case remained on each of calls 307–309 with zero reported normal impulse. No contact records appear from 310 onward. At opening, measured plate rotational energy changed by +3.58 pJ on CPU +0.25° and −9.00 pJ on GPU −0.25°. The latter had no extra quaternion step. The records do not resolve transient impulses inside the call. A useful next check would isolate the first opening update with and without the still-present contact constraints while matching the incoming plate state.

## Control checks

- The frozen forecast hash, timestamp, raw data, driver changes, seven retained SYNCPOSE libraries and loaded ROT V5 identity checked out. The host link used the original libraries. The independent Mac replay reproduced the PC angle scores to within 10⁻¹² degrees. The negative control that retained the old motion failed all six release checks.
- The histories matched line by line through the read before changing the command on 307, covering 33,608 lines. The first positive normal impulse came on 144 for flat and 137 for tilted starts. The last came on 306 instead of 309. The plate first slept after opening on 399 in all six and pitch remained unchanged through 499.
- During the 0.10 N load on calls 250–299 both jaws recorded positive normal impulse on all 50 calls in every case. Total mean normal force ranged from 1.99948 to 1.99960 N. Maximum loaded overlap was 0.692 µm. The largest overlap across the full runs was 1.263 µm. No reversed normals were observed.
- The free 0.10 N pulse on 440–489 produced +0.01612902805 m/s in each case, within 4.21 × 10⁻⁹ m/s of 0.020 N·s divided by 1.24 kg. It changed no final pitches.

One launch covered the six cases under each schedule. This tests the timing explanation in the specified simulation. General alignment, impact response and conservation remain open.

## Included tables

[parity.csv](parity.csv) · [predictions.csv](predictions.csv) · [rotation.csv](rotation.csv) · [scores.csv](scores.csv)

Assisted by Codex
