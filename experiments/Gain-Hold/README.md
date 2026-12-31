# The grip carried the effect through sleep

[Experiment index](../README.md) · Historical simulation notes · Gain-Hold

PhysX 577 simulation.

**The extra rocking was already determined before the load arrived.** Turning the changed rule off just before applying the load reproduced the sustained trial byte for byte through all 500 calls. Turning it on only from the start of loading reproduced the unmodified control byte for byte. This held for both correction rules at all three starting angles. The control here is the instrumented ANCHORSTART whole research build.

By the end of call 249 the articulation and plate were asleep in every case. Every reported body and joint velocity was zero. The settled poses still differed. A residual velocity carried across sleep cannot explain this result. Geometry, the joint positions and any retained contact history remain candidates. We have not isolated one of them yet.

## What changed when the plate woke

Close quarters the overlap correction for a point that started clear. Open quadruples the coefficient for a point that started touching or overlapped and developed a positive gap. Pre means only calls 0–249. Post means only calls 250–499. The +0.9 N load lasts from call 250 through 299. All pitch rates are measured around Y. The final two columns separate the full response and the response excluding the first call.

| Start | Rule before loading | Pitch at rest, µrad | First loaded pitch rate, µrad/s | Loaded RMS, µrad/s | RMS from 251, µrad/s |
|---|---|---:|---:|---:|---:|
| −0.30° | Off | −0.590 | +224.8 | 50.5 | 39.6 |
| −0.30° | Close | +4.721 | −1233.6 | 308.0 | 256.4 |
| −0.30° | Open | +1.180 | −316.2 | 83.1 | 70.8 |
| +0.30° | Off | +0.927 | −262.7 | 66.1 | 55.2 |
| +0.30° | Close | −7.081 | +1780.3 | 474.2 | 406.0 |
| +0.30° | Open | −0.337 | +0.5 | 12.8 | 13.0 |
| −0.25° | Off | −0.927 | +203.9 | 50.1 | 41.4 |
| −0.25° | Close | −4.805 | +1249.3 | 321.0 | 270.8 |
| −0.25° | Open | −4.383 | +1112.6 | 281.5 | 235.8 |

The plate initially rotated toward zero pitch in every distinct history. At +0.30° the Close history had **less** maximum overlap at rest than Off, 0.591 versus 0.615 µm. Yet the first loaded angular impulse from normals changed from −3.238 to +19.473 µN·m·s. Friction changed from +0.760 to −2.676 µN·m·s. The net changed from −2.478 to +16.797 µN·m·s. All eight prepared normal gaps were negative when this load arrived. Checking just the deepest gap would overlook the distribution across the two pads.

Some realignment under load could be physically appropriate. These experiments establish the timing of the difference. They do not say which orientation should have survived capture, how much rotation should occur, or whether the real gripper would behave this way.

## Controls and limits

Every recorded normal and friction impulse, all velocity components and the reported break flag replayed exactly over 14,625 observed jaw visits. Each run added detailed observations on 250 and 251 to the previous six calls per tilt. There were 508 coefficient substitutions for Preclose and 112 for Preopen. Neither post trial changed a coefficient on the sampled calls. The other calls were checked through reported state and output. This does not count any internal changes there that left the reported state unaffected.

Preclose at −0.30° retained the previous peak overlap regression. The other eleven intervention histories met the preset physical screens. All twelve met their loaded-rate comparison forecast. The maximum observed within-call vertical momentum residual was below 0.00059 µN·s. The independent kinetic energy calculation agreed within 0.039 nJ, and mechanical loss within 0.0000025 µJ. Agreement does not establish physical accuracy.

## Included tables

[energy-calls.csv](energy-calls.csv) · [friction-sites.csv](friction-sites.csv) · [gainhold_cases.csv](gainhold_cases.csv) · [gainhold_rows.csv](gainhold_rows.csv) · [handback-totals.csv](handback-totals.csv) · [normal-sites.csv](normal-sites.csv) · [streams.csv](streams.csv) · [visits.csv](visits.csv) · [wake.csv](wake.csv) · [work_signs.csv](work_signs.csv)

Assisted by Codex
