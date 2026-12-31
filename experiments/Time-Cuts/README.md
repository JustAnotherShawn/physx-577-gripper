# What changed when we split the catch?

[Experiment index](../README.md) · Historical simulation notes · Time-Cuts

**The same 64 position steps gave different outcomes when grouped into separate scene calls.** In the −0.30° case, even a single extra boundary removed the previously detected inconsistency between plate travel and exit momentum on CPU and RTX. That means the test no longer excludes the motion. It does not establish that the motion is right.

All four launch manifests checked, the unmodified schedule matched the earlier control log and all three traces byte for byte, and the histories matched through 145. Only logical interval 146 changed. The initial tilt, 4 ms duration, total position passes and 62.5 µs internal step stayed fixed.

| Calls over 4 ms | −0.30° CPU excess | −0.30° RTX excess | CPU accumulated left shear at exit, mN·s | Histories losing two-sided support |
|---|---:|---:|---:|---:|
| 1 | +6.93 | +5.41 | +1.245 | 0/6 |
| 2 | −14.44 | −14.10 | −1.134 | 0/6 |
| 4 | −10.03 | −13.50 | −0.794 | 0/6 |
| 8 | −12.23 | −12.10 | −0.836 | 3/6 |

Positive rules out the stated contact model. On CPU at −0.30° the unsplit left shear went from −1.379 mN·s to positive after the right started pushing. All split versions kept its cumulative sign. A previous increase to 32 velocity passes at the end alone had left the original contradiction intact.

## Where eight calls went wrong

On CPU at +0.30° and RTX at both ±0.30°, both jaws pushed in piece five (504). For all three remaining pieces one jaw delivered zero normal impulse. The gap on that side grew from 0.50–0.61 µm to 12.11–12.83 µm. Both bodies were awake. This is a measured opening, not proof that the contact should have persisted. The capture screen flags it for investigation. The plate remained held later.

In the mirrored exploratory test on CPU at +0.30°, piece five alone has a positive excess of 2.067 µN·m·s even though the whole interval scores −13.035. Its height change from rounded poses is −0.01626 µm, versus +0.05697 µm internally. That discrepancy exceeds the nominal 60 nm allowance. Substituting the internal Z travel reduces the local excess by 1.816 to about +0.251 with the same allowances and unchanged X. Whole-interval rounding differences also compound across cuts. Treat this piece as a lead pending a complete internal check.

## Later motion

All 24 histories passed the impact timing, energy, overlap change, later support, load, hold travel, release timing and free pulse screens. Opposing load impulse was 179.996–180.029 mN·s and peak hold travel stayed below 0.925 µm. These thresholds do not protect alignment. On RTX at +0.30° the two-call final pitch reached −0.008635° versus +0.000884° in the control. At −0.25° the four-call final pitch reached +0.007974° versus +0.000014°. The eight-call RTX −0.30° case reached −0.010205°. No schedule is proposed as a fix.

The next comparison should isolate what happens just before and during the second jaw's arrival. Check the contact impulses and relative speeds within piece five, separating physically permitted unloading from revision of earlier motion. Scene boundaries also refresh drive and contact data and introduce rounding. This experiment does not identify one of those mechanisms on its own.

## Included tables

[metrics.csv](metrics.csv) · [metrics_windows.csv](metrics_windows.csv) · [segments-total.csv](segments-total.csv) · [segments.csv](segments.csv) · [timing.csv](timing.csv) · [timing_parts.csv](timing_parts.csv)

Assisted by Codex
