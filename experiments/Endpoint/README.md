# A push while the fingers are still clear

[Experiment index](../README.md) · Historical simulation notes · Endpoint

The shared-drive 10 mm gripper braked one frame early. On frame 143, both fingers still had about 0.818 µm to go. Changing only the finishing velocity calculation removed that push at identical logged end poses. The missing impulse arrived on frame 144.

| Shared drive, RTX 3090 | V5 | ENDPOINT |
|---|---:|---:|
| Frame 143 normal impulse (mN·s) | 0.622233 | 0 |
| Closing rate per finger after 143 (m/s) | 0.013347 | 0.025087 |
| Frame 144 normal impulse (mN·s) | 8.631807 | 9.254060 |
| Combined (mN·s) | 9.254040 | 9.254060 |
| Mean holding force (N) | 1.999852 | 1.999782 |
| Held overlap (µm) | 0.564 | 0.531 |

The difference over those two frames was 0.00001913 mN·s. Later plate positions differed by up to 2.48 µm. Both runs held on both sides in all 50 sampled loaded frames, then released and gained the expected 0.016129 m/s under the free load. The original single-drive scene matched across all 500 logged frames, including first contact on 144.

## Where this works

The diagnostic prevents a velocity pass from starting a normal impulse if the original and projected gaps are positive and the current impulse, target velocity and restitution term are all zero. A velocity pass advances no time. The same test is applied in the GPU solve and activity check. It does not prove a row was unloaded earlier in the call.

* All 40 head-on velocity checks passed on the modified build, including approach one representable starting distance before and after exact contact. The tests span two pass counts, two friction settings and two calls.
* Of 40 paths that genuinely miss, 17 already passed. The diagnostic removed all 11 false velocity changes without prior displacement. The other 12 still push during position passes. Both builds matched all frozen velocity and displacement predictions within tolerance, including those predicted failures.
* For the three transverse controls, free-flight sphere geometry puts the first contact 61–79 µs into the second call. In modes 5 and 6, all eight first-call results still brake early. Mode 7 now waits in all four. A positive gap after the second call alone cannot establish a false impact.
* The zero-gap speed-limit experiment matched V5 in all 720 recorded rows. Its reversal remains. This isolates a timing error in one path and leaves a separate contact and joint problem to investigate.

The offline audit checked all nine run manifests, GPU and host evidence, common initial states and the native CPU controls. V5 used GPU build 6135865a… and ENDPOINT used 9c6a3144…. The label on indicates ENDPOINT.

See [shared](shared.csv), [original](original.csv), [true misses](miss.csv), [boundary calls](boundary.csv) and [free-flight times](motion.csv). The diagnostic still permits early impulses and residual overlap. It is unsuitable for deployment.

## Included tables

[boundary.csv](boundary.csv) · [endpoint-forecast.csv](endpoint-forecast.csv) · [miss.csv](miss.csv) · [motion.csv](motion.csv) · [original.csv](original.csv) · [shared.csv](shared.csv)

Assisted by Codex
