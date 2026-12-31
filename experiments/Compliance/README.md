# What the compliant pad model can hold

[Experiment index](../README.md) · Historical simulation notes · Compliance

The independent static boundary checks out for the stated planar model. The independent replay integrates the clipped pressure and its first moment with rational arithmetic and checks all eight minimum compressions in [expected.csv](expected.csv).

For pads 10 mm apart with active height 41.03 mm, 1 N of squeeze per pad and friction coefficient 0.5, the largest tilt that admits static balance is **17.82 µrad per µm of level compression** with no vertical load. A 0.1 N upward load reduces it to **16.04 µrad per µm**. This limit falls inside full contact. At lift-off, the centre of pressure has already shifted 6.838 mm on each pad. The maximum shifts compatible with friction are only 2.500 and 2.250 mm. The CSV reports the separation of the two centres, twice the single-pad shift in the independent answer.

## Sensitivity to vertical load

Choose a hypothetical 1.10 µm level compression and 19.05 µrad tilt. Balancing the normal couple requires peak vertical traction of 0.48591 N per pad at zero load. The limiting vertical load is **0.02818 N**. With a 0.1 N load the more heavily taxed pad would need 0.53591 N, above its 0.5 N capacity. The compression here specifies an illustrative pad stiffness. The measured numerical overlap gives no calibration for it.

## What happens after sliding

A static solution only shows that admissible tractions exist. The 2θ* decrement per half-swing in section 5 assumes fixed geometry, full contact, a single rotational degree of freedom and a constant opposing friction moment. Both pads must slide in opposite directions to supply that full moment. A loaded plate need not do so. At 5 µm/s upward translation and 1 mrad/s pitch rate one face is momentarily stationary. At 20 µm/s upward translation and the same pitch rate the two slip speeds are +25 and +15 µm/s. Equal sliding forces then act downward and their pitch moments cancel. Even in the ideal oscillator, an outward turning point at 1.25 times the limiting tilt returns to 0.75 times that limit, inside the band. Neither a stop at the edge nor a return to level follows in general. The actual resting angle and wake transient require the motion history.

## Included tables

[expected.csv](expected.csv)

Assisted by Codex
