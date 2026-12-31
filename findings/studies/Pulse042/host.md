# PULSE042 measurements

Assisted by Codex


The archived binary32 input reference has SHA-256 0aec7dc7413aad88a7734bb06606b660a4eef555259f6d94684302009564bbdb. This is a geared sphere fixture with stationary free jaws, zero drive, zero friction, no restitution, no gravity and one external force on the plate. Positive offset units are 2⁻³⁰ metres. Each case has a mirrored partner.

- reference.csv integrates the commanded initial trajectory in decimal arithmetic using the encoded schedule and two representations of plate mass. The pre_share column predicts speculative impulse as a fraction of a full unbraked hit.
- calls.csv records 240 calls. Step 0 is approach, 1 is braking, 2 is coast. Impulses and their time-weighted moments use µN·s, energies use µJ, velocities use mm/s and gaps use nm. The plate velocity is signed and the geared velocity is positive when opening. Work is signed external force times measured plate travel. Inferred loss is work minus kinetic energy change.
- outcomes.csv compares 80 full histories with the initial trajectory. The early and false impulse flags use 0.1 µN·s, reversal requires more than 0.01 mm/s opposite travel. real_missing counts exact zero totals and excludes the tiny retained coast reports. summary.csv groups these by arm and device and gives maximum absolute errors.
- witness.csv recomputes impact from the measured approach endpoint. It records continuous, force-staging adjusted, and matched-control moments. Only the plate diagnostic uses this force adjustment. Jaw travel uses joint coordinates and has coarser quantization. The public logs establish endpoint consistency, without exposing substep loads.

The included files describe the original experiment and its measured tables. [Offline checks](../../stock/EVIDENCE.md) cover selected rows and analytical bounds. Native build files and full solver traces are outside this release.
