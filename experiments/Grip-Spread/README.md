# Applying the load in 64 increments removes the excess slide

[Experiment index](../README.md) · Historical simulation notes · Grip-Spread

The plate still slipped under 1.2 N. Its travel in 200 ms fell from 3.6110–3.6118 mm to 3.2300–3.2308 mm. A constant 1 N opposing force predicts 3.2258 mm. **The measured reduction was 380.64–381.14 µm, against a prediction of 381.05 µm.** Terminal speed changed by at most 0.00355 mm/s. This isolates how the external force enters the step. The change uses a documented scene option at a fixed simulated timestep of 4 ms.

We verified both recorded runs and compared them with pinned GRIPSLIDE logs. There were three CPU histories, repeated exactly on the second launch, and six GPU histories. The full logged approach, impact and settling through call 249 matched each reference after masking only the option bit. Every case first differed at 250. All nine distinct histories passed the three predictions set before launch. The free pulse shortened travel by 31.80 µm against 31.75 µm predicted, with the expected 16.129 mm/s velocity gain and no contacts.

## Force, braking and work

- Both pads remained loaded for 60 calls. The 240 mN·s applied impulse met 199.953–199.959 mN·s of opposition. Closure error was below 0.44 µN·s per loaded interval. The final speed of 32.292–32.296 mm/s is close to the ideal 32.258 mm/s. Peak overlap during the hold was under 0.67 µm.
- In 40 ms of braking the plate travelled another 645.6–645.9 µm and slowed to 0.040–0.045 mm/s. Normal impulse ceased after 309. A small tangential impulse of about 0.69 µN·s remained at 310. The final reported pitch rate was zero. These observations do not clear every release or sleep defect.
- The disagreement between force times measured displacement and external impulse times mean endpoint velocity fell from 458.36–458.49 µJ to 0.99–1.32 µJ. The two estimates of paired friction work now both oppose the motion, around −3.23 mJ. The timing model using the measured impulses leaves at most 0.181 µm unexplained relative to trapezoidal travel. These tests cannot resolve each internal contact impulse.

This scene has no gravity and uses the retained solver candidates and sleep observer. The flag explains the extra travel under load here. The unforced launch problem in the original report needs its own evidence.

## Included tables

[gripspread_cases.csv](gripspread_cases.csv) · [gripspread_predictions.csv](gripspread_predictions.csv) · [gripspread_windows.csv](gripspread_windows.csv) · [loss_pairs.csv](loss_pairs.csv) · [work_signs.csv](work_signs.csv) · [work_windows.csv](work_windows.csv)

Assisted by Codex
