# Can memoryless shear produce both recorded impulses?

[Experiment index](../README.md) · Historical simulation notes · Shear-Check

**The signs are possible. The measured pair of sizes is impossible in the fixed-load planar model, even with an arbitrary normal torque history.** The decisive constraint is vertical momentum. If each pad’s normal force can vary independently and the imposed torque is unconstrained, a constructed passive-friction example matches both impulses. It fails to reproduce the pitch trajectory.

## The case and signs

CPU +0.30°, intervention starting at 250, first unloaded call 300. The 0.9 N load ended after 299. Take z upwards and put the left pad at −a, the right at +a, with a = 5 mm. The slip speeds are v + aω and v − aω. The forces on the plate are Fₗ and Fᵣ. Their positive bounds are L = 0.494962485 N and R = 0.504961896 N, half the respective mean normal loads. Each sliding pad applies its full bound against slip. At zero slip any force within the bound is available for sticking. There is no shear spring, gravity, vertical normal force, damping or moving pad in this model.

For m = 1.24 kg and I = 0.009434744 kg·m² the equations are

m dv/dt = Fₗ + Fᵣ
    I dω/dt = τ + a(Fₗ − Fᵣ).

The initial vertical speed is −15.940150 µm/s and pitch rate +22.308499 µrad/s. The reported normal angular impulse is +14.826604 µN·m·s. The two measured vertical friction impulses sum to +18.715858 µN·s. They imply a final vertical speed of −0.846716 µm/s under the planar assumptions, close to −0.846655 measured. The fixed arms give a friction angular impulse of −19.357881 µN·m·s versus −19.357741 reported. The argument below uses only the entering vertical speed and the two shear impulses.

## Constant torque over 4 ms

The normal torque is +3.706651 mN·m. Between events the two accelerations are constant. Each phase ends at the next zero slip or at the call boundary. Force choices were checked against both endpoints of each affine slip history and the energy balance.

| End time in µs | Phase | Left force in N | Right force in N |
|---:|---|---:|---:|
| 19.581899 | Both slipping down | +0.494962 | +0.504962 |
| 53.753843 | Left reversed, right still slipping down | −0.494962 | +0.504962 |
| 245.775198 | Right stuck, left slipping up | −0.494962 | +0.494148 |
| 4000 | Both stuck | −0.370665 | +0.370665 |

Sticking at the first left stop would require −0.504082 N, beyond its cap. At the right stop a zero right slip acceleration is admissible. Once both are stationary, equal and opposite forces balance the normal torque. The total shear dissipation is 0.174241 nJ. The prescribed normal torque supplies 0.014358 nJ and initial kinetic energy supplies the remainder.

| Quantity | Constant torque | Recorded |
|---|---:|---:|
| Left shear impulse in µN·s | −1493.825 | −1926.430 |
| Right shear impulse in µN·s | +1513.591 | +1945.146 |
| Exit pitch rate in µrad/s | 0 | −457.972 |
| Exit pitch in µrad | +0.088143 | −1.095841 |

## Arbitrary torque with the same fixed capacities

Write D = R − L > 0 and T = 4 ms. Whenever v < 0, the two slips sum to 2v < 0. At least one pad must therefore be sliding downward at full upward force. Thus either Fₗ = L or Fᵣ = R. On both edges of this force set the following inequalities hold, including when the other pad sticks.

Fₗ + Fᵣ ≥ −D Fₗ / L
    Fₗ + Fᵣ ≥ −D (Fₗ + L) / (2L).

If v stays negative throughout the call, integrate the first inequality. The measured left impulse Jₗ requires net shear impulse of at least −D Jₗ/L = **38.918438 µN·s**. The recorded sum is only 18.715858.

Otherwise v touches zero. Since the target impulses imply a negative final v, there is a last zero followed by negative v. Vertical momentum is continuous because the shear forces are bounded. Integrate the second inequality from that last zero. The nonnegative quantity Fₗ + L integrates over the entire call to Jₗ + LT = 53.419790 µN·s. Even allocating all of it to this last interval permits at most **0.539603 µN·s** of downward momentum. The target pair requires **1.049927 µN·s**.

These alternatives exhaust the possibilities. No time profile or sign of the externally applied angular torque enters the argument. It even survives a common nonnegative scaling of both capacities with unit mean, because D/L remains fixed and the integrated left capacity is unchanged. Independent changes to the load split require a different analysis.

## What integrated forces alone leave open

The variable rows of phases.csv give a counterexample after relaxing the fixed load split. Both normal impulses, both shear impulses and the prescribed total normal angular impulse are preserved. Apply equal upward saturated forces for 20 µs and choose the torque to stop rotation simultaneously. Hold both pads stuck for 3960 µs. In the last 20 µs reverse the shear directions and use a larger opposing torque. The solver checks nonpositive slip work on every phase, the integrated capacities and all three target impulses.

This example prescribes torque independently of normal load and contact positions. The final torque is −220.30 mN·m, with no claim it can be generated by the actual contact patch. Its exit pitch is +0.079913 µrad. It deliberately matches only impulses in the relaxed model.

The native records contain two fresh left sites and two right sites carried from call 250 with about 21 nm of relative Z travel. Real reported impulses have additional components, and slip speeds differ between sites. The fixed planar result does not identify a solver defect, require stored shear energy or establish which normal-force histories occurred.

## Included tables

[bounds.csv](bounds.csv) · [inputs.csv](inputs.csv) · [phases.csv](phases.csv)

Assisted by Codex
