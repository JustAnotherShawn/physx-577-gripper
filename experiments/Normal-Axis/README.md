# Which direction separates the gripper and plate?

[Experiment index](../README.md) · Historical simulation notes · Normal-Axis

The deepest feature alternates between the **plate face** and an **edge crossing**. A pitch sign test correctly chose between them in every recorded CPU pose examined. The crossed edges are the plate's lower edge running along its local Y and the jaw's vertical edge. Their normal is close to the jaw X axis. A small yaw makes those directions measurably different.

## The three matched interventions

All six histories enter their respective test calls with negative relative pitch. The left jaw selects the plate face. The right jaw selects the edge crossing. The table shows the targeted jaw for ANCHORSTART whole, using entering mass orientation and the callback sign convention from plate toward jaw. The last column is the lead over the next distinct SAT direction. Negative signed gap means penetration.

| Start | Call | Jaw | Unit direction (X, Y, Z) | Gap in µm | Lead in nm |
|---|---:|---|---|---:|---:|
| −0.30° | 189 | Right | (0.999999999985, −0.000005418, 0) | −0.5031 | 425.3 |
| +0.30° | 173 | Left | (−0.999999987918, 0.000005351, −0.000155353) | −0.5835 | 420.1 |
| −0.25° | 184 | Right | (0.999999999985, −0.000005455, 0) | −0.5388 | 428.2 |

The positive start therefore has a direct plate-face control. For the negative starts the jaw direction differs from the edge normal by 5.42 and 5.45 µrad. Projecting both *complete hulls* on jaw X instead increases apparent overlap by 425 and 428 nm. An intervention holding the existing contact separations fixed changes only the direction used for response and does not introduce this projected-gap difference.

**The maximizing axis belongs to the extremal feature pair.** It does not establish the correct normal at all four cached points. For example, on +0.30° whole call 173 the right side enters with the lower edge and a 0.532 µm overlap. Its upper corners are clear. The largest overlap at exit is 1.613 µm on the top, and now the maximizing axis is the plate normal. Both jaws change maximizing features during all three whole calls. A single normal assigned for the entire call cannot follow that transfer. A normal-only test remains useful for isolating direction sensitivity. A consistent geometric update must also reconsider where each candidate point lies, its separation and its support feature.

## A cheap direction for these poses

Let `s` be +1 on the right and −1 on the left. Let `V` and `W` be the plate's local Y and positive Z unit axes in the jaw frame. The jaws in this capture are aligned with world XYZ.

* If `s W.z > 0`, use `−s W`. Its negative vertical component selects the jaw's top against the interior of the plate face.
* Otherwise use `s normalize(V × jaw_Z)`, with `jaw_Z = (0,0,1)` in this frame. This direction selects the plate's lower edge against the jaw side edge. At exact level both choices coincide in this orientation.

With a recorded quaternion (x, y, z, w), the sign of W.z is the sign of `(w−y)(w+y) + (z−x)(z+x)`. Compute the expression in double before normalization. The cross direction before normalization is proportional to `((w−x)(w+x)+(y−z)(y+z), 2(wz−xy), 0)`. This avoids an Euler-angle conversion. The script compares this shortcut to full SAT at every pose, using relative pitch at entry, never the initial tilt label.

The rule is specific to the overlapping spans of these jaws and this plate. A deliberately shifted control moves the plate down 50 mm at the −0.30° whole entering 189 pose. The entire jaw height then lies within the plate height. With orientation unchanged, right now selects the plate axis and the shortcut loses 1.624 µm of interval gap. Outside the measured configuration, test support geometry or use full SAT.

## Ties, precision and checks

The 3,720 entering jaw poses cover calls 0–309, two modes, three starts and both jaws. PZ alone wins 1,036. The crossed axis PYJZ alone wins 1,036. There are 824 exact PZ/PXJY ties and 824 exact JX/PYJZ ties. Every tied label denotes the same geometric line. Among the 720 entering poses on 250–309, PZ and PYJZ each win 360 without any ties. The closest distinct runner-up across the full set trails by 2.70 nm. During 250–309 the biggest edge-axis departure from jaw X is 5.61 µrad. A synthetic exactly level, yaw-free control gives four tied labels on a single line.

For the logged transforms, ranking is exact. Before-rounding orientation is less certain. A conservative independent half-ULP perturbation envelope on the four binary32 quaternion components includes zero for the sign expression on 250 entering jaw rows, of which 206 occur on 250–309. None of the three target events is marginal by that test. Near level, switching the feature label may change direction only very slightly. This envelope is a sensitivity check, not an inferred measurement error or a proof that the orientation before rounding had the opposite sign.

Each binary32 coordinate is a dyadic rational. The normalized rotation matrix can be written with integer numerators over quaternion squared norm. The script projects all eight vertices per box onto the three axes per box and nine pairwise crosses. It skips exactly zero crosses, then ranks signed gaps by comparing signs and cross-multiplied squares of integer numerators and squared axis lengths. It normalizes directions for output. A second calculation in double checks the maximum gap. For overlapping boxes its negative gives the minimum single-axis separating translation.

A further support check locates explicit plate and jaw points A and B on their respective extremal features. It verifies `B−A = gap × normal` to 10⁻¹³ m, box bounds and both support projections. For separated boxes this also verifies the closest distance here. In general the largest SAT interval gap alone is a lower bound on Euclidean distance. The narrowest measured margin to the uninvolved edges of the supporting face or segments is 35.44 mm. These are geometric statements about logged poses, with no substep timing or force inference.

## Included tables

[events.csv](events.csv)

Assisted by Codex
