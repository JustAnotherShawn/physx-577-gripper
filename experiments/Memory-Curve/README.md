# Half the displacement produced 99% of the change in impulse

[Experiment index](../README.md) · Historical simulation notes · Memory-Curve

The amount of remembered friction displacement matters, and so does how it is distributed across the pad. In this CPU experiment, changing both left friction errors by about 37 nm each produced 77% of the response to the full 149 nm change. At 75 nm each it was already 99%. All five intermediate tests fell outside the linear prediction band. **The largest change in impulse again came from the opposite pad.**

## Frozen comparison

The recipient was the −0.25° preclose history at 185. We kept the physical pose and velocities fixed. Two vertical components of the prepared left errors came from a matched control with different rounding of the preceding displacement. The fractions below apply to the difference between the original and donor values. First and second change only one component. A change to one alone is an artificial diagnostic and need not correspond to a possible rigid motion. None of these interventions is a proposed fix.

| Left fractions by slot | Linear prediction, µN·s | Observed, µN·s | Second right anchor alone, µN·s | Sum through 186, µN·s |
|---|---:|---:|---:|---:|
| 25%, 25% | +46.964 | +144.461 | +143.406 | −0.092 |
| 50%, 50% | +93.928 | +185.816 | +183.887 | −0.137 |
| 75%, 75% | +140.892 | +187.086 | +184.703 | −0.180 |
| 100%, 100% control | +187.856 | +187.856 | +185.196 | −0.182 |
| 100%, 0% | +93.928 | +137.810 | +136.024 | −0.132 |
| 0%, 100% | +93.928 | +129.394 | +129.511 | −0.046 |

These are changes in vertical impulse on the plate relative to preclose. The null scales the previous full effect by mean substitution fraction with a tolerance of 5% of full effect, about 9.393 µN·s. The two isolated responses sum to 79.347 µN·s more than the joint effect. The next call almost cancels the momentum change in every run. The plate still leaves 185 with 12.35 to 22.41 nJ more kinetic energy and 64.1 to 95.9 µrad/s less pitch rate. The mechanical ledger shows less loss on that call. There is no evidence here of a sustained launch from this mechanism.

## Why the response bends

The second right friction anchor started from the same prepared error in every run. In preclose, it first went below its friction limit late in the solve at visit 60. The quarter and single-slot changes delayed this to 63. From half to full it stayed capped through 64, the velocity-only visit. Equal static and dynamic coefficients make this a change in the slope of the response. A discontinuous physical impact cannot be inferred from the cap crossing.

At visit 60 the original proposed magnitude was 3.976 µN·s below the limit. With that row's other inputs frozen, solving for the nearer intersection of its vertical proposal with the friction disk gives a shift of just +1.803 nm in projected relative motion. Exchanging only this linear term at that visit switches the cap decision in both directions for every intervention. Over visits 55–64 the same operation explains both directions in 18 of 24 changed decisions. Other inputs matter too. These independent recalculations hold incoming velocity, angular travel, previous impulses, the other tangent and normal budget fixed. They do not propagate the changed row into a later solve.

## Checks and limits

The three control runs reproduce the MEMSWAP histories and all four streams exactly. Across eight launches all 24 GPU controls and the unaffected CPU cases match. All 118,560 normal rows and 59,280 friction pairs matched the observed updates. All six substitutions passed the paired impact, energy, overlap, hold, opposition, release and free-pulse screens. Passing those screens does not certify local physical feasibility. The preclose diagnostic modifies normal correction during closing. These sensitivity results cannot establish the size of the effect under stock settings or explain the separate original GPU wrong-face event.

## Included tables

[energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [memcurve-verified.csv](memcurve-verified.csv) · [memcurve_cases.csv](memcurve_cases.csv) · [memcurve_rows.csv](memcurve_rows.csv) · [response.csv](response.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
