# The jaws can shift together while the gap shrinks

[Experiment index](../README.md) · Historical simulation notes · Hold

The FLOOR diagnostic leaves out the push from existing overlap. Under a steady grip, its jaws keep closing. We tried predicting that loss from the motor alone. **Four of five new predictions failed.** Halving the stiffness halved the loss, but tripling the damping changed it by just 1.3%.

Two measurements help separate the causes. The opening depends on q7 − q8. The coupling asks for q7 + q8 = 0. When that sum changes, the centre of the two jaws moves by half the change in magnitude. The sum can stay nearly constant while the opening keeps shrinking.

| Position passes | Stiffness, N/m | Damping, N·s/m | Predicted closure, µm/call | Measured closure, µm/call | Measured q7 + q8, µm | Estimated q7 + q8, µm |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 400 | 80 | 0.986 | 0.981 | −1.166 | −1.170 |
| 32 | 400 | 80 | 3.404 | 2.181 | −3.302 | −3.297 |
| 128 | 400 | 80 | 0.268 | 0.304 | −0.414 | −0.414 |
| 64 | 200 | 80 | 0.493 | 0.490 | −0.584 | −0.586 |
| 64 | 400 | 0 | 1.172 | 0.985 | −1.170 | −1.170 |
| 64 | 400 | 240 | 0.749 | 0.968 | −1.161 | −1.170 |

## Why the last two columns agree

We worked this out after seeing the data. Earlier we used a constant correction fraction of 0.25. The GPU actually sets it from the position pass count P. For these tests β = 2/√P, so halving the pass count changes both the time between updates and the strength of the correction.

Let e = q7 + q8 and h = 4 ms divided by P. In the simplified aligned case the coupling first sets the sum of the velocities to −βe/h. The motor then acts on only one finger. Its impulse is approximately −h k q7 when the final finger speed is near zero. With finger mass m = 0.0265 kg that leaves

e_next ≈ (1 − β) e − h² k q7 / m
    steady e ≈ −h² k q7 / (m β)

Using the measured mean q7 per run, the steady estimate comes within 0.78% of all six mean offsets. That explains the scale of the offset. It does not predict the accumulating closure, the impact response or the other contact forces. The next test moves contact after the motor and checks whether that preserves both grip and alignment.

## Does the offset require a shrinking gap?

The retained 10 mm V5 control gives a useful counterexample. Its coupling offset averaged −1.18 µm and its opening showed no measurable loss over the same 30 calls. FLOOR averaged −1.17 µm and lost 0.98 µm per call. So a persistent offset alone cannot explain continued closing.

We also checked the [retained 1, 2 and 10 mm runs](retained.csv) on V5, UNBIAS and FLOOR. All nine reported contact on both sides throughout the interval. Mean offset estimates differed from measured means by less than 0.005 µm. Those older joint positions are rounded to 0.01 µm each, so the agreement is within the readout precision. These comparisons use existing data, and the estimate uses measured joint position.

## Checks

All six GPU runs used the same scene, executable and FLOOR library. They matched the retained control through step 249 and entered 250 at identical positions and zero joint rates. At 250 the 0.10 N load started and one setting changed in each experimental run. We compared entry 260 to entry 290 over 30 calls. All scored calls had eight reported points and positive total impulse. Every released plate gained 0.01612903 m/s during the second load. The first row informed the original estimate. The other five rows used the [saved predictions and tolerances](hold-forecast.csv).

The bias comes from DyCpuGpuBiasCoefficient.h lines 25–35 and PxgContext.cpp line 1977. The coupling and drive are in DyCpuGpuArticulation.h and internalConstraints2.cu at revision 6dc53585d7db07346f53d0598a5fd3bfdce47d8d.

No verified fix.

## Included tables

[comparison.csv](comparison.csv) · [hold-forecast.csv](hold-forecast.csv) · [mismatch.csv](mismatch.csv) · [retained.csv](retained.csv) · [steps.csv](steps.csv)

Assisted by Codex
