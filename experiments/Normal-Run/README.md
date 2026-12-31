# Changing the direction throughout approach moves the worst overlap to initial two-sided support

[Experiment index](../README.md) · Historical simulation notes · Normal-Run

At +0.30° and −0.25°, the largest pre-load overlap moved to call 146, the first call when both jaws carried positive pressure. The later spikes diminished. At −0.30° both trials made the pre-load maximum slightly worse. In all three starts the plate-face choice removed over 97% of the RMS vertical component of the normal impulse during settling, yet the RMS vertical impulse including friction increased. Correcting that component alone cannot account for the motion.

## Matched comparisons

All modes use the same shared-point friction calculation. Off is the pinned ANCHORSTART whole baseline. The diagnostic changes only the direction emitted from a guarded cached patch on the jaw that first touched. It checks on every CPU call. The jaw variant chooses the horizontal jaw face and the plate variant chooses the current plate face. Distances and positions are left as generated. All later effects can feed back through motion. The two impulse columns are RMS over calls 146–210 after summing signed vertical components across both pads on each call. Peak depth covers calls 0–249. Rates are RMS angular velocities about Y.

| Start | Direction | Normal Z in µN·s | Total Z in µN·s | Peak depth in µm | Call | Loaded rate in µrad/s | After load in µrad/s |
|---|---|---:|---:|---:|---:|---:|---:|
| −0.30° | Off | 21.426 | 165.78 | 0.857 | 145 | 50.48 | 29.07 |
| −0.30° | Jaw | 2.336 | 181.57 | 0.860 | 145 | 62.43 | 41.11 |
| −0.30° | Plate | 0.496 | 167.64 | 0.876 | 225 | 81.48 | 24.56 |
| +0.30° | Off | 21.522 | 223.84 | 1.613 | 173 | 66.09 | 3.69 |
| +0.30° | Jaw | 2.339 | 210.18 | 1.114 | 146 | 82.32 | 74.31 |
| +0.30° | Plate | 0.523 | 230.23 | 1.115 | 146 | 19.21 | 18.65 |
| −0.25° | Off | 17.901 | 152.30 | 1.236 | 184 | 50.10 | 28.28 |
| −0.25° | Jaw | 1.760 | 148.53 | 1.090 | 146 | 12.85 | 9.74 |
| −0.25° | Plate | 0.401 | 155.00 | 1.125 | 146 | 24.52 | 6.80 |

The isolated one-call NORMALTURN experiment had changed depth by less than 0.003 µm at +0.30° call 173. With the direction changed from approach, plate-face depth at that call fell from 1.613 to 1.052 µm. Its call 146 depth went from 1.112 to 1.115 µm. The earlier state matters, and the surviving peak already existed in the baseline. Overlap here is measured after each call. Substep extrema are unknown.

## The load exposes a history effect

The first eligible requests occurred on calls 132, 132 and 133 in table order. The jaw choice initially reproduced the existing vector exactly. Its first different vectors occurred on 137, 137 and 138. The plate vectors differed from the first eligible request, and plate motion first differed on 136, 136 and 137. The incoming geometry and pre-solve state matched at each first difference. Across all three modes there were **zero eligible replacements from call 250 onward**. Changes in rocking during the load on 250–299 and after removal on 300–309 therefore followed from earlier history. At ±0.30° the jaw choice delayed sleep from 230 to 244. The plate choice kept the original sleep schedule but still changed subsequent motion. The +0.30° final pitch magnitude with plate grew from about 0.000005° to 0.000860° by call 499.

All six trials met the declared predictions. First positive contact on each jaw and first simultaneous support were unchanged. Pre-load peak plate kinetic energy changed by less than 0.13%. All trials held two-sided support through the commanded load and unloading. Opposition to the +0.9 N load was 180.014–180.029 mN·s rounded outward, with loaded momentum residual below 0.009 µN·s in magnitude. Z travel through 309 was below 0.015 µm relative to the start of load. Last positive support remained at 309 and the free pulse passed. Separate momentum and work estimates are included. Endpoint agreement does not establish passivity within a call. Neither direction has passed the broader impact, overload and regression programme.

## Evidence

The run manifests, retained CPU core, four objects, executable, both callback symbols, ordered launches and retained GPU are checked. The full off log and all unchanged GPU histories match the original byte for byte. The trace and direction checks cover 5,854 anchor rows and 2,858 cached direction rows. The pose-specific guard is an experiment, not a proposed general engine rule.

## Included tables

[direction-windows.csv](direction-windows.csv) · [normalrun_cases.csv](normalrun_cases.csv) · [normalrun_predictions.csv](normalrun_predictions.csv) · [trace-windows.csv](trace-windows.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
