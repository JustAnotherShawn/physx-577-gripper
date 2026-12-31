# Sleeping sliders retain their previous cached link velocity in the original engine

[Experiment index](../README.md) · Historical simulation notes · Clear-Links

The pristine host reproduced the discrepancy. After both spheres went to sleep, the slider's direct velocity was zero but the articulation cache retained +0.9765625 or −0.9765625 mm/s. The cached joint and root velocities were zero. With two moving directions and seven sleeping reads per direction, this gave 14 disagreements on CPU and 14 on GPU.

At actual island sleep, the additional change in ScArticulationSim.cpp clears the link motion velocity array that feeds the cache. Both patched runs returned zeros throughout sleep. Against the same GPU library on the earlier SYNCPOSE host, only the cached velocity and its equality bit changed in those 28 samples per run. Every other output record matched, including positions, velocities, wake times and impulses.

| Host | GPU library | Stale sleep reads | GPU motion reported as zero on call 4 |
|---|---|---:|---:|
| Pristine | Original | 28 | 6 |
| SYNCPOSE plus CLEARLINKS | Original | 0 | 6 |
| SYNCPOSE plus CLEARLINKS | LIVEVEL | 0 | 0 |

The call 4 reading occurs while awake. It responds to a separate GPU readback change. The two patched launches used the same executable. Each of the 36 commanded collisions over the three launches gave 7.8125 mN·s impulse, zero momentum error and 61.03515625 µJ kinetic energy loss relative to the continuous coasting reference after the command.

The sleeping discrepancy predates the research patches. This test establishes the result for the fixed-base single-slider controls. It does not show an impulse caused by the stale read, test every root or joint topology, or explain the gripped plate's spin. No global solver fix is claimed.

## Included tables

[cache_scores.csv](cache_scores.csv) · [held_scores.csv](held_scores.csv)

Assisted by Codex
