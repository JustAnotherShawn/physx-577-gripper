# Why the left upper anchor dominates CPU call 173

[Experiment index](../README.md) · Historical simulation notes · Turn-Friction

The upper left friction impulse became substantially stronger and more vertical. **Turning the old friction vectors with the contact basis explains only −0.025 µN·s of the −132.295 µN·s change** when the plate face is chosen at +0.30°. The solver returned different tangential impulses. The records show where that happened, but omit individual solver iterations.

## The two left sites

Values below use plate impulses in µN·s, upward positive. Lower and upper are diagonal sites at approximately (Y,Z) = (+28,99) and (−28,140) mm. Usage divides the full friction magnitude by the nominal per-site limit. All four anchors were born on 173, with zero selected initial error. Entering bodies, anchor sites, normal contact points and printed separations match exactly.

| Mode | Left site | JY | JZ | Magnitude | Usage | Change in JZ vs off |
|---|---|---:|---:|---:|---:|---:|
| Off | Lower | +159.45 | −981.64 | 994.52 | 100.00% | 0 |
| Off | Upper | −150.73 | −712.77 | 728.55 | 73.26% | 0 |
| Jaw | Lower | −15.28 | −951.35 | 951.47 | 95.53% | +30.30 |
| Jaw | Upper | +35.57 | −875.85 | 876.57 | 88.01% | −163.07 |
| Plate | Lower | +0.30 | −963.86 | 963.86 | 96.79% | +17.78 |
| Plate | Upper | +20.24 | −863.81 | 864.05 | 86.76% | −151.04 |

The right pair contributes +0.964 µN·s for jaw and +0.965 µN·s for plate. In the plate trial, the upper left magnitude adds −135.47 µN·s vertically after changing direction. The lower magnitude falls, offsetting +30.66 µN·s. Both vectors point more directly downward. The previously large opposing Y components also mattered for roll. On the left, the two terms of the X angular impulse, ΣyJz and −ΣzJy about the entering plate centre, shift from −7.53 and +7.49 to −2.80 and +2.27 µN·m·s.

The lower site's entering plate velocity relative to the jaw projected onto the near-vertical tangent changes from −5.406 to −14.521 µm/s. The upper changes only from −13.123 to −13.107 µm/s. This uses measured entering velocities and prepared lever arms. It cannot reconstruct the evolving solver velocity. The largest output change occurs at the site with the smaller incoming projection change.

## Six matched differences

Signed changes in friction Z across both pads, trial minus off, in µN·s. Each row adds the first three numerical columns. The last column is the part of magnitude associated with changing nominal capacity at the old usage.

| Tilt | Call | Choice | Basis | In-plane turn | Magnitude | Total | From capacity |
|---|---:|---|---:|---:|---:|---:|---:|
| −0.30° | 189 | Jaw | +0.029 | −0.006 | −7.470 | −7.448 | −7.470 |
| −0.30° | 189 | Plate | +0.029 | −0.007 | −7.579 | −7.557 | −7.579 |
| +0.30° | 173 | Jaw | −0.025 | −27.922 | −103.865 | −131.811 | −1.473 |
| +0.30° | 173 | Plate | −0.025 | −28.450 | −103.820 | −132.295 | −1.340 |
| −0.25° | 184 | Jaw | +0.017 | −0.064 | +16.243 | +16.197 | −4.837 |
| −0.25° | 184 | Plate | +0.017 | −0.066 | +16.662 | +16.614 | −4.974 |

For each site first transport the off vector by preserving its coordinates in the two recorded tangent frames, orthonormalized with the first tangent fixed in direction. Next point it along the trial vector at the off magnitude. Finally apply the trial magnitude. The tiny out-of-plane rounding residual is included. These steps give an additive identity. Order affects the allocation. Taking magnitude first gives −101.32 µN·s on call 173 plate and −30.97 for the combined direction change. Magnitude dominates either way.

## Could a limit explain it?

The material has equal static and dynamic coefficients of 0.5 and two sites share the jaw's normal impulse. For comparison use C = 0.25 × the sum of the four reported normal impulse magnitudes on that jaw. On 173 the left C rose from 994.522 to 995.866 µN·s for plate. Its upper and lower pairs of normal contacts gained 5.070 and 0.306 µN·s respectively. Changing C at fixed usage across both jaws gives only −1.340 µN·s. Changed usage accounts for the remaining −102.480 µN·s of the magnitude term. On 189 all four sites end within two parts per million of nominal capacity and the same calculation closely predicts the change. On 184 the capacity term even has the opposite sign to the measured response.

The archived trial-prep.cpp prepares a normal floor and a two-site scale at lines 1139–1141 and 1185. The extended contact solve uses the larger of the current normal result and this floor at 2973–2985, then tests the two-component proposal against the scaled threshold at 3056–3074. A final impulse at the nominal edge is consistent with clamping. It cannot prove the proposal exceeded the threshold. A smaller final impulse cannot exclude earlier clamping. To locate the first divergence inside 173 would require recording both tangent proposals, the current normal sum and floor, clamp decision, motion error and relative velocity before each update for each slot.

Controls include unchanged GPU histories and earlier CPU output and probes, matching geometry, reported normals against the hook, tangent orientation, exact world-site matching, synthetic basis and magnitude cases and zero off differences. Reversing the jaw callback impulses gives plate momentum closure within 0.024 µN·s in three dimensions in all nine cases. The wrong friction sign fails by over 10 µN·s in every case. This diagnostic covers three isolated CPU crossings only.

## Included tables

[sites.csv](sites.csv) · [totals.csv](totals.csv)

Assisted by Codex
