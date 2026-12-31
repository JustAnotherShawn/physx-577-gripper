# A rotated contact changes friction far more than overlap at the +0.30° crossing

[Experiment index](../README.md) · Historical simulation notes · Normal-Turn

At +0.30° on CPU call 173, replacing the first jaw's emitted normal for 4 ms with the current plate face reduced the plate's vertical momentum gain from 237.75 to 84.63 µN·s. Of the 153.12 µN·s reduction, 20.83 came from the vertical component of the normal impulse and 132.30 from friction. The larger overlap after that call was still 1.613 µm. Changing the direction at that instant left the plate crossing level and the opposite corner overlapping.

## Six matched comparisons

Off is the ANCHORSTART whole baseline. Each comparison uses the identical incoming state, contact sites and reported separations on both pads. Only the emitted direction on the first jaw to touch changes at the selected call. Its friction basis and solved impulses can respond. Each row below gives trial minus off. Positive vertical is upward. The last column uses the larger post-call overlap reconstructed from the stored poses, in nanometres.

| Start | Call | Direction | Normal Z change in µN·s | Friction Z change in µN·s | Measured plate momentum change in Z in µN·s | Depth change in nm |
|---|---:|---|---:|---:|---:|---:|
| −0.30° | 189 | Jaw | −22.27 | −7.45 | −29.72 | +0.63 |
| −0.30° | 189 | Plate | −22.75 | −7.56 | −30.31 | +0.62 |
| +0.30° | 173 | Jaw | −21.45 | −131.81 | −153.26 | −2.38 |
| +0.30° | 173 | Plate | −20.83 | −132.30 | −153.12 | −0.07 |
| −0.25° | 184 | Jaw | −16.05 | +16.20 | +0.15 | +1.08 |
| −0.25° | 184 | Plate | −16.48 | +16.61 | +0.14 | +1.08 |

At −0.25° friction almost exactly compensated for the reduction in normal Z. At +0.30° friction amplified it, accounting for about 86% of the reduction for the plate choice. The opposite signs rule out a universal conversion from the normal's vertical component to net acceleration. Reorienting the original impulses at fixed magnitude predicts the change in normal Z to within 0.002 µN·s in all six cases. For the pitch impulse of the normal forces, the redistribution of magnitudes matters more. See redistribution.csv. These are decompositions of the measured endpoints. They do not establish which solver iteration changed the response.

## Later motion

All six passed the declared event and load criteria. Both pads supported the plate through the 0.9 N load and until opening. Opposition over calls 250–299 ranged from 180.014 to 180.021 mN·s, and maximum Z travel through 309 stayed below 0.022 µm. The last positive support was on 309 and the free pulse passed. The initial capture and peak energy checks passed, though the initial impacts precede these interventions.

The +0.30° plate change increased RMS pitch rate during load from 66.09 to 142.63 µrad/s and on 300–309 from 3.69 to 44.01 µrad/s. The jaw change also worsened both intervals to 76.66 and 10.44 µrad/s. At −0.30°, both choices reduced post-load rocking but increased RMS pitch rate between the crossing and call 249. A lower vertical impulse alone is a poor success criterion.

## Limits and verification

The 18 direction records, 5,798 anchor rows, incoming histories, unchanged off log and all GPU controls were checked.

These measurements isolate one CPU call per start in a diagnostic build. They do not establish passivity, the appropriate direction at every contact point, or the effect of correcting the direction from first approach. The separate Normal-Axis calculation shows that the deepest feature changes during all three crossings. The differences below a few nanometres describe logged pose reconstruction, with no claim of physical precision at that scale. The remaining tests include sustained intervention, pressure transfer inside the call, overload, genuine impacts and broader regressions. Neither choice qualifies as a fix.

## Included tables

[direction.csv](direction.csv) · [normalturn_cases.csv](normalturn_cases.csv) · [normalturn_predictions.csv](normalturn_predictions.csv) · [redistribution.csv](redistribution.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
