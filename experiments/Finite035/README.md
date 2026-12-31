# Finite035 · Can a finite brake prevent an impact?

[Experiment index](../README.md) · Historical simulation notes · Finite035

At the end of the first 1 ms the plate is still 59.604645 nm from the right jaw. Both gaps were positive throughout the call. Any earlier normal impulse would be inconsistent with that free flight. What happens next depends on a force applied to the **plate** at that instant.

| Brake force | Right face | Right impulse | Right gap at 2 ms |
|---|---|---:|---:|
| 25 N | Impact 9.089513 µs after braking begins, then immediate release | 193.826 µN·s | 5.371984 µm |
| 51.7578125 N | Grazing at zero speed after 15.625 µs | 0 | 0 |
| 100 N | Strict clearance throughout | 0 | 28.754584 nm |

**A touch at zero speed is distinct from strict avoidance.** At the threshold the plate remains tangent and unloaded. Strict clearance requires F > 51.7578125 N for H = 1 ms. With a 100 N brake and the same half-visit rule, H = 517.578125 µs gives grazing. Strict clearance requires H > 517.578125 µs. There is no smallest such real H. The boundary is attained if the requirement is zero impact impulse.

The brake lasts MU/F even if the plate reverses. At 25 N, the jaws keep opening at 3.657094 mm/s and the plate ends moving left at 1.828547 mm/s. The brake does −2.021746 µJ of work and the plastic collision dissipates 0.531630 µJ, leaving 0.531630 µJ in motion. A motor acting on the jaw opening coordinate would be a different experiment.

It is separate from the binary32 engine runs. All times in the CSV are relative to the start of the brake. Brake impulses carry a negative sign. Normal impulses are positive magnitudes. The time weight is 1−t/H within the second call. The hit column counts positive impulses. A zero-speed touch still has a touch time.

## Included tables

[finite.csv](finite.csv)

Assisted by Codex
