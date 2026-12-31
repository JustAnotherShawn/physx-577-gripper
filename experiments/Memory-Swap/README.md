# Changing the left pad changed the push from the right pad

[Experiment index](../README.md) · Historical simulation notes · Memory-Swap

Two vertical errors remembered by the left pad explain virtually all of a previously measured 187.945 µN·s change in the CPU gripper. **The largest final difference comes from the other pad.** The result concerns a small transient during settling. The original GPU launch involved a different, wrong-face contact.

## Holding the physical inputs fixed

A previous position experiment changed the stored Z coordinate by 149.012 nm on call 184. The plate was already in the grip, starting from −0.25°. At 185, two left friction anchors created on 182 had retained that change in the errors used to resist slip. The new test transferred only those two vertical error components between the original histories in both directions. Each recipient kept its own plate position, velocities, geometry, contact history, vertical load and every other prepared value. There was no external load during these two calls.

Give replaced the two positive errors (+148.964 and +145.243 nm) with nearly zero errors (−0.047 and −3.769 nm). Take reversed the substitution on the other history. The full precision words and predictions were saved before launch. Each comparison starts from its own unchanged recipient.

| Difference against recipient | Give | Take |
|---|---:|---:|
| Predicted vertical impulse, µN·s | +187.945 | −187.945 |
| Measured at 185, µN·s | +187.856 | −188.305 |
| From friction, µN·s | +187.853 | −188.302 |
| From normals, µN·s | +0.003 | −0.003 |
| Outgoing vertical velocity, µm/s | +151.50 | −151.86 |
| Plate kinetic energy at 185, nJ | +22.40 | −22.54 |
| Measured at 186, µN·s | −188.038 | +188.565 |
| Two-call sum, µN·s | −0.182 | +0.260 |

Both predictions passed within 0.2% of the anticipated difference. The next call slightly overcorrected the momentum difference. That cancellation does not restore the full pose, spin or energy. Positive change between two energy measurements is not evidence that either run created energy.

## Following the change through call 185

The right pad solves first. Its first input and output match exactly. The next input differs only in the two left friction projections. The left solve immediately changes plate velocity. By visit 14 the Give net impulse difference has shrunk to +3.73 µN·s but accumulated travel is still different by −130 nm. That displacement reaches the right pad through the solver's relative motion.

The second right anchor starts with the same error in each matched pair. At visit 60 its proposed friction magnitude falls 3.98 µN·s **below** the static limit in the Give control, while the intervention keeps it 277.54 µN·s **above** the limit. The former backs off and the latter remains capped. Take reverses the pattern. This comparison uses the two-dimensional friction proposal. An individual tangent component alone does not decide the limit.

| Cumulative difference in vertical impulse, µN·s | Give | Take |
|---|---:|---:|
| After visit 0 | −48.66 | +48.65 |
| After 59 | +2.81 | −2.83 |
| After 63, last position update | +142.11 | −142.57 |
| After 64, velocity only | +187.86 | −188.30 |
| Final share from second right anchor alone | +185.20 | −185.54 |

The two left anchors together contribute less than 0.3 µN·s of the final difference in either direction. Each row of transfer.csv compares the accumulated estimates at a visit. These are revisions inside a numerical solve. Do not sum them as separate impacts. The observations directly establish the effect of the two changed inputs. The individual roles of the two anchors and the sensitivity to intermediate errors still need testing.

## Checks and limits

The four controls reproduced the original histories, with extra observation points after the selected crossings. All GPU cases and all unrelated CPU tilts matched. Both substitutions passed the paired capture, peak energy, overlap, 0.9 N loaded hold, release and contact-free pulse screens. Maximum vertical momentum residual across all 180 observed calls was below 0.0006 µN·s. The two swaps used a modified normal gain during closing. Their success cannot establish that the same size response occurs in stock PhysX. Swapping memory between histories is a causal test and has no role in a proposed production patch.

## Included tables

[energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [handback-totals.csv](handback-totals.csv) · [memswap-verified.csv](memswap-verified.csv) · [memswap_cases.csv](memswap_cases.csv) · [memswap_rows.csv](memswap_rows.csv) · [transfer.csv](transfer.csv) · [visits.csv](visits.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
