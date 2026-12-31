# The plate slid at the predicted speed and travelled too far

[Experiment index](../README.md) · Historical simulation notes · Grip-Slide

Every 1.2 N grip slid and slowed down after the force stopped. **All 12 trials missed the displacement prediction.** The plate travelled 3.6110–3.6117 mm in 200 ms. The continuous estimate was 3.226 mm and our forecast allowed up to 3.600 mm. Terminal speed was within 0.12% of the continuous estimate.

| Measure | Ideal constant squeeze | Measured range |
|---|---:|---:|
| Opposing contact impulse | 200 mN·s | 199.954–199.960 mN·s |
| Z speed on 299 | 32.258 mm/s | 32.290–32.295 mm/s |
| Z travel on 299 | 3.226 mm | 3.6110–3.6117 mm |
| Z speed after braking on 309 | 0 mm/s | 0.039–0.044 mm/s |
| Total Z travel on 309 | 3.871 mm | 4.2566–4.2576 mm |

All histories were identical to their respective 0.1 N controls through the end of call 249, including the initial impacts, grip and sleep. Both pads remained loaded throughout 250–309. Peak overlap during the hold was 0.619–0.664 µm. All free pulses passed. CPU runs are repeated controls, giving nine distinct comparisons.

## Most of the extra distance has a timing explanation

Integrating the measured endpoint velocities with a trapezoid gives 3.2290–3.2297 mm. The measured travel exceeds that by **381.97–382.07 µm**. Applying each external impulse at the start of a 4 ms call and distributing the opposing contact impulse evenly over the starts of 64 substeps predicts 382.06 µm. The largest distance discrepancy remaining in that estimate is 0.091 µm.

During braking the same model predicts a negative 1.008 µm correction, measured between −1.040 and −0.982 µm. With no contact, the separate free pulse adds 32.27 µm beyond the trapezoid, compared with 32.26 µm predicted. This free control is important because the offset can occur without a jaw or friction.

The pinned scene option in PxSceneDesc.h, lines 262–275, documents the default timing. A separate test enables eENABLE_EXTERNAL_FORCES_EVERY_ITERATION_TGS. At unchanged contact response it should shorten loaded travel by 381.05 µm and free travel by 31.75 µm. This is a forecast. The present data alone do not resolve each individual solver impulse.

## Energy and friction

All 200 reported anchor impulses per loaded trajectory opposed the averaged endpoint motion. Their estimated work on each plate and jaw pair totals −3.229 mJ by endpoint velocities or −3.611 mJ by transported point displacements. The estimated mechanical loss using measured force times displacement is 3.687 mJ. Evaluating the applied force with endpoint velocities instead reduces the external work by about 0.458 mJ. These different estimates show why the samples used to account for work matter. They cannot certify instantaneous friction passivity.

## Included tables

[gripslide_cases.csv](gripslide_cases.csv) · [gripslide_predictions.csv](gripslide_predictions.csv) · [gripslide_timing.csv](gripslide_timing.csv) · [gripslide_windows.csv](gripslide_windows.csv) · [work_signs.csv](work_signs.csv) · [work_windows.csv](work_windows.csv)

Assisted by Codex
