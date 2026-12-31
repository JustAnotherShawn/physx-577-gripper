# Removing the load while the jaws are still closed excites pitch in this grip

[Experiment index](../README.md) · Historical simulation notes · Hold-Through

On the +0.30° CPU start, delaying removal of the 0.9 N vertical load by 40 ms reduced RMS pitch rate from **341.66 to 28.45 µrad/s** during the final ten clamped calls. Final pitch improved from −0.00858° to −0.00095°. Both measurements passed the advance predictions. Opening occurred on call 310 in both histories, with zero commanded plate load. The difference in spin was present before opening.

| Start and solver | RMS rate before | RMS rate with load held | Final pitch before | Final pitch with load held |
|---|---:|---:|---:|---:|
| CPU −0.30° | 362.63 | 47.65 | −0.002526° | −0.000980° |
| CPU +0.30° | 341.66 | 28.45 | −0.008583° | −0.000951° |
| CPU −0.25° | 139.50 | 35.37 | −0.001792° | +0.000951° |
| ROT GPU −0.30° | 146.45 | 27.50 | +0.000077° | +0.000956° |
| ROT GPU +0.30° | 124.22 | 38.02 | +0.000884° | +0.000942° |
| ROT GPU −0.25° | 5.16 | 12.43 | +0.000014° | +0.000024° |
| GRIPBIAS GPU −0.30° | 7.48 | 5.07 | +0.000019° | +0.000010° |
| GRIPBIAS GPU +0.30° | 9.76 | 7.09 | +0.000005° | +0.000005° |
| GRIPBIAS GPU −0.25° | 7.16 | 5.38 | +0.000019° | +0.000010° |

Rates in µrad/s include calls 300–309. All three ROT GPU final angles worsened in magnitude, despite lower RMS rates in two cases. A lower average rate need not mean less spin at the instant of release. On ROT −0.30°, for instance, the rate at 309 grew from +9.25 to +21.82 µrad/s. The CPU histories repeated exactly across modules. Every trajectory matched its own NEARSPREAD history through 299.

## What else changed

The added 36 mN·s of external impulse met 35.990–36.010 mN·s of opposition. Each vertical momentum residual was under 0.0012 µN·s. Both pads remained loaded on all 60 hold calls. Peak Z excursion stayed under 0.981 µm and peak hold overlap under 0.660 µm. Each final positive normal impulse occurred on 309. At 310 a small tangential impulse of 0.674–0.690 µN·s remained. All independent free pulse tests passed.

The energy budget for 300–309 ranged from an apparent 0.138 µJ gain to a 0.220 µJ loss. Sampling load work at endpoints instead of using displacement changed it by up to 0.836 µJ. Passivity is unresolved. These are distinct physical load histories. This control locates when the response changes and does not establish the correct response to removing a real load. A separate CPU experiment keeps the original external load and changes only how the solver treats the starting mismatch between friction anchors.

## Included tables

[holdthrough_cases.csv](holdthrough_cases.csv) · [holdthrough_predictions.csv](holdthrough_predictions.csv) · [holdthrough_windows.csv](holdthrough_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [work_signs.csv](work_signs.csv) · [work_windows.csv](work_windows.csv)

Assisted by Codex
