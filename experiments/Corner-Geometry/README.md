# A real crossing and a persistent contact direction

[Experiment index](../README.md) · Historical simulation notes · Corner-Geometry

The +0.30° whole peak is present in the cooked geometry. The upper right corner at positive Y enters call 173 with **5.834 µm of clearance**. The callback reports 5.843 µm. After the call, that corner is **1.613 µm inside** the jaw. The 174 contact report sees 1.612 µm of overlap and the plate ends 174 with 0.694 µm of overlap. All four corners were represented on 173. The deepest point moved from the bottom to the top of the pad.

## Timing of the three peaks

The table follows the positive-Y upper corner of the right pad. Distances are µm, positive clear and negative overlapping. The last column gives the deepest right-side gap after the call, which can occur at a different corner.

| Run | Initial pitch | Call | Enter | Report | Exit | Deepest exit |
|---|---:|---:|---:|---:|---:|---:|
| Whole | +0.30° | 173 | 5.834 | 5.843 | −1.613 | −1.613 |
| Off | +0.30° | 173 | 6.867 | 6.864 | −0.206 | −0.385 |
| Whole | −0.25° | 184 | 4.171 | 4.121 | −1.236 | −1.236 |
| Off | −0.25° | 184 | 4.750 | 4.705 | −0.397 | −0.449 |
| Off | −0.30° | 189 | 4.878 | 4.795 | −1.437 | −1.437 |
| Whole | −0.30° | 189 | 4.079 | 4.015 | +0.197 | +0.197 |

On +0.30° whole 173, both right top points received positive normal impulse despite entering clear. The negative-Y point received 3.021 mN·s and the positive-Y point received 0.802 mN·s. Neither lower point received normal impulse despite entering overlapped. The left side went from 0.584 µm overlap to 0.163 µm clear. The endpoint observations cannot resolve substep timing or establish overcorrection. Off already enters with different clearance and motion.

Across all 48 selected corners the largest absolute error against the entering clipped corner is 85.8 nm. Comparing the reported distances with the preceding call's entering face at the same reported Y,Z produces a worst miss of 4.53–6.69 µm per jaw here. This weighs against a simple one-call-old distance. It leaves a separate concern about **direction**.

## What persists

In all six histories the first jaw to report contacts supplies a jaw-aligned normal at call 128 or 129. Expressed in the plate frame, that normal stays within 0.20 µrad of the initial direction through the last available pre-load report. As the plate rocks, its offset from the geometric plate-face normal stays close to the initial pitch magnitude, 5.236 or 4.363 mrad. The other jaw begins on 139 or 140 with a normal already aligned with the plate face. Its normal also stays fixed in plate coordinates to 0.20 µrad.

At +0.30° whole 173 the left jaw's reported normal is 5.391 mrad from its face normal and 5.236 mrad from the plate face normal. The right normal agrees with the plate face to 0.084 µrad. The direction that departs from both faces occurs on the **opposite side from the peak** in this case. On the two negative starts it occurs on the right. This direction pattern is present in both off and whole.

A check using the stored-point model helps explain the smaller distance discrepancies. The four left contact sites on +0.30° whole 173 have an inferred tangential displacement of about 12–13 µm vertically since the first report of each site. Projecting that displacement onto the tilted normal contributes −65 to −72 nm. Using these persistent pairs reproduces all four reported separations within 2.37 nm. Across all 48 selected corners the same reconstruction is within 6.2 nm. The sites and their dates are inferred from public reports, without a direct manifold trace.

Holding each measured scalar impulse fixed, replacing the plate-face direction by the reported direction adds an upward plate component of 20.83 µN·s on the left in whole +0.30° 173. The corresponding right-side values are 16.48 µN·s for whole −0.25° 184 and 20.11 µN·s for off −0.30° 189. This isolates a projection effect. Friction and the scalar normal impulses can change if the solve is rerun. The comparison does not assign causation or establish which normal the solver should use.

## Source and replay

* `corners.csv` has all 6,240 corner rows for 120–249. For each jaw, the code clips the finite plate face in world space to the Y and Z extent of the jaw pad. It verifies that the two upper vertices are on the pad top and the two lower vertices are on the actual plate edge, near 99 mm here. Extending the plate face down to the physical pad bottom near 63.53 mm would overstate the lever arm. The corner sign denotes Y. Positions come from normalized double rotations of the logged binary32 poses, with PRE taken from the preceding POST. Distances are X-axis gaps. Reported contacts are matched one to one by minimum squared Y,Z distance. The local error evaluates the plate plane at the reported point, even when that point lies just outside the clipped polygon.
* `pairs.csv` has 1,560 jaw-call rows. A second calculation projects all eight cooked vertices of each body onto the 15 box axes and takes the largest signed interval gap. For overlapping boxes this gives the signed minimum separating translation. For separated boxes it is an axis gap. The clipped minimum and independent axis gap agree within 0.1 nm for the selected endpoints. `focus.csv` retains the twelve jaw calls in the table. The outputs are geometric reconstructions at the precision of the logged poses, not unrounded internal transforms.
* For the inferred persistent-pair calculation, the callback supplies plate point B. A new tracking interval begins after a missing report or a plate-local movement over 0.25 µm from the start of the interval, a matching tolerance chosen for this analysis. Use the initial B plus reported normal times separation to estimate the jaw site's Y,Z. The jaw slides only along X. Reapply the current jaw inner-face X and evaluate the dot product of A minus B with the reported normal. This test uses reported points and directions. Only the independent geometry calculation above is blind to callback geometry.

V5 sources under `physx/source/geomutils/src/pcm` support this interpretation. `GuPCMContactConvexConvex.cpp` 190–245 refreshes contacts and checks whether to regenerate. `GuPersistentContactManifold.h` 167–199 checks invalidation, 677–688 rotates the average local normal through body B, and 705–734 recalculates projected distance while retaining the local direction. `GuPersistentContactManifold.cpp` 716–735 emits transformed B points. `GuPCMContactGenUtil.h` 58–71 copies the point, direction and distance. A direct trace of both stored sites, their local normals and regeneration events would distinguish exact persistence from repeated equivalent generation.

## Included tables

The original analysis also used `corners.csv`, `pairs.csv`. Those tables are omitted from this selection.

[focus.csv](focus.csv)

Assisted by Codex
