# Investigating the PhysX 10 mm gripper

At the start of frame 135, the nearest measured jaw still had **0.99142 mm of clearance**. The GPU distance query agreed. Face selection and clipping turned that gap into **10.99143 mm of reported penetration**. The plate received an impulse of −1.32460 N·s along X during the next 4 ms. One step later there really was an overlap. The distinction matters when testing a repair.

Open [the interactive guides](../guides/README.md), the [five studies](studies/README.md) or the [frame-by-frame explanation](labs/support/launch.md). This handbook records the investigation of [PhysX issue 577](https://github.com/NVIDIA-Omniverse/PhysX/issues/577). It describes simulations. **V1 through V5 are historical experiments.** Results for any later candidate require its own measurements.

| Question | Where to look |
| --- | --- |
| Why did 10 mm fail after an update? | [Version history](docs/history.md) · [centre swaps and width sweep](labs/original/README.md) · [source history](labs/support/history/README.md) |
| How do I trace the engine? | [Three field guides](guides/README.md) · [source map for point order](labs/support/engine-path.md) |
| Should a supported object turn? | [Torque and balance](labs/support/balance.md) · [hand calculations](math/edge/REPORT.md) · [comparison](math/edge/README.md) |
| Which impulses survive? | [Recovery and reactions](docs/reactions.md) · [impact and feasibility calculations](docs/maths.md) · [timing controls](labs/support/timing.md) |
| What could still go wrong? | [Support and release](labs/support/README.md) · [twenty paired starts](labs/challenge/README.md) · [coasting jaws](docs/coast.md) · [independent setter control](labs/setting/README.md) |
| How do I test a change? | [Test procedure](docs/testing.md) · [case definitions](labs/challenge/protocol.md) · [saved measurements](tests/README.md) |

## Recheck offline

From this directory with Python 3.10 or later, standard library only, run

```sh
python3 -B verify.py
```

The [checker](verify.py) validates file digests, tests the recorded before/after clipping signs and centre words, compares nine sets of binary32 poses and velocities, balances jaw impulses and plate work, and checks peaks and endpoints across paired histories. It runs the edge arithmetic, compares the independent checkpoints against four measured traces in a temporary copy, reruns 18 short impact forecasts and reproduces the feasibility table. See [calculation instructions](docs/maths.md) for the optional longer edge simulation.

## Evidence boundaries

This text edition retains measured tables and selected numeric logs. It omits the submitted scene, SDK and GPU binaries, interactive pages, build directories and most raw device streams. The three guides describe the wider investigation. References to other traces and diagnostic tools describe the original method. Only the linked evidence is included here. Rechecking the tables cannot establish which library ran or regenerate the GPU observations. Repeating a live experiment requires the corresponding source, scene, instrumented or unmodified build and hardware. The [test procedure](docs/testing.md) explains the controls.

Frame numbers are zero-based. Use the start time and duration for comparisons across restarts. A positive gap means separation. A negative gap indicates overlap. A normal callback alone cannot show when a surface was struck. No physical robot was tested.

Upstream notices are retained for [PhysX](guides/licenses/physx-LICENSE.md), [OVPhysX](guides/licenses/ovphysx-LICENSE.txt) and the [source tree](guides/licenses/LICENSE.md).

Assisted by Codex
