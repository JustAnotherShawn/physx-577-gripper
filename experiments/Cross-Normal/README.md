# The first contact normal rotates with the plate

[Experiment index](../README.md) · Historical simulation notes · Cross-Normal

PhysX 577 simulation.

Across all six CPU approaches the first reported pad normal begins parallel to the stationary jaw face, then **rotates with the plate**. The other pad starts parallel to the plate and stays there. Transporting each first report by the change in plate rotation predicts every subsequent report to within 0.195 µrad across 1,106 pad calls through 225. The geometry does not support the resulting first-pad slope. The direction is consistent with caching a jaw normal in plate coordinates. Output alone cannot establish the internal mechanism.

## Surface and edge tests

Each reported convex hull has eight corners, six axial faces, identity shape pose and unit scale. The jaw rotations are identity. The plate’s broad faces are at local Z = 2 and 12 mm, local X extent ±151 mm, Y extent ±106.5 mm. The pads have Y extent ±28 mm and Z from −71.5 to +5 mm locally. Their upper world edge is 140.03 mm. The plate bottom is near 99 mm. Only about 41 mm of their respective heights overlap.

Use the incoming pose from the previous POST and orient all directions toward +X. Compare the signed XZ angle of each direction with the flat jaw (zero) and the plate (negative local Z axis in world coordinates). Values below are µrad. The last column gives the full 3D angular distance from the first pad report to the closest of six box face axes and up to nine nondegenerate edge cross candidates.

| Start, call | Mode | Plate | Left | Right | Nearest box axis error |
|---|---|---:|---:|---:|---:|
| +0.30°, 173 | off | 180.22 | 5416.30 | 180.24 | 5236.08 |
| | whole | 155.35 | 5391.32 | 155.27 | 5235.97 |
| −0.25°, 184 | off | 128.89 | 128.81 | −4234.57 | 4234.57 |
| | whole | 114.72 | 114.68 | −4248.69 | 4248.69 |
| −0.30°, 189 | off | 130.66 | 130.71 | −5105.22 | 5105.22 |
| | whole | 111.60 | 111.46 | −5124.47 | 5124.47 |

A separate point test allows any nonnegative combination of faces at a local edge or vertex. I grant each object its main face even with separation or penetration and add any adjacent face within 100 µm in the tangential coordinates. I project the outward direction onto this cone separately for each body, reversing the direction on the opposite body. At each of the 24 first-pad points in the six rows, **at least one body rejects the direction by over 4.23 mrad**. At the upper pair the jaw top may help, but the plate is about 41 mm from its bottom edge. At the lower pair the plate bottom may help, but the jaw contact is over 35 mm from either Z edge. The jaw’s Y edges cannot supply Z slope. The minimum such discrepancy on the first pad across 146–225 was 3.266 mrad. This is a geometric support test, independent of the wider Coulomb friction cone. A speculative or penetrating clipped manifold need not have a unique exact common support direction. These measurements quantify the approximation.

## What the direction contributes

Signed impulses on the plate. Z columns in µN·s, pitch columns in µN·m·s. The normal pitch impulse splits into horizontal force times height (rZ JX) and vertical force times lateral offset (−rX JZ) about the entering COM. The angular total also includes nominal damping and residual. The final column gives the exact oriented-box penetration after each call in µm.

| Start | Mode | Normal Z | Friction Z | ΔpZ | Horizontal pitch | Vertical pitch | Friction pitch | ΔHy | Overlap |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| +0.30° | off | 22.867 | 264.580 | 287.447 | 20.926 | 0.120 | −16.846 | 4.121 | 0.385 |
| | whole | 20.853 | 216.901 | 237.754 | −66.448 | 0.110 | −19.215 | −85.634 | 1.613 |
| −0.25° | off | 15.292 | −7.630 | 7.663 | 4.263 | −0.071 | −18.421 | −14.285 | 0.449 |
| | whole | 16.514 | 34.559 | 51.073 | −44.523 | −0.078 | −19.778 | −64.436 | 1.236 |
| −0.30° | off | 20.136 | 139.344 | 159.480 | −58.737 | −0.096 | −19.821 | −78.720 | 1.437 |
| | whole | 22.668 | 382.009 | 404.677 | −2.743 | −0.110 | −21.299 | −24.220 | 0.458 |

At fixed normal magnitudes and points the total normal Z would be zero using the jaw faces, or between −0.086 and +0.165 µN·s using the plate faces. This demonstrates appreciable upward bias in the reported normal impulses. The direct vertical contribution to pitch is tiny. The dominant paired pitch difference comes from **redistributed horizontal impulses**. At +0.30° the right centre of impulse moves from 101.82 mm to 140.03 mm. The change of arm contributes −138.46 µN·m·s and the change of horizontal impulse +51.53 on that side. This uses the exact symmetric product difference. At −0.25° the right centre moves 107.00 → 134.04 mm. At −0.30° the right centre stays near 140.016 mm and its larger horizontal impulse contributes +55.42 µN·m·s. All comparisons have different incoming states. The fixed-magnitude projections omit changes to constraints, impulse distribution, sliding and feedback.

## Approach and tangential motion

First reports were on 128, 128 and 129 for −0.30°, +0.30° and −0.25° respectively. The flat first normal correctly contributed zero vertical impulse at first positive support (136, 136, 137). Through 145 that pad contributed just 1.08–1.18 µN·s vertically. Both pads supported from 146. From 146 to just before the selected event the combined normal Z summed to +602, +671 and +910 µN·s for +0.30°, −0.25° and −0.30° respectively, within 1 µN·s between modes. Fixed magnitudes along plate faces give only +12 to +19 µN·s. Friction already differs substantially. At +0.30° over 146–172 its vertical impulse was −2419.72 off versus −2098.27 whole. The plate entered 173 at −483.22 versus −225.79 µm/s vertically. The shared normal discrepancy is present well before the different settling outcomes.

I projected relative velocity at each reported friction site onto world Z and the normalized projection of Z into the reported tangent plane. I also transported a common site with both bodies across the call and compared the projections of that relative displacement. At +0.30° whole 173 one left site enters at −14.79 µm/s along Z versus −5.41 along the tilted tangent. Across the call its relative movement is +750.77 versus +782.11 nm. The maximum first-pad change among the six event rows is 9.39 µm/s on entry and 37.80 nm in displacement. On earlier supported calls this reached 64.31 µm/s and 216.92 nm on that pad. Near cancellation makes this relevant even where the vertical component of the normal is small. These are geometric slip proxies, subject to endpoint pose precision and reversal within the call. They cannot establish the solver’s instantaneous slip or work.

The original analysis used the following four larger tables, which are omitted here.

- calls.csv gives gaps, incoming and outgoing motion, impulse and angular balance.
- pads.csv gives world directions, transport error, impulse centres and fixed-magnitude alternatives.
- points.csv gives contact edge margins, signed separations and cone errors.
- slips.csv gives entry velocities and transported relative displacements at friction sites.

The included windows.csv and pairs.csv give interval sums and the two-term arm decomposition.

Maximum absolute Z impulse residual was 0.00171 µN·s. Pitch residual after nominal damping stayed below 0.0014 µN·m·s on the six event calls, but reached 0.4764 at −0.25° off 138. Callback moment arms are a reconstruction. The audited runs change friction starting errors and have no isolated change to manifold normals. A useful next test would preserve control histories and vary only how the initially jaw-aligned normal is transported, measuring both initial impact and subsequent redistribution.

## Included tables

[pairs.csv](pairs.csv) · [windows.csv](windows.csv)

Assisted by Codex
