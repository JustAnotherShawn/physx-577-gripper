# The larger wake rotations follow rigid rocking closely

[Experiment index](../README.md) · Historical simulation notes · Wake-Physics

A CPU grip initially tilted +0.30° woke spinning much faster after we let the original swing continue for 14 extra steps. The delayed grip had stopped at −204.33 µrad. Starting from that tilt, an independent rigid-contact calculation gave +18692 µrad/s after 16 ms. PhysX gave +18725 µrad/s, about 0.18% higher. The earlier sleep had stopped the same plate near level, at −6.66 µrad.

The two new GRIPBIAS GPU starts also showed large rotations with the original sleep timing. Both were within 0.41% of the rigid prediction at each 4 ms endpoint before the first passage through level.

| Original schedule | Pitch before wake, µrad | Time, ms | Rigid Y speed, µrad/s | Measured Y speed, µrad/s |
|---|---:|---:|---:|---:|
| GPU GRIPBIAS −0.30° | +125.09 | 12 | −14078 | −14078 |
| GPU GRIPBIAS +0.30° | −128.55 | 12 | +14045 | +14052 |
| GPU GRIPBIAS −0.25° | −19.05 | 4 | +4709 | +2999 |

The smaller tilt missed by 36%. The delayed CPU negative start missed by 57%. Even the large CPU case with close angular agreement had a vertical speed of 25 µm/s at 16 ms versus 73 µm/s calculated. Agreement in one component does not validate friction or the complete trajectory. The useful distinction is between a plausible restoring rotation after wake and how the simulation chose a resting pose in the first place.

## Assumptions and checks

This retrospective reference uses the measured sleeping pitch and centre height, projects onto an ideal planar configuration with both edges just touching and sets all velocities to zero. It discards lateral tilt and penetration, recentres the jaws and adjusts half-opening and plate X to seat both contacts. reference.csv records those adjustments. The initial state differs from the solver's saved state.

The equations are the earlier SEATED model with a 1.24 kg plate, inertia 0.009434744 kg m², mirrored sliders with 0.053 kg generalized mass, stiffness 400 N/m, damping 80 N·s/m, angular damping 0.05/s, friction 0.5 and a +0.1 N vertical load. Mirror negative tilts. Both contacts slide in opposite directions on this small-angle branch. The script checks initial acceleration directions, slip signs, positive normals, energy closure and agreement after halving the integration step. It stops at level, before a new contact set is required. For crossings sooner than 4 ms there is no complete endpoint to compare. Normal columns compare instantaneous reference forces to interval averages.

## Included tables

[before_level.csv](before_level.csv) · [reference.csv](reference.csv)

Assisted by Codex
