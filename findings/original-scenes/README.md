# PhysX #577 · Back to the three original plates

Assisted by Codex

**The wrong face explains the original ejection.** On the 10 mm scene the stock and V5 recorded states agree for all 135 frames before frame 135. The GPU trace had a valid closest pair 0.991424 mm apart. The original clipping path chose the opposite face, effectively adding the full plate thickness to the supposed penetration. The solver received a report of 10.99143 mm of overlap. Ranking the faces by distance magnitude restored the near face in the isolated trace.

| Reporter scene | Stock peak plate movement | Geometry V5 peak plate movement | Recorded states and contacts |
|---|---:|---:|---|
| 9.99 mm | 0.00545 mm | 0.00545 mm | Both streams identical |
| 10.00 mm | 1,870.41759 mm | 0.00088 mm | First state difference at frame 135 |
| 10.01 mm | 0.00671 mm | 0.00671 mm | Both streams identical |

[Recorded results](originals.csv) show the archived RTX 3090 results for the three supplied USDA files, each run for 500 steps of 4 ms. We rechecked scene hashes, observed GPU modules, all 3,000 frame records, contact streams and peak movement. The stock and V5 executables have different hashes. The separate native geometry comparison swaps GPU modules under each of two unchanged executables and also prevented all six launches. That comparison uses reconstructed scenes and adds tilted starts.

**Why we kept going.** The first small change also corrected all three supplied scenes but delayed a different corner hit by 6.5 ms. The later geometry work recovered its timing. In another moving corner case at 250 µs the first response stays on frame 118, yet peak overlap in the first 60 ms rises from 1.662 to 3.537 µm. The next geometry check is to locate where those trajectories diverge and whether the changed contacts are justified. That is a separate question from the ejection.

The reduced solver experiments cover genuine impacts, overlap recovery and sustained grip. They are useful regression tests. Their results do not establish a need to change the solver to correct the wrong face. Keep geometry, rotation, sleep and solver candidates independently testable. No general fix has been certified.

The supplied scenes are identified by digest only. See the [geometry comparison](../corner-refresh/README.md) for the recorded stock and V5 outputs.
