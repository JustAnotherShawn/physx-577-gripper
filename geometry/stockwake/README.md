# First loaded step after a stationary hold

Assisted by Codex

**The failure also occurs on stock in nearby 10 mm configurations. PLANAR046 fails the loaded original.** The exact stock original ejects at frame 135, so it cannot supply a matched stationary hold at frame 249. The nearby cases demonstrate a pre-existing failure pattern. They do not determine whether the same internal branch ran.

| Run | Estimated entry gap L / R, µm | Frame 250 minimum report, mm | Sum of impulse magnitudes, N·s | Plate vx, m/s |
|---|---:|---:|---:|---:|
| Stock P0X0Z0 and P0X0Z1 | −0.697 / −1.158 | −9.99964 | 1.323875 | +1.067643 |
| Stock 10.000001 mm | −0.457 / −0.546 | −0.00055 | 0.007997 | −0.000007 |
| PLANAR046 original | −0.457 / −0.546 | −9.99955 | 1.324140 | −1.067855 |
| V5 original | −0.457 / −0.546 | −0.00054 | 0.007997 | −0.000006 |

Frame numbers are zero-based. The loaded test applies +0.10 N along world Z at 250 after 1 s of closure and holding. Each row has zero printed velocity, spin and contact count on frames 202–249. This is a quiet interval. Sleep flags and internal state are unavailable. The rounded plate pose, cooked vertices and prismatic jaw coordinates at 249 give a 15-axis box separation estimate. The observed micrometre overlap may require support. It cannot account for a geometric depth of almost the full plate thickness.

The stock variants use the original host, GPU module, nominal plate thickness and cooked geometry. Their recorded initial words differ from the original only in centres of mass. P0X0Z1 changes plate local Z and both jaws’ local X by one binary32 spacing. P0X0Z0 also changes both jaw local Z coordinates by one spacing. Two separate runs produce identical printed STATE and LOAD histories. Both first cross −5 mm at 250. The corresponding stock swap controls use a different executable without the pulse. Each matches its loaded case's starting words and STATE through 249, then stays quiet.

The adjacent stock size has the same printed STATE at 249 as PLANAR046, but its rotation words in LOAD and its geometry differ. V5 and PLANAR046 match the original starting words and have identical STATE and LOAD through 249. They diverge at 250. V5 uses a different executable. These records give no matched stock counterfactual at an identical internal state. The signs of the large X kicks differ.

## Replay

Run `python3 -B replay.py` to verify the pinned index, eight logs, stream comparisons and [table](comparison.csv). Use `--emit` to print the regenerated CSV. No SDK or simulation is required. Blank reports mean no contacts. The swap logs have no LOAD channel. A positive separating-axis gap is a lower bound on clearance.

The regression and swap rows use stock. The other two arms are modified. The historical logs were checked against manifest SHA-256 `fc39119ebd88539113d31f413a499d98cd2e882d4bafc8317503bd7787ff32fa`. The [input index](inputs/index.csv) retains log, executable, scene and observed module digests from the recorded comparisons. This subset checks measurements offline. It does not rebuild the engine or verify runtime internals.
