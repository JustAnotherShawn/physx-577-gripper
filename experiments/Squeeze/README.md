# Changing solver order steadied the gap but weakened the grip

[Experiment index](../README.md) · Historical simulation notes · Squeeze

In the aligned 10 mm test, letting the motor act before dynamic contact almost stopped the jaws closing through the plate. Yet both builds then gave about **1.827 N** of combined normal reaction. A stationary 400 N/m drive extended 5 mm should give **2 N** in this ideal symmetric grip, or **1 N per side**. The tilted plate also moved farther under load.

We compared the default order with the existing scene flag `solveArticulationContactLast`. V5 retains overlap correction. FLOOR removes starting overlap from the normal and friction calculations. Each ran three orientations in both orders, for 12 GPU runs in total. All six default controls reproduced the earlier logged states, contacts and impulses.

| Aligned result | V5 default | V5 contact last | FLOOR default | FLOOR contact last |
|---|---:|---:|---:|---:|
| Opening lost each 4 ms, µm | 0.000 | 0.00005 | 0.98110 | −0.00002 |
| Largest held overlap, µm | 0.53 | 0.04 | 61.56 | 0.10 |
| Combined normal reaction, N | 2.000 | 1.827 | 1.974 | 1.827 |
| First call with a push, mN·s | 9.145 | 8.354 | 9.145 | 8.354 |

The aligned FLOOR run passed all three predeclared bounds. Those checks allowed 1.8–2.2 N. The 8.6% shortfall relative to the stationary spring matters even though it passed.

## Separating the first impact from the rest of the call

The first push occurred on frame 144 in all four aligned runs. The two orders differed slightly earlier in the approach, but at entry to that call the logged joint positions and speeds, plate state and orientation agreed. The plate was still and both jaws were closing at 0.025092 m/s. The gaps averaged 1.592 µm.

For a centred, rigid, perfectly inelastic reference we constrained the two equal sliders to move together. Before touch, the half opening q follows 0.053 q″ + 80 q′ + 400 q = 0. The combined slider mass is 0.053 kg and there is one drive. Solving for q = 5 mm gives contact 63.44 µs into the 4 ms call.

* Stopping both jaws takes **1.329 mN·s** of combined impulse.
* The motor keeps pressing for the remaining 3.937 ms, contributing **7.873 mN·s**.
* The reference sum is **9.203 mN·s**. The default order was 0.62% lower. Contact last was 9.23% lower.

These are sums of magnitudes. The two inward pushes cancel on an ideally centred plate. We checked the free approach with both the analytic solution and numerical integration, including momentum and energy balances. This model ignores the few nanometres of initial asymmetry, compliance and solver history. It is a benchmark for the aligned case only.

## A 3° tilt about Y exposes the tradeoff

During the same 0.10 N vertical load the peak vertical movement of the plate centre rose from 23.51 to 44.20 µm on FLOOR and from 55.34 to 60.46 µm on V5. We also tracked fixed markers on the inner pad faces at y = 0 and z = 120 mm in the plate's coordinate system. On FLOOR the right marker moved 36.88 µm along the plate with the default order and 68.52 µm with contact last. This is geometric migration. The logs do not establish sliding at a specific persistent contact point.

We reconstructed box gaps separately from contact reports. On two prior runs with full pose readbacks the largest discrepancy was 0.010 µm across 1,002 poses. Grip measurements span entries 260–290. Held overlap and motion use calls 250–299. All 12 tests last applied a contact impulse at 309. The plate gained 0.016129 m/s as expected under the second load after release.

The next experiment varies damping, stiffness and the number of solver passes. It tests whether the motor reacts to a temporary finger velocity that disappears before the end of the step.

Changing the order alone is insufficient.

## Included tables

[aligned.csv](aligned.csv) · [comparison.csv](comparison.csv) · [geometry.csv](geometry.csv) · [pads.csv](pads.csv)

Assisted by Codex
