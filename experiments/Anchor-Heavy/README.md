# The slide and stop pass, but the plate still rotates on release

[Experiment index](../README.md) · Historical simulation notes · Anchor-Heavy

All nine CPU histories met the predeclared impact, capture, sliding, braking and release checks. **The +0.30° start still had a rotational regression.** Tracking relative motion from first approach through release nearly doubled its braking pitch-rate RMS, from 18.85 to 36.57 µrad/s. The plate was already spinning faster before the jaws opened. The release check tests when support ends and whether the plate responds freely. It places no limit on this spin.

## What changed

The plate received +1.2 N along Z on calls 250–299, then braked between closed jaws on 300–309. The jaws opened on 310. Each call took 4 ms. Off retained the original friction starting error. Early tracked displacement from a shared initial material point on CPU through 249 and reverted at 250. Whole used that calculation from the approach through call 499. The velocity response and friction limits remained active.

| Initial pitch | Mode | Loaded RMS | Braking RMS | Rate at 309 | Pitch at 499 in degrees |
|---|---|---:|---:|---:|---:|
| −0.30° | Off | 3.31 | 2.15 | +1.56 | +0.000005 |
| | Early | 60.51 | 2.04 | −1.15 | +0.000005 |
| | Whole | 59.42 | 2.09 | −1.90 | +0.000005 |
| +0.30° | Off | 319.98 | 18.85 | −5.15 | +0.000005 |
| | Early | 91.10 | 32.74 | +35.56 | +0.000865 |
| | Whole | 91.26 | 36.57 | +40.12 | +0.000855 |
| −0.25° | Off | 21.21 | 2.08 | −1.16 | −0.000005 |
| | Early | 69.44 | 2.02 | −0.73 | +0.000005 |
| | Whole | 69.50 | 2.05 | −1.16 | +0.000005 |

Rates are world Y angular speeds in µrad/s. The RMS columns cover calls 250–299 and 300–309. Both negative starts developed more rotation during loading, despite similar braking rates. The largest absolute loaded rate in every CPU case occurred on 250.

## When the release difference appeared

At +0.30° the whole run entered 309 at −18.44 µrad/s. Normal and friction angular impulses were +0.58203 and −0.02961 µN·m·s. The plate ended that call at +40.12 µrad/s and the opening call at +40.10. The off run ended the same calls at −5.15 and −5.17. Normal impulses were zero on 310 in every CPU case. A small tangential impulse remained.

In the earlier **ANCHORSLIDE** test with the same 1.2 N load, switching only on 250–309 raised +0.30° braking RMS to 36.08 µrad/s and left −0.000845° at 499. Switching only on 300–309 left the result near off at 18.85 µrad/s and +0.000005°. Here, early already reached 32.74 µrad/s and +0.000865° after reverting at 250. The history before loading matters. Similar RMS values can accompany opposite final tilts.

In **ANCHORSTART** with the lighter 0.9 N pulse, whole reduced the +0.30° post-load RMS from 341.66 to 3.69 µrad/s and left −0.000005° at 499. The heavier pulse produces sustained sliding. Every one of the 720 CPU friction sites per mode on 250–309 was newly selected and at its nominal limit. Whole changed 715 starting vectors in that interval. There were no retained pairs during sliding or braking, so this interval cannot test how well the method preserves an old anchor’s displacement.

## Impact, support and energy

All 18 histories matched their lighter ANCHORSTART counterparts through 249. First positive support on each jaw was unchanged from off. Both jaws first supported the plate together on 146, with no subsequent awake dropout before loading. Peak plate kinetic energy through 249 changed by less than 0.01%. The earlier settling overlap regressions repeated. Peak depth rose by 0.490 µm at +0.30° and 0.166 µm at −0.25°, and fell by 0.580 µm at −0.30°.

Across the nine CPU histories, loaded Z travel was 3.23023–3.23078 mm and end speed was 32.2915–32.2950 mm/s. The contact impulse opposing the applied 240 mN·s was 199.9540–199.9584 mN·s. The largest absolute Z momentum discrepancy over the load interval was below 0.251 µN·s. Braking took a further 645.64–645.76 µm and left 0.0406–0.0444 mm/s at 309. Both pads supported the plate on all 60 held calls, with peak overlap below 0.657 µm. All free pulses passed.

Measured mechanical loss was 3.2298–3.2305 mJ while loading and 0.6465–0.6467 mJ while braking. Friction work from the mean endpoint velocities was about −3.229 and −0.647 mJ respectively. These estimates omit contact storage and cannot establish passivity or determine the correct physical tilt.

## Controls and replay

One host used the retained seven ANCHORREAD CPU libraries and checked ROT V5 GPU module. Off reproduced ANCHORSLIDE off byte for byte. The CPU intervention left all nine GPU histories unchanged. Early and whole matched through 249, including the incoming state, geometry, sites and preparation operands at 250. Their outputs first differed on 250. The trace audit checked 1,970 off records and 1,914 each for early and whole, with no unresolved sites or missing awake reports.

## Included tables

[anchorheavy_cases.csv](anchorheavy_cases.csv) · [anchorheavy_predictions.csv](anchorheavy_predictions.csv) · [anchorheavy_windows.csv](anchorheavy_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [prefix.csv](prefix.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
