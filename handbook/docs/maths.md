# How much rotation should the contact produce?

Start with the point of application. Two runs can deliver the same impulse and leave a body spinning at different rates. Three calculations below test distinct questions. The first uses a separate tip and plate. The other two examine one recorded instant in the articulated gripper.

## 1. Reconstruct a turn from the reported impulses

The [independent edge calculation](../math/edge/REPORT.md) starts a 26.5 g tip about 0.990 mm from a plate edge. The tip approaches at 20 mm/s. At 48 ms a 0.053 N load begins, with about 30 µm still to travel. It ends at 148 ms. Both cases have zero gravity and zero restitution.

In case A the plate is fixed and friction is zero. The force acts 2.75 mm below the tip centre. Consider the first loaded 4 ms step. The imposed moment about the pitch axis is 0.053 × 0.00275 = 0.00014575 N·m. Its angular impulse is 5.830 × 10⁻⁷ N·m·s. For the initial orientation, take each normal impulse J at its height z relative to the centre. The pitch rate changes by

```text
Δω = (M Δt + Σ zᵢ Jᵢ) / I
I  = 3.00333 × 10⁻⁷ kg·m²
```

Stock delivers about 742 µN·s at centre height, leaving the moment nearly unopposed. This predicts +1.9411 rad/s. V5 delivers about 547.671 µN·s there and another 194.328 µN·s at −3 mm. That lower contact contributes about −5.830 × 10⁻⁷ N·m·s, cancelling almost the entire turn. Using unrounded inputs, both predictions agree with the GPU rates within 0.000001 rad/s. This checks the effect of the reported impulses. The choice of contact points still needs independent testing.

The event calculation resolves the first two touches at 49.3435 and 49.4902 ms. A separate 4 ms calculation seats the face across both points. The two predictions diverge because the first contact can rotate the tip before the second arrives. In case B both bodies move, friction is 0.5 and the load acts 1.50 mm below the centre. A change of 1 µm in starting gap can shift the predicted final pitch by about 2°.

| Signed pitch | Separate impacts | Independent 4 ms | Stock GPU | V5 GPU |
|---|---:|---:|---:|---:|
| A at load release | +7.824° | 0° | +99.051° | −0.00002° |
| B at 2 s | +23.316° | +1.515° | +0.823° | +2.004° |

Check [the worked arithmetic](../math/edge/tables/hand_calc_output.txt), [event times](../math/edge/tables/events_reference.txt) and [GPU comparison](../math/edge/comparison.csv). Compare the contact times, impulse heights, yaw and release motion together. Material compliance and the treatment of nearly simultaneous impacts can change the answer.

## 2. Check a moving gripper over the next 5 µs

The [impact calculation](../math/impact/README.md) uses the reached state at 835 µs in a replay starting just before stock frame 137. The plate already intersects the left jaw. Assume that this geometric error carries no stored elastic energy. Use rigid inelastic impact, friction 0.25, exact coupling of the fingers and a hard 0.1 m/s jaw limit.

At each point compute the plate velocity as **v + ω × r**, with r measured from the mass centre. Subtract the jaw velocity and project onto the normal pointing towards the plate. Positive means opening. The two left points open at 1.452 and 1.593 m/s. The nearest right point closes at 0.529 m/s across a reported 0.243 µm gap. At constant speed it reaches contact in about 0.46 µs. Using the full box clearance of 0.415 µm instead would change that timing.

The [event model](../math/impact/predictions.csv) predicts 0 and 0.09760 N·s on the left and right. Plate energy falls from 1.43124 to 1.40385 J while spin **rises** from 22.654 to 23.042 rad/s. The recorded V5 run reaches 3.82924 J and 38.054 rad/s. A separate position correction in the model reduces the deepest penetration to 745.53 µm versus 753.43 µm from physical motion alone. This one step cannot determine the prior collision history or the eventual trajectory.

## 3. Test whether a proposed recovery speed is feasible

At the same instant, suppose both left points must open at least 3 m/s for the full 5 µs, the right points may consume only the available clearance, and both jaws open at 0.1 m/s. At fixed contact locations, [minimising plate kinetic energy](../math/bounds/README.md) subject to those simultaneous velocity constraints gives **6.927 J**. Minimising spin separately gives **48.712 rad/s**. They occur at different velocities. Even 3 m/s corrects only 15 µm in this interval. These bounds test a hypothetical requirement. The solver can treat 3 m/s as a cap and need never meet that requirement.

## Reproduce locally

Run from the handbook directory in a scratch copy using Python 3.10 or later. The comparison script rewrites its CSV. The full independent sweep also rewrites tables.

```sh
python3 -B math/edge/code/hand_calc.py math/edge/inputs_unchanged/inputs.json
python3 -B math/edge/compare.py
python3 -B math/impact/reference.py
python3 -B math/bounds/feasible.py
```

Compare the final command's output with [the bound table](../math/bounds/results.csv). To regenerate the independent simulation tables as well, run `sh math/edge/code/run_all.sh` in a fresh copy before the comparison. The quick comparison reads the supplied independent checkpoints.

Assisted by Codex
