# The same spin gives different rotations

[Experiment index](../README.md) · Historical simulation notes · Slow-Spin

A sphere spun freely about world Y for 0.256 seconds at 30.5176 µrad/s. It should turn 7.8125 µrad. Starting at identity, both CPU and the ROT V5 GPU recorded that turn to within 0.00002 µrad. Starting at −90° about Y, the same bodies turned **10.7896 µrad at 4 ms and zero at 1 ms**. No contact, friction, drive, gravity, damping or sleeping was involved.

## Two losses of precision

Plain V5 lost the entire rotation in all 16 moving GPU cases at 1 ms and 12 of 16 at 4 ms. ROT V5 changes the tiny-angle sine and cosine calculation. All 16 moving GPU cases starting at identity across the two time steps then turned within 0.004 µrad of their targets. The measured GPU angular rates and rotational kinetic energies were unchanged throughout both builds.

The remaining problem depends on the starting orientation. Both processors show it. Near −90°, two dominant quaternion components are close to ±0.7071. A small Y rotation must change each by about half a binary32 spacing to register in a single update. The approximate threshold is 21.07 µrad/s at 4 ms and 84.29 µrad/s at 1 ms. Rounding to one full spacing can also overstate the motion.

| Positive rate, µrad/s | Target turn, µrad | Plain V5 GPU, 1 ms, identity | ROT V5 GPU, 1 ms, identity | ROT V5 GPU, 1 ms, −90° | ROT V5 GPU, 4 ms, −90° |
|---:|---:|---:|---:|---:|---:|
| 15.259 | 3.90625 | 0 | 3.90625 | 0 | 0 |
| 30.518 | 7.81250 | 0 | 7.81251 | 0 | 10.78959 |
| 244.141 | 62.5 | 0 | 62.50005 | 43.15837 | 64.73756 |
| 15,625 | 4,000 | 0 | 4,000.00063 | 4,013.31018 | 3,999.23299 |

All turn columns are in microradians. Zero-rate controls stayed fixed. Reversing direction reversed the turn within 0.001 µrad in every pair. Both CPU histories agreed sample for sample between launches. CPU angular velocity varied by up to 2.17 µrad/s in the fastest controls. That variation needs a separate check. It cannot account for the GPU discrepancies because the recorded GPU rates are constant.

## Implication for the gripper

A smaller step can make the visible motion less accurate even with the same angular momentum. This helps explain the plate's small angle after release. It does not establish where the spin originated during contact or account for a large impulse. The TGS source composes the step rotation with the stored pose in gpusolver/src/CUDA/integration.cuh and lowleveldynamics/src/DyTGSDynamics.cpp. These results isolate orientation sensitivity but do not establish a particular instruction as its sole cause.

## Included tables

[spin_compare.csv](spin_compare.csv) · [spin_summary.csv](spin_summary.csv)

Assisted by Codex
