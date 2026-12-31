# The right pad changes support while its two edges retain different correction gains

[Experiment index](../README.md) · Historical simulation notes · Push-Path

At +0.30° on CPU call 173, the upper edge of the right jaw entered with about 5.83 µm clearance. The lower edge already overlapped by 0.53 µm. Both edges became overlapped during the 4 ms call. The upper rows kept the gain assigned while clear, approximately 16,000 per second. The lower rows kept 4,000 per second. At visit 63 the upper positive-Y row's projected overlap was 1.487 µm. It requested 23.79 mm/s of separation. At the other gain the same projected overlap would request 5.95 mm/s. Those numbers are velocity targets. They are neither measured speeds nor the result of rerunning the solve.

This identifies a testable difference in the force calculation. The recorded arithmetic agrees exactly with the implementation. The data do not establish which correction law best preserves real contact, or whether changing that gain helps the overlap.

## What happened inside the crossing

Visits are indexed from zero. Each position pass integrates 62.5 µs. Visit 64 revises velocity after the pose has been integrated. The incoming row gap is the solver's projected separation. The impulse estimates are accumulated per band on the right jaw, after the indicated visit. These are successive revisions within one solve.

| Visit | Lower gap in µm | Upper gap in µm | Lower impulse in mN·s | Upper impulse in mN·s |
|---:|---:|---:|---:|---:|
| 0 | −0.521 | +5.843 | 0.054 | 0 |
| 50 | −0.519 | +0.161 | 2.775 | 0 |
| 51 | −0.520 | +0.043 | 2.796 | 0.034 |
| 52 | −0.497 | −0.052 | 2.780 | 0.097 |
| 57 | −0.390 | −0.481 | 2.225 | 0.841 |
| 60 | −0.583 | −0.954 | 1.341 | 1.986 |
| 63 | −0.858 | −1.487 | 0 | 3.780 |
| 64 | −0.888 | −1.600 | 0 | 3.823 |

At visit 51 the upper row was closing at 2.087 mm/s. It would use up its remaining 0.043 µm during the next position increment. It received a positive impulse before projected overlap. By 57 the upper band had the deeper gap and by 60 the larger accumulated impulse. The solver tracked that transfer during the call. A row that starts clear retains its original coefficient even after its effective gap turns negative. The source chooses the coefficient at preparation in setupExtSolverContactStep and reads that stored value in solveExtContactsStep. The final velocity pass clips negative separation for the bias calculation. The independently clipped right upper gap at exit was −1.613 µm.

## Which friction anchor changed

On the left jaw in the original trial, the lower anchor first exceeded its friction allowance at visit 7. It requested 141.426 µN·s against a limit of 131.691 µN·s. It stayed limited through visit 64. With the plate direction selected it requested 112.813 against 131.910 on visit 7. Neither left anchor was limited on any visit with either replacement. The upper left anchor was never limited even in the original trial. That upper anchor nevertheless had the largest change in final vertical impulse. Both left anchors began with zero selected error.

At +0.30° the plate-direction change reduced the net upward friction impulse by 132.295 µN·s. Of that reduction, 89.540 had accumulated through visit 62, 18.638 came from the last position update and 24.117 from the velocity update. About 82% was already present before the velocity pass. The velocity pass cannot account for the current overlap. It did change the outgoing speed. The right gap and impulse lead switched on the same visits for all three alternatives.

At −0.30° the right band with the smaller gap changed at 49 and the larger impulse changed at 50. At −0.25° these changes occurred at 58 and 60. All three choices agreed on those visits. This observation supports separating the pressure transfer from the sensitivity of the friction response.

The three runs reproduced all three original logs and six original anchor and normal files byte for byte. All 12,870 new records paired into 6,435 jaw visits. Independent binary32 replay from each incoming state reproduced 25,740 normal impulses and 12,870 pairs of tangent impulses, all outgoing velocity components and every combined break flag. All 396 normal sites and 198 friction sites agreed with their callbacks. The largest measured vertical momentum residual was below 0.0005 µN·s across the tracked visits. The initial impacts, bilateral loading, last loaded call and first unloaded call are retained as controls. The 0.9 N load is applied in 64 substeps. All original GPU histories remain controls.

## Included tables

[friction-sites.csv](friction-sites.csv) · [normal-sites.csv](normal-sites.csv) · [tangent-pairs.csv](tangent-pairs.csv) · [tangent-slots.csv](tangent-slots.csv) · [tangent-totals.csv](tangent-totals.csv) · [visits.csv](visits.csv)

Assisted by Codex
