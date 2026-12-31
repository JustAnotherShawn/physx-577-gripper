# Does the plate have to turn at POST 214?

[Experiment index](../README.md) · Historical simulation notes · Phase-Wedge

**No, under the original strip-pressure assumptions.** A balanced load distribution exists at POST 214 and 226. With one stronger assumption, pressure proportional to local compression on the left, POST 214 instead requires a negative pitch torque. A choice of pressure law therefore changes the answer.

These are hypothetical static tests of the negative-tilt GRIPBIAS GPU run in KEEPGRIP577. Take each measured pose, imagine the plate at rest, and ask if it could remain there under a nonzero squeeze. There is no gravity, extra load or external support moment. Inner pad faces are parallel to YZ. Pressure vanishes outside geometric overlap and is nondecreasing toward greater compression along each vertical strip. Tangential traction is bounded by 0.5 times local normal pressure.

| POST | Pitch in µrad | Pad deeper at the top | Guaranteed normal lever in correcting direction, mm | Friction capacity, mm | Result |
|---|---:|---|---:|---:|---|
| 212 | −19.050 | Left upper | 8.66633 | 4.99981 | Positive torque ≥ 3.66652 mm × N |
| 213 | +6.406 | Right upper | 20.55331 | 5.00001 | Negative torque with magnitude ≥ 15.55330 mm × N |
| 214 | +13.824 | Right upper | 2.71331 | 4.99970 | Balance possible |
| 226 | −0.169 | Left upper | −0.00017 | 4.99957 | Balance possible |

Table entries are rounded. N denotes equal normal force per pad as required by static X balance. The normal pitch torque is N times the difference between left and right centres of pressure. Static Z balance requires equal opposite vertical forces. Their couple cannot exceed 0.5 N times the jaw span. The lever bound follows from clipping each pad plane to the plate box at fixed Y. Nondecreasing pressure places the centre at least as far toward the deeper end as the midpoint. The negative lower bound on 226 gives no preferred torque sign.

## A balanced example at 214

Both pads cover the same Y range and have a positive strip length throughout it. Give each pad the same normal load per unit Y. At each Y spread that load uniformly over each pad's own vertical overlap. Write zL and zR for the strip midpoints and D for the jaw span. Set the left vertical traction to (zR − zL)/D times the local normal pressure and the right traction to its opposite ratio. Set sideways traction to zero.

This balances X and Z forces, pitch, yaw and roll strip by strip. At 214 the strip midpoint difference zR − zL is enclosed in 2.71330–3.44845 mm. The required traction ratio is between 0.27134 and 0.34487. At 226 its absolute value is under 0.000018. Both satisfy the friction limit. This example concerns the plate alone and allows the specified variation of pressure across the pad.

## What changes with linear pad stiffness?

For POST 214 the left strip ends where the plane exits the plate through its thickness face at every Y. Compression is linear in height and falls to zero there. If pressure on the left is proportional to compression with a positive strip stiffness, the pressure triangle puts its centre one sixth of the strip length below the midpoint. The shortest strip is at least 34.15417 mm. Keeping even the original weaker bound for the right side gives a negative torque with magnitude at least (2.71331 + 34.15417/6 − 4.99970) mm × N, approximately **3.406 mm × N**. This conditional result does not identify the pressure law implemented by the solver.

## Static versus moving

At POST 214 the plate is already turning at −1428.57 µrad/s. During 215 its normal and friction angular impulses are −13.728 and +20.265 µN·m·s. Its measured angular momentum increases by 6.539 µN·m·s and its pitch rate reaches −735.47 µrad/s. These dynamics include inertia, damping, moving jaws and changing contact geometry. The frozen-pose test predicts neither the actual next impulse nor the rate.

## Included tables

[phase.csv](phase.csv)

Assisted by Codex
