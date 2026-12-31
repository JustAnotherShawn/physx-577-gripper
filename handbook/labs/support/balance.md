# Should the fixed tip tilt?

**A perfectly centred load can balance without tipping.** It lies exactly at the upper end of the ideal support line. All normal force must act there. The lower point then carries zero impulse. An arbitrarily small shift above the edge removes that equilibrium. A load 1.5 mm below centre is inside the line, while one 1.5 mm above is outside.

## Geometry and static balance

The centred dry V4 log gives the cooked vertices, poses, mass frame and per-point impulses. The support is fixed. Gravity, friction, restitution and damping are zero. Take the outward normal n = (0.8, 0.6, 0), pitch axis t = (−0.6, 0.8, 0), and height z relative to the tip centre of mass.

Project the upright geometry onto n and close the gap without rotation. The exposed plate edge spans [-18.89823842, -0.00001768] mm in height. It passes within the width of the opposing tip face, which spans [-3.00000001, 3.00000004] mm. The overlap of these height ranges gives the available line. The four nominally coplanar tip vertices are grouped within 10 nm along n.

| Description | Height range in mm |
|---|---:|
| Ideal sharp contact, rounded to the nearest µm | [−3, 0] |
| Cooked geometry at initial pose | [-3.00000001, -0.00001768] |
| Cooked geometry before frame 12 | [-3.00000001, -0.00003631] |
| Two V4 contact positions at frame 12 | [-2.27706622, -0.00003258] |

With force −F n, the imposed pitch torque is −Fz. Compressive reactions can place their resultant at any height r between the available endpoints. Static balance requires r = z. At F = 0.053000 N the ideal line can supply **−159.000 to 0 µN·m** of reaction torque. The two logged positions can supply **-120.6845 to -0.0017 µN·m**. Their lower reach is shorter by 722.9 µm. This matters for loads such as −2.4 and −2.75 mm. The upper-end shift from nominal is only 32.58 nm.

## One-step pitch predictions

The initial gap was 989.988 µm. At the start of frame 12 it was 29.976 µm with 20.000001 mm/s incoming speed. The mass is 0.02650000 kg. Rotating the logged principal inertia into the pitch axis gives I = 3.00333312e-07 kg·m². For a 4 ms step, the force contributes 212.000 µN·s. Stopping the approach contributes another 530.000 µN·s.

Use two scenarios. **Impact** treats the whole loaded step as one perfectly inelastic normal impulse. **Rest** starts upright, touching, with zero velocity. Rest predicts the onset of tipping under continued load. It does not integrate the trajectory after impact. Each row uses the same initial geometry and moment arm candidates. Only the centred row is taken from this log. Entries are signed angular velocities in rad/s, positive toward the lower end. The applied torque column is in µN·m.

| z (µm) | Applied torque | Impact, full | Impact, pair | Rest, full | Rest, pair |
|---:|---:|---:|---:|---:|---:|
| -3500 | +185.500 | 0 | 0 | +0.1967213 | +0.5922784 |
| -2750 | +145.750 | 0 | 0 | 0 | +0.2290463 |
| -2400 | +127.200 | 0 | 0 | 0 | +0.0595380 |
| -2200 | +116.600 | 0 | 0 | 0 | 0 |
| -1500 | +79.500 | 0 | 0 | 0 | 0 |
| -500 | +26.500 | 0 | 0 | 0 | 0 |
| -50 | +2.650 | 0 | 0 | 0 | 0 |
| 0 | 0 | 0 | -0.0000805 | 0 | -0.0000230 |
| 50 | -2.650 | -0.0352941 | -0.0353746 | -0.0352941 | -0.0353171 |
| 500 | -26.500 | -0.3529412 | -0.3530217 | -0.3529412 | -0.3529642 |
| 1500 | -79.500 | -1.0588236 | -1.0589041 | -1.0588236 | -1.0588466 |

For incoming speed u and step h define P = m·u + F·h and K = −F·z·h. A stop without spin requires the resultant height −K/P. Clip that height to the available interval to obtain r. At an active endpoint, zero final normal speed gives ω = (K + rP)/(I + mr²) and impulse J = P − mrω. This couples translation to rotation. At impact the required height is just 0.2857 times the applied lever. A momentary stop is therefore possible even for some loads that cannot balance at rest.

## What the centred log establishes

The upper point carried the full 742.0000 µN·s reaction. The lower point carried zero. The measured contact moment impulse was -0.024177 nN·m·s, predicting -0.00008050 rad/s versus -0.00008046 rad/s logged. This small spin is consistent with the nanometre-scale offset. The frame also ended at **-0.018347°** pitch. Sustaining the final spin for a whole step would account for only 0.000018°. The final velocity alone cannot explain the pose correction.

The calculation assumes a rigid sharp edge, upright planar geometry, no tensile reaction and one inelastic impulse. The actual force starts before the gap closes. Rotation during approach, solver substeps, positional correction and subsequent contact changes are unresolved. These predictions do not establish the cause of a pose offset or a long-term stability threshold.

Recompute from this folder with `python3 -B balance.py`. The script uses only the Python standard library.

Assisted by Codex
