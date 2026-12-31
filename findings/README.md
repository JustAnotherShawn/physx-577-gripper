# PhysX #577 · Additional findings

The [original gripper measurements](original-scenes/README.md) isolate a wrong face on a separated pair. The studies below ask which changes help that case, which introduce new failures and which defects occur on an unmodified engine. These are simulation results. A small final displacement alone cannot establish a correct contact, impulse or recovery.

## Geometry and recovery

| Study | Observation | What to check next |
|---|---|---|
| [Release history](../handbook/docs/history.md) | At 10 mm the plate moved 0.01791 mm on OVPhysX 0.5.11 and 1,870.41759 mm on 0.6.3 and 0.6.4. At 9.999999 mm the older release already moved 416.77579 mm. | Preserve both thicknesses and the distinct 9.9999 mm control. A change in the loaded mass centre can move the failure between inputs. |
| [V5 scope](SCOPE.md) and [experimental patch](corner-refresh/v5.patch) | V5 prevented the original launch. Its wider contact changes increased overlap at a moving corner and worsened the peak energy for one yaw direction. | Keep V5 separate from PLANAR046. Compare both signs and measure the first impact, later overlap and release. |
| [Corner reconstruction](corner-baseline/README.md) and [refresh experiment](corner-refresh/README.md) | At +0.1 mm the first motion difference after changing the refresh threshold occurred on the predicted frame 169. Peak overlap over 125 ms fell from 7.730 to 1.573 µm. Stock measured 7.497 µm. | Repeat with torque, yaw and sustained load before generalising the modified refresh rule. |
| [Twenty paired starts](recovery.csv) and [yaw controls](yaw-controls/README.md) | With the drive off and real initial overlap, the −1° peak rose from 8.381 J on stock to 9.524 J on V5. The +1° peak fell. | Check overlap, spin, impulse timing and transient energy together. A single final reading misses the early peak. |

## Other mechanisms

* [Stock solver evidence](stock/EVIDENCE.md) includes [premature transfer](studies/Stock041/results.md) and a [finite brake](studies/Pulse042/results.md) that still permits impact. The CPU and GPU tests use spheres, removing convex face selection from the comparison.
* [First approach](studies/Brake040/results.md), [integrated travel](studies/Motion043/results.md) and [impulse withdrawal](studies/Trace044/results.md) isolate CPU behaviour. Check the time-weighted impulse against displacement as well as final momentum. The CPU observations do not reveal internal GPU visits.
* [Joint speed limits](speed-limit/README.md) strongly changed the first step from 5 µm of existing overlap. The high limit was a simulation control. Compare work at the fixed support and [free-body momentum](../experiments/C3-Checks/README.md) before accepting a correction.
* [Rotation storage](rotation-storage/results.md) holds angular rates fixed while testing numerical precision. [Sleep transitions](studies/Sleep-Transition/results.md) separate a pose mismatch from a retained velocity. The [motion screen](sleep-motion/results.md) evaluates a possible delay. A CPU wake jump remained.
* [Runtime correction speed](../correction-limit/) is an independent update problem. The fixed-setting grip cannot expose it.

## Offline verification

From this directory run `python3 -B verify.py` with Python 3.11 or newer and the standard library. It verifies file digests, checks six original scene records and twenty recovery summaries, reconstructs impulse moments from twenty CPU traces and runs the study checks in temporary copies. Those include 27 recorded geometry streams, seven corner histories, yaw replay and rejection tests, the speed-limit experiment, a free-body model, rotation and sleep. No PhysX installation, GPU or network is needed.

The checks operate on recorded data. Native executables, USD scenes and workstation paths are excluded. The module records retain scene and binary digests. Published manifests and redacted log digests cover these copies. Historical source digests identify the measured inputs even where a full native run is unavailable. The solver studies include selected tables and methods. Their original host and build archives are outside this release.

Upstream notices are retained in [PhysX-LICENSE.md](PhysX-LICENSE.md) and [PhysX-Apache-2.0.md](PhysX-Apache-2.0.md).

Assisted by Codex
