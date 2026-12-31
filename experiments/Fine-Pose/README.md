# Keeping the small opening separate from the radius

[Experiment index](../README.md) · Historical simulation notes · Fine-Pose

This storage experiment starts with the **exact solution** of the first passive call. It isolates representation after impact. It does not repair a wrong trajectory or change PhysX. The event calculation and a separate two-row time-weighted impulse calculation agreed exactly at every tested endpoint.

The symmetric pair needs two small lengths. Denote half the sum of the gaps by d, and half their difference by x. The second quantity is the object centre in this local frame. A supporting face has d = |x|. Rounding these two lengths individually to binary32 preserves that equality. Storing the much larger jaw coordinates first can break it.

| Endpoint representation | Initial geometries | Overlaps | Wrong contact set | Worst gap error nm |
|---|---:|---:|---:|---:|
| Rounded joint and world centres | 337 | 133 | 259 | 0.6972 |
| Recompute float sphere separation | 337 | 25 | 81 | 0.9314 |
| Store small local d and x | 337 | 0 | 0 | 0.000010 |

The 337 rows comprise 78 initial matrix rows and 259 stress rows with one order per geometry. Some inputs recur. Zero is treated exactly. Each nonpenetrating representation was tested for another 62.5 µs of free travel, a 0.010 mm/s squeeze and a 0.010 mm/s plate nudge in either direction. The local representation matched which faces received impulses in all 1,348 continuations. Worst relative-speed error was below 0.000000104 mm/s. Penetrating states were excluded from continuation because the ideal model does not prescribe recovery from invalid entry geometry. Count those separately when comparing methods.

This summary includes the reported results only. The underlying case histories are omitted.

Assisted by Codex
