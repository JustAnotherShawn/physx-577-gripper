# A quieter hold hides a stronger kick when the plate wakes

[Experiment index](../README.md) · Historical simulation notes · Grip-Bias

Zeroing only the initial mismatch of the two friction anchor positions cut the GPU friction moment but **failed the spin test**. Across all three starting tilts and calls 250–309, the RMS angular impulse from friction fell from 8.577 to 3.903 µN·m·s. The RMS pitch rate rose from 246.91 to 371.30 µrad/s. We predicted both would fall below half their original values.

| Initial tilt | Original RMS rate in µrad/s | Changed RMS rate | Original final pitch | Changed final pitch |
|---|---:|---:|---:|---:|
| Flat | 228.61 | 6.67 | +0.004376° | +0.000010° |
| +0.25° | 247.41 | 52.73 | +0.000014° | +0.000010° |
| −0.25° | 263.48 | 640.91 | +0.000024° | +0.000019° |

## When the regression happens

In the −0.25° run the plate and articulation were both asleep through 249. The 0.1 N vertical load woke the plate on 250. The largest rate, +2998.76 µrad/s, appeared immediately. On that call the normal angular impulse was +48.078 µN·m·s and the friction term was −19.785 µN·m·s. Their sum explains the initial change. Peak plate kinetic energy during the hold rose from 11.44 to 233.74 nJ. Maximum held overlap rose from 0.662 to 0.880 µm.

After seeing this transient we examined calls 260–309 separately. Across all three starts, the RMS rate in those 50 calls fell from 241.45 to 4.64 µrad/s. This exploratory split explains why the final alignment looks good even though the full-window test failed. A follow-up should separate waking from loading.

The first changed records occur on 144 for flat and 138 for both tilted starts. The previous state, commands, contact geometry and reported anchor locations match there. Normal and friction impulses both change within that call. All three CPU histories and the free approach on the GPU matched. Both jaws supported the plate on all 60 sampled hold calls for each GPU case, the summed mean normal force stayed within 0.001 N of 2 N, and all free load pulses passed. Each condition ran once.

## Included tables

[bias_cases.csv](bias_cases.csv) · [bias_first.csv](bias_first.csv) · [bias_moments.csv](bias_moments.csv) · [bias_rms.csv](bias_rms.csv) · [planar.csv](planar.csv) · [sites.csv](sites.csv)

Assisted by Codex
