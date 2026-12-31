# What the jaw removed after the plate had moved

[Experiment index](../README.md) · Historical simulation notes · Cut-Arrival

**The prior supporting jaw opens in both schedules on CPU. The difference is when it closes again.** In the ordinary 4 ms call it touches again at tick 52 or 53. With eight scene calls it stays clear until at least the end of that interval. Looking across all 18 split histories on CPU and RTX, every one ends with the prior jaw 9.72–12.83 µm clear and zero reported normal impulse for the final piece. All regain two-sided support by the end of call 147. The earlier screen flagged three because it only started looking once both jaws had reported a push in the same piece.

## Separating a real opening from an inconsistent impulse

Consider the fifth 0.5 ms piece (504). At +0.30° on CPU the returning left jaw reaches the plate. The right side opens after the linkage changes the jaw velocities. The right contact goes from a prepared overlap of 0.142 µm to a gap of 0.609 µm. The plate has already moved when the velocity-only pass starts. Its right normal estimate then falls from 461.236 to 19.605 µN·s.

We can test the result with horizontal motion alone. Let s point in the direction the prior jaw pushes, +X for the left and −X for the right. The quantity E = s m (Δx/T − v₀) is the signed impulse weighted by 1 − t/T. With no external horizontal load on the plate, only the prior jaw can give a positive contribution. The returning jaw cannot help even if the normal turns up to 5° from the horizontal axis and μ = 0.505. All measured normals are within 1°. Since the time weight is between zero and one, E cannot exceed the prior jaw's normal total multiplied by 1 + μ sin(5°). Allow a further 0.1% normal budget, 10 nm X travel uncertainty and 0.05 µN·s impulse uncertainty.

| Backend and tilt | E from pose, µN·s | Minimum prior normal after allowances, µN·s | Reported, µN·s |
|---|---:|---:|---:|
| CPU −0.30° | 113.70 | 85.02 | 0 |
| CPU +0.30° | 163.57 | 132.74 | 19.60 |
| RTX −0.30° | 189.33 | 157.39 | 120.86 |
| RTX +0.30° | 191.52 | 159.48 | 120.66 |

The limits use reconstructed mass centres. The CPU internal travel agrees within 1.02 nm here. Its independent early impulses are 111.19 and 163.36 µN·s. On RTX the interior motion is unavailable. Its endpoint discrepancy would need to exceed 25 nm to remove the contradiction. The ±0.30° CPU cases meet this one necessary test immediately before the velocity pass, then fail it with the same displacement. The X test alone is inconclusive at −0.25°. It had already lost the prior impulse by the last position sweep. No single velocity-only change covers all three.

## Which term removed the support?

For CPU +0.30° the right row sees 11.185 mm/s opening. Its positive gap contributes another 6.893 mm/s to the speed mismatch. The response is 0.024429 kg. Subtracting 273.245 µN·s for speed and 168.385 µN·s for the gap from 461.236 leaves 19.605. For −0.30° on the left, subtracting 233.836 and 181.575 from 366.114 takes the estimate below zero and the lower limit clips it to zero. These revisions account for the measured changes. They are numerical updates, not literal pulling forces.

Removing only the gap term for that loaded, separating row leaves 187.99 and 132.28 µN·s respectively on the first pass. With another velocity pass the same reduced model predicts zero in both cases even with that term disabled. The first unmodified pass is reproduced exactly from CPU inputs. Additional passes are predictions with unchanged contacts and equal-mass linkage projection, pending the separate native CUTPASS experiment. The gap term accelerates the removal. Eliminating it alone does not protect the earlier motion.

## Included tables

[arrivals.csv](arrivals.csv) · [capture.csv](capture.csv) · [replay.csv](replay.csv) · [revisions.csv](revisions.csv) · [traveled-steps.csv](traveled-steps.csv) · [traveled.csv](traveled.csv) · [turn.csv](turn.csv)

Assisted by Codex
