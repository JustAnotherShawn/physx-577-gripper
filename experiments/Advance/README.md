# When should the solver advance the jaws?

[Experiment index](../README.md) · Historical simulation notes · Advance

**Moving the same 65 contact sweeps ahead of integration removes the wrong-way velocity and penetration in the undriven model.** The motor adds another problem. Repeating the contact calculation while retaining the first motor impulse can hide the overlap and still leave the wrong pressure.

This is an offline counterfactual for the RELEASEMASS577 and SIBLING577 sphere tests. No engine code was changed. Each sweep solves the two contacts in a fixed order and then reconciles the two jaw velocities. All cases begin at exact contact with zero friction and restitution. The plate starts moving at 10 mm/s with the left jaw. The spring and damper act on the left joint when enabled.

## Same 65 contact sweeps, different integration point

The remaining 65−n sweeps revise velocities without changing poses. The motor, when enabled, acts once after the first jaw speed reconciliation. Before the pose update both contact targets are zero. After it, each uses −0.8 times the positive part of the new gap divided by the duration. The experiment uses real-valued model equations evaluated in binary64. At n = 1, the undriven results are checked against the separate order model. The calculation covered both physical orders, six masses and all 65 choices of n.

Maxima below are over both orders and all six masses. Velocity error is the larger of absolute plate and projected jaw speed errors. Gap error uses the larger absolute error on either side. The continuous comparison is the analytic plastic solution. The rounding experiment in SIBLING577 is separate.

| Motor | n | Speed error, mm/s | Gap error, nm | Overlap, nm | Pad impulse error, µN·s |
|---|---:|---:|---:|---:|---:|
| Off | 1 | 1 | 611.923 | 611.923 | 39.75 |
| Off | 4 | 0.09524 | 73.288 | 73.288 | 5 |
| Off | 8 | 0.00573 | 4.209 | 4.209 | 0.301 |
| Off | 16 | 0.00000116 | 0.0139 | 0.0139 | 0.000059 |
| Off | 65 | <10⁻¹² | <10⁻⁹ | <10⁻⁹ | <10⁻⁹ |
| On | 1 | 0.28153 | 799.434 | 611.923 | 63.587 |
| On | 2 | 1.05104 | 429.796 | 429.796 | 67.500 |
| On | 65 | 0.26872 | 26.237 | <10⁻⁹ | 63.587 |

## Revisiting the motor

This adds motor work to the calculation. It does not multiply simulated duration. For current reconciled jaw speed w, previous drive estimate B, stiffness K, damping D, jaw mass b and initial opening a, use

A = h (D + h K)
    ΔB = (−h K a − A w − B) / (1 + A/b).

Add ΔB to B and ΔB/b to the left outward velocity. The first sweep remains identical. Both momentum equations are checked on every sweep. All 2,340 sampled configurations dissipate energy consistent with at least the minimum damper loss over the recorded travel. These checks alone cannot validate timing.

At n = 65 the drive update reduces the largest plate speed error to 0.01330 mm/s and the largest pad impulse error to 1.409 µN·s. But the maximum gap error **increases** to 52.873 nm. The solution matches the independently derived backward Euler block. A finite motor impulse over a whole interval can still suppress a genuine short release. For 54 g that release starts and ends inside the step.

The results support separating impact from subsequent driven motion and reconciling contacts before changing position. They do not establish a production iteration count, handle initially separated or overlapping bodies, account for tilted frictional pads or justify moving every TGS iteration into one solve.

This summary includes the reported results only. The underlying case histories are omitted.

Assisted by Codex
