# Does a real rebound survive recovery?

[Experiment index](../README.md) · Historical simulation notes · Rebound

**The first call can look correct while the second fails.** With a shallow 5 µm overlap, the V5 and C2 builds produce the same rebound speed to the displayed precision on the first call. On the second call the C2 outcome depends on how fast the whole pair is travelling.

Two frictionless spheres, 1 kg and 3 kg, have an incoming relative speed of 0.5 m/s and restitution 0.5. There is no drive, gravity, damping or fixed mount. The 1 kg sphere is a free single-link articulation. Its initial X velocity is U − 0.375 m/s, and the heavier sphere starts at U + 0.125 m/s. The native harness runs both CPU and GPU lanes for 12 calls of 100 µs at 4 and 64 position passes.

For an ideal normal impact the reduced mass is 0.75 kg. The impulse magnitude is 0.75 × 1.5 × 0.5 = 0.5625 N·s. The outgoing velocities are U + 0.1875 and U − 0.0625 m/s. The relative speed is 0.25 m/s. Total momentum must remain 4U kg·m/s regardless of any policy for clearing an initial intersection. The pre-overlapped cases test numerical recovery. They cannot by themselves establish a unique physical impact history.

## RTX 3090 measurements at 64 passes

| Initial gap and elapsed time | V5, all three speeds | C2 at U = 0 | C2 at U = +1 | C2 at U = −1 |
|---|---:|---:|---:|---:|
| +20 µm after 100 µs | 0.250 | 0.250 | 0.250 | 0.250 |
| 0 µm after 100 µs | 0.250 | 0.250 | 0.250 | 0.250 |
| −5 µm after 100 µs | 0.250 | 0.250 | 0.250 | 0.250 |
| −5 µm after 200 µs | 0.250 | 0.250 | 0.287 | 0.362 |
| −500 µm after 100 µs | 0.250 | 0.250 | 0.438 | 0.986 |

All values are relative separation speeds in m/s. In the 500 µm overlap starting at U = +1 m/s, measured total momentum on C2 falls from 4.000 to 0.1813 N·s by the end of call three. The largest V5 change recomputed from printed velocities is about 0.0000011 N·s. Both builds used the same host, equal initial states and identical CPU controls. The next candidate should be checked on the subsequent calls even when its initial impact is correct.

This summary includes the reported results only. The underlying case histories are omitted.

Assisted by Codex
