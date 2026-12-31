# Could this sleeping grip stay still?

[Experiment index](../README.md) · Historical simulation notes · Static-Grip

The negative-tilt GPU GRIPBIAS case fails a static balance check under a simple model of two compliant pads. Its two centres of pressure must differ in height by at least **8.666 mm**. Friction can counter at most **5.000 mm** of that lever arm. Under these assumptions a restoring turn is expected even with the external load off. This does not establish the magnitude or timing of the observed kick.

## Assumptions

Use the measured sleeping geometry after 249, with positive compression on each pad and no gravity, extra load or support torque. Treat each inner jaw face as a plane parallel to YZ. Pressure can vary arbitrarily across the width. Along each vertical strip it is zero outside the geometric overlap and does not decrease toward the deeper end of the overlapping strip. This includes uniform pressure on the active strip and local springs whose pressure increases with compression. Assume tangential traction on each plane is bounded by 0.5 times its normal pressure.

These are model choices. PhysX distributes impulses among discrete points. Real materials can have edge concentrations or deformation outside the overlap. Equilibrium of a real assembly or of a different contact model needs a separate check.

## Bound from geometry

Intersect the plane of each pad with the sleeping plate box, using the full actor pose and all logged hull vertices. At fixed width coordinate Y, the overlap is an interval in height. Its lower end is the maximum of affine lower limits. Its upper end is the minimum of affine upper limits. Bounding each affine function by its two values at the edges of the pad gives conservative enclosures across Y.

On the left, compression grows upward. Any nondecreasing pressure on a strip has its centre at or above the strip midpoint. The left centre therefore lies at or above (106.668 + 140.030)/2 = 123.349 mm. On the right, compression grows downward. Its centre lies at or below (98.979 + 130.386)/2 = 114.683 mm. Averaging over strips with nonnegative weights preserves both bounds.

Static X balance requires equal normal force N on each pad. The resulting pitch moment is at least N times the height difference. Static Z balance makes the two vertical friction forces equal and opposite. Their maximum couple is 0.5 N times the 9.99963 mm jaw span. Sideways friction has no pitch moment in this model. The available friction couple falls short by at least 3.666 mm times N.

## Sensitivity

Enlarging each side of the plate by 20 or 40 nm in its local thickness direction leaves margins of 2.617 and 1.567 mm respectively. At 80 nm the bound becomes inconclusive. The five other sleeping GPU controls are inconclusive even at the original dimensions. A nonpositive margin does not establish equilibrium.

## Included tables

[wedges.csv](wedges.csv)

Assisted by Codex
