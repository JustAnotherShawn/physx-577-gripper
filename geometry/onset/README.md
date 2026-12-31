# Original 10 mm plate at the first loaded step

Assisted by Codex

**PLANAR046 avoids the stock error at frame 135. A very similar signature returns at 250.** The 0.10 N vertical load begins on that step. Just before it, the two jaws overlap the plate by about half a micrometre each. PLANAR046 reports 9.99955 mm of overlap and the plate exits that step moving sideways at −1.06786 m/s. Its exit geometry already has a real, large overlap on the left. That later overlap cannot justify the earlier reported depth.

| Arm and step | Entry left / right, µm | Reported minimum, µm | Exit left / right, µm | Sum of impulse magnitudes, N·s |
| --- | ---: | ---: | ---: | ---: |
| Stock 135 | +991.421 / +991.418 | −10991.43 | −10569.25 / +8800.00 | 1.32460 |
| PLANAR046 and V5 135 | +991.421 / +991.418 | +991.41 | +872.411 / +872.406 | 0 |
| PLANAR046 250 | −0.457 / −0.546 | −9999.55 | −11563.14 / +7811.54 | 1.32414 |
| V5 250 | −0.457 / −0.546 | −0.54 | −0.507 / −0.506 | 0.007997 |

## First observable differences

Stock and PLANAR046 use the same host. Their STATE and LOAD rows match through 134. At 135 stock reports five points with +X normals. Converting their logged local positions back to world with the post-step plate transform puts all five within 0.03 µm of x = +5 mm. Four have depths near 10.99142 mm, consistent with spanning the 0.99142 mm left gap plus the 10 mm plate thickness. The fifth has positive separation. PLANAR046 puts four points at x = −5 mm and four at +5 mm. All eight have positive separation and zero impulse.

PLANAR046 and archived V5 have identical printed STATE and LOAD rows from 0 through 249, all 224 BITS rows and all 104 initial CONTACT rows. Entry to 250 has plate position (7.00063, −0.00032, 249.99999) mm, zero printed plate velocity and spin, and jaw coordinates (4.99892, −5.00009) mm. The quaternion also matches. Joint velocities and the internal contact cache at 249 are unavailable. The first recorded difference is at 250. PLANAR046 has five positive-X normals and no negative-X normals. V5 has four in each direction. V5 exits with X velocity −0.00000627 m/s versus −1.06785524 m/s for PLANAR046.

## Where the 9.99955 mm value comes from geometrically

The plate's local Z axis runs through its thickness. Project each jaw's inward rectangle into the incoming plate frame and clip it to the finite plate XY footprint. At each projected position let d be separation from the near plate face, positive for clearance, and t the cooked thickness. Measuring to the opposite face with its reversed outward normal gives −(t + d). For the left jaw that hypothetical projection spans −9999.556 to −9999.543 µm. It contains the observed −9999.55 µm. For the right it spans −9999.467 to −9999.454 µm.

The numeric match is a diagnostic. No individual point positions, selected face indices, cache state or solver visits were printed at 250. The V5 executable differs from the stock and candidate executable, although the archived source and initial words match. The records show when the outcomes diverge. They cannot establish the exact internal branch, whether applying the force or waking the bodies is sufficient, or whether every jaw reacted on either step.

## Reproduction

Run `python3 -B witness.py` here. It checks the three original log digests, uses `../loads/geometry.py`, and regenerates `witness.csv`. The script reads `../stock/regression`, `../streams/regression` and `../loads/fixtures/v5/`. No simulation is run.

The signed gaps use the full box separating-axis family. Negative values are minimum translation depths. The positive distances in the table also have a matching finite-face projection, giving the closest distance. Frame 135 uses the recorded binary32 poses. Frame 250 uses rounded STATE positions and joints plus LOAD quaternions. The prismatic jaw reconstruction uses −q as world X and the original fixed rotation, Y and Z. It is checked against every available binary32 pose from 99 through 141. Treat last digits at frame 250 as estimates. The CSV keeps the face-normal projection separate from the closest gap, which matters when a projection falls outside the plate after launch.
