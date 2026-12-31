# The native gripper reproduces the launch

[Experiment index](../README.md) · Historical simulation notes · Native-Gripper

The 10 mm plate launched on all three stock GPU approaches. Every recorded GPU line was identical with the original static core and the three sleep changes. At the first anomalous contact the offending jaw still had clearance. The contact normal pointed toward the opposite jaw and the reported point was on the far side of the plate.

| Plate tilt | Call | Jaw | Previous clearance, mm | Deepest reported overlap on that jaw, mm | Plate speed along X after, m/s | Mechanical gain, J |
|---|---:|---|---:|---:|---:|---:|
| 0° | 135 | Left | 0.99142 | 10.99143 | −1.06823 | 1.85423 |
| +0.25° | 140 | Right | 0.87306 | 11.02241 | +1.06673 | 1.85281 |
| −0.25° | 143 | Left | 0.31044 | 10.39855 | −1.06716 | 1.85430 |

The flat case is a direct check. The left jaw face starts near −5.99142 mm. The near plate face is at −5 mm and the reported point is at +5 mm. The two nonzero normal impulses give the plate a total of −1.32460022 N·s along X. The observed change in 1.24 kg times velocity agrees to within 0.000001 N·s. The error is already present in the contact data entering the response. The tilted plate has different distances at different corners, so the clearance and maximum reported penetration need not differ by exactly 10 mm.

The three jaw pairs stayed awake during the approach. The plate alone slept from call 100 through 134 in the flat case. On the tilted approaches it woke at 129, with the first positive impulse at 137. The wrong-side events on 140 and 143 therefore do not require waking on the same call.

## CPU controls and remaining limits

Both CPU hosts held the plate through the load and released it. All six CPU runs saw the final positive impulse at 309. The first difference between hosts was the plate pose at joint sleep, call 211 flat or 214 tilted. Mean summed normal force under load was within 0.00052 N of 2 N. All CPU free pulses gave Δvz within 5×10⁻⁹ m/s of 0.02/1.24. Final absolute pitch decreased for the two tilted starts and increased from 0.000019° to 0.001700° flat. Submicron overlap remains. The sleep changes still need a regression assessment.

In scores.csv a negative first_sleep means no joint sleep before load. Fields beginning rest and wake refer to samples 249 and 250 even if the plate escaped. For the stock GPU the load metrics do not describe a successful grasp. The old and new impulse bins group points by height and side and are meaningful only while the plate remains in its intended orientation. Mechanical gain combines measured kinetic energy and a 400 N/m drive spring at a fixed target during each call, less external load work. The contact impulse residual includes friction and numerical error. The energy ledger does not assign elastic energy to geometric overlap.

## Included tables

[encounter.csv](encounter.csv) · [scores.csv](scores.csv)

Assisted by Codex
