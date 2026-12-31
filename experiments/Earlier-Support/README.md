# Can the solver safely unload the earlier corner?

[Experiment index](../README.md) · Historical simulation notes · Earlier-Support

**Completely unloading the negative-Y side of the right pad would lose support needed to explain the turn the plate has already made.** This result applies to the −0.30° CPU case at call 146, with the same position history and the measured contact geometry. It does not establish the true pressure at one point.

The two right pad rows at Y ≈ −28 mm are R0 and R2. Both native runs report zero at R0. With the available normal budgets, the motion requires at least **0.722 mN·s** on this side in a four-corner representation. R2 retains 2.336 mN·s at one velocity pass and 1.515 mN·s at 32. All four simultaneous alternatives in Linked Pads put the entire right load at R3 on the other side. That pressure pattern cannot accompany the old trajectory.

| Same incoming history | Right negative-Y impulse, mN·s | Necessary minimum, mN·s | Vertical travel test excess, µN·m·s |
|---|---:|---:|---:|
| Native, one pass | 2.336 | 0.723 | +6.93 |
| Native, 32 passes | 1.515 | 0.724 | +6.98 |
| Simultaneous, frictionless endpoint | 0 | 0.723 | −3.76 |
| Simultaneous, recorded friction targets | 0 | 0.724 | +6.80 |
| Simultaneous, passive anchors | 0 | 0.724 | −9.27 |
| Simultaneous, passive local friction | 0 | 0.724 | −10.97 |

The two checks expose different issues. A positive vertical excess excludes the candidate under the assumptions in Timing Bound. A negative excess leaves it undecided by that test alone. The native solutions retain enough negative-Y pressure to meet this additional lower bound, yet fail the vertical travel test. All four alternatives instead fail the new angular travel check. Recomputing an entire trajectory with different contacts would be a separate experiment.

## How the turn bounds the earlier pressure

Use the early weight 1 − t/T on every impulse over the 4 ms call. The weighted linear impulse E is mass times average minus entering velocity. The corresponding angular impulse A is estimated using entering inertia, measured rotation and nominal damping. Independently, use the solver's relative displacement and transformed angular motion. The test uses −A_z − 0.028 E_x in angular impulse units. This measures turning about a line through the +28 mm side. It gives 60.9946 µN·m·s using the plate poses and 60.9934 using internal motion.

For a plate impulse at arm r use v = (r_y − 0.028, −r_x, 0). Its contribution per unit normal impulse is at most v · n + μ |v × n| with n pointing into the plate. Include an additional allowance sqrt(1+μ²) times [0.00025 + 2 sin(0.15°) |v|]. This allows a 0.25 mm arm change and 0.30° change of normal. Use μ = 0.505. Maximize over the two endpoint times, which also permits zero contribution. By convexity, an interior point can be covered by assigning weights to its vertices. With distributed pressure, the bound is on the equivalent negative-Y corner weight. It does not require a literal point load exactly at a corner.

The resulting upper lever arms are 2.763 mm anywhere on the left, 2.934 mm at the positive-Y right corners and 59.235 mm at the negative-Y right corners, rounded upward. Increase each pad budget by 0.1%. Even at the full budgets, allowing only positive-Y support on the right can supply less than 18.38 µN·m·s. Each unit of right pressure transferred to the opposite edge can increase this upper bound by at most the difference of the last two unrounded lever bounds. Divide the remaining shortfall by that difference. We use the smaller observed turn less an additional 1.925 µN·m·s covering 7 nm X travel, 0.5 µrad rotation and 0.1 µN·m·s extra angular impulse uncertainty. These are sensitivity allowances.

## Independent check of the independent example

Exact rational arithmetic verifies the initial plastic impact at 2 mm/s, impulse 2.48 mN·s, body energy 2.48 µJ, prescribed-boundary work 4.96 µJ and final gap 6 µm. With an opposing stop the body travels 4 µm and stops. Its endpoint velocity admits zero net impulse, yet travel implies at least 1.24 mN·s of pushing impulse. The example assigning zero impulse to the first motion while keeping its displacement is deliberately inconsistent. Its work figure carries forward the work from the original path. No physical zero-impulse path supplies that same work.

A consistency test can rule out a pressure history. It cannot certify a solution merely because some history meets a necessary bound. Numerical revisions are not themselves physical pulling forces. For the gripper, the first drive and linkage contributions cannot be isolated from jaw endpoints alone. We recovered the net non-contact X impulse per jaw by subtracting contact from momentum change. The difference between jaws agrees across all six comparisons within 0.001 µN·s. Equal mimic impulses cancel in this difference. The fixed base can take a reaction.

## Included tables

[checks.csv](checks.csv)

Assisted by Codex
