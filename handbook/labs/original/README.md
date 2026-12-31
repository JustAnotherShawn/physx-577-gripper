# Rechecking the release crossover

1. Compare the Windows stock runs in [verified.csv](observations/verified.csv) by `ovphysx`, `mm` and `rig`. Keep repeated captures separate.
2. Join [swap.csv](observations/swap.csv) on case and centre words across releases. P, X and Z choose the plate Z, finger X and finger Z coordinates respectively. Zero selects the earlier value. Each trace hash covers measured channels, so matching hashes compare the stored observations.
3. Check [predicted and measured words](host-cpu/comparison/check.csv), [stored geometry](scene/openusd.csv), [selector controls](observations/cuda.csv) and [witness offsets](observations/witness.csv). The selector sweep isolates a function. It cannot establish grasp stability.
4. Compare [sampled source tags](history/history.tsv) and [compiled kernel hashes](history/kernels.csv) within a platform. Matching sections say nothing about every other component.

[History and conclusions](../../docs/history.md)

Assisted by Codex
