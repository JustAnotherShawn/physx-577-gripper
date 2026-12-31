# A real release, an early push and a lost impulse

[Experiment index](../README.md) · Historical simulation notes · Real-Release

**The left jaw should open. Its earlier push should still count.** In a frictionless control with the gripper drive and a 1.24 kg plate represented by a sphere, the right jaw arrives at 1.140842 ms. Holding both jaws shut then requires the left to pull. With compressive contact the plate carries the right jaw outward, reverses with it and reaches the left again at 12.791611 ms. Rounding the input constants and sample duration to binary32 moves the predicted first hit by 8.31 ns and the 4 ms opening by less than 0.04 nm.

The longer extrapolation of the right pressure in that note would require uninterrupted right contact. The actual second impact occurs first.

## A future contact changes velocity now

With one 62.5 µs position interval per scene call, both CPU and RTX first report a right impulse in the call ending at 1.125 ms. That is 15.84 µs before ideal contact. The plate actually loses momentum. The right gap starts near 1.680 µm and ends near 0.306 µm. The native left overlap and gear error at entry are about 203 and 184 nm. The allowance tests sensitivity to the total right clearance.

The CPU trace identifies the exact change in step 17 of scene 2. The right position row sees 1.680106 µm of clearance, a closing speed of 21.88245 mm/s and a 62.5 µs interval. It applies zero. At the velocity pass, zero time remains to advance positions. The row now sees 0.305456 µm of clearance and 21.99403 mm/s closing. It still divides the gap by 62.5 µs, allowing only 4.88730 mm/s closing. The difference times 0.02594552 kg produces **443.843 µN·s**. At the incoming speed the gap would close 13.89 µs into the next interval. This straight-line estimate differs from the exact driven trajectory.

The gap term comes from setupExtSolverContactStep in gain-prep.cpp around lines 905–906 and the update around 2908–2927. The gain experiment is off. See stages.csv for both CPU schedules. Eight velocity passes leave a right impulse of 927.405 µN·s on CPU and 927.514 on RTX. GPU observations cover endpoints only. Speculative contact can be intentional in discrete simulation. These measurements establish the timing difference against the continuous model. Simply dropping every speculative update could allow a real collision to pass through.

## The longer call loses earlier support

Every configuration advances 64 position intervals of 62.5 µs through 4 ms. The table uses one final velocity iteration per call. Impulses are cumulative through 4 ms. Positive left gap means separation.

| Calls | Backend | Left gap, µm | Plate speed, mm/s | Left push, µN·s | Right push, µN·s | Energy lost, µJ |
|---:|---|---:|---:|---:|---:|---:|
| Exact | Continuous | 41.092 | 4.417 | 1270.18 | 8193.66 | 34.892 |
| 1 | CPU | 29.984 | 2.849 | 0 | 8867.61 | 55.063 |
| 1 | RTX | 29.974 | 2.849 | 0 | 8867.47 | 55.069 |
| 8 | CPU | 38.845 | 4.252 | 1099.69 | 8226.66 | 39.036 |
| 8 | RTX | 38.844 | 4.253 | 1099.76 | 8226.65 | 39.037 |
| 64 | CPU | 40.093 | 4.435 | 1245.68 | 8146.72 | 36.607 |
| 64 | RTX | 40.018 | 4.423 | 1236.39 | 8152.19 | 36.750 |

In the single CPU call the plate has already accelerated from 10 to 10.971 mm/s by position visit 17 with no right impulse. The left estimate reaches 1280.013 µN·s on visit 18. Over visits 19–22 the solver subtracts 123.042, 320.828, 438.886 and 397.257 µN·s and leaves zero. These are changes to the accumulated numerical estimate during position updates. The final velocity pass has yet to run. A real unilateral release can stop adding pressure without cancelling an earlier impulse. Solver visits are internal approximations and need not individually represent physical time samples.

The one-call result loses about 20.17 µJ too much energy. The closing right face overlaps the plate by about 0.32 µm at 4 ms and the two joint coordinates miss the geared relation by about 1.34 µm. Switching to eight velocity passes leaves the single-call opening unchanged. In the 64-call case that change reduces the opening to about 39.463 µm on both devices, farther from the analytic value. Splitting a call also changes contact preparation, accumulator lifetimes, drive updates and the number of velocity passes. This comparison cannot isolate one of those as the sole cause.

## Included tables

[analytic.csv](analytic.csv) · [discrete.csv](discrete.csv) · [early.csv](early.csv) · [native.csv](native.csv) · [stages.csv](stages.csv)

Assisted by Codex
