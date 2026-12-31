# Where the plate loses its speed

[Experiment index](../README.md) · Historical simulation notes · Pivot

**The large change happened over eight position passes in half a millisecond.** As the opposite edges started pushing, the solver reduced most of the impulse it had already assigned to the original supporting edges. The earlier motion remained in the pose. The last velocity pass made a smaller correction. This sequence repeated with the initial tilt reversed.

This is a seated 10 mm plate passing through vertical on an RTX 3090. The original closing impact remains a separate test. The fingers were linked and driven, with a 0.10 N upward load on the plate and gravity off. The GPU used the V5 narrowphase, the small-angle rotation change and diagnostics. All four traces reproduced the corresponding uninstrumented PHASE runs through 92 ms.

## Following the pressure

Each schedule has two simulation calls over 84–88 ms. Both use 64 position passes in total, each lasting 62.5 µs. They differ in where the first call ends. The final velocity visit in each call consumes no simulated time. All measurements in the table refer to the first call. The original edges are the lower left and upper right for +0.25°, reversed for −0.25°.

| Initial tilt | Boundary | Peak original impulse, mN·s | After position passes | After velocity pass | Reduction from peak |
|---|---|---|---|---|---|
| +0.25° | 86.5 ms | 4.541 | 4.541 | 4.411 | 0.130 |
| −0.25° | 86.5 ms | 4.571 | 4.571 | 4.471 | 0.100 |
| +0.25° | 87 ms | 4.514 | 1.164 | 0.704 | 3.810 |
| −0.25° | 87 ms | 4.552 | 1.572 | 1.025 | 3.526 |

All four predictions recorded before the trace runs passed. Each peak exceeded 3 mN·s. The early schedules lost less than 1 mN·s of that peak. The late schedules lost at least 2 mN·s. The first 40 passes in the two schedules are close but already differ slightly. Changing the call duration changes some solver inputs from the start.

In the late schedules, the opposite edges first received impulse on passes 39 and 40 while the solver still estimated positive gaps of 0.258 and 0.127 µm. The normal approach speeds exceeded the remaining gap divided by one pass. That anticipatory push is physically plausible. The original impulse peaked on pass 40 for both tilts. During passes 41–48, the original edges lost 3.350 / 2.980 mN·s and the new edges gained 4.753 / 4.654 mN·s. Positive tilt appears first in each pair.

The travel check in PHASE missed by 56.8 / 40.3 nN·m·s² when confined to the reported final contact impulses. Integrating the actual internal velocities instead brings the discrepancy to 0.069 / 0.270 nN·m·s² in those same two calls. Over all eight measured calls the horizontal discrepancy stayed below 0.82 nm and the angular discrepancy below 0.078 µrad. We can now account for the movement made before those impulse reductions.

## Following the energy

During passes 41–48 of the longer first call the plate lost 15.84 / 14.84 µJ of kinetic energy. The new pushes removed more energy from the plate than reductions on the original edges did. The following ledger is in µJ. Rows describing the two fingers are separate from rows describing the plate.

| Operation during those eight passes | Positive tilt | Negative tilt |
|---|---:|---:|
| Plate, additional impulse at new edges | −10.72 | −10.42 |
| Plate, reductions at original edges | −5.31 | −4.59 |
| Plate, additional impulse at original edges | +0.23 | +0.44 |
| Plate, remaining change | −0.03 | −0.26 |
| Fingers, all normal updates | +13.01 | +11.87 |
| Fingers, linkage constraint | −7.23 | −4.59 |
| Fingers, motor update | −4.88 | −4.78 |

The final velocity pass then removed 0.77 / 1.01 µJ from the plate. Over the full 84–88 ms window, including spring and applied load, the late schedules lost 17.81 / 16.48 µJ against 4.14 / 4.14 µJ for the early ones. The 86.5 ms schedule still overlapped by 0.410 / 0.430 µm at 88 ms. No schedule here resolves the overlap.

## Testing what starts a reduction

The normal solver in `solver.cuh` updates a finger and the plate immediately after each row. A later row can see both velocities changed. We replayed each four-row contact patch from its own measured input, first matching every original update. We then suppressed only positive increments from the new edges in that patch, resetting to the original inputs before the next visit.

On the left for the positive tilt, the sum of changes to original rows over passes 41–48 shifted from −1.985 to +0.200 mN·s. For the reversed tilt the corresponding right-side result shifted from −2.029 to +0.148 mN·s. The other side retained its reductions of 1.365 / 0.951 mN·s. That side has no earlier positive update in the same patch to remove. The within-patch order therefore accounts for part of the response. The second side needs a test of the incoming velocities and the linkage between visits. These local replays do not predict a full modified run. Removing the opposite contact would suppress a real hit.

The accompanying ideal four-site calculation excludes an impulse at either old edge **at the instant of the plastic impact**. It gives a unique loss of 0.4831 / 0.4838 µJ at that instant on the projected, overlap-free trajectory. Pressure before that instant is allowed. The calculation cannot tell us how much energy a finite, overlapping GPU call should lose.

## Capture integrity

The Mac checked the received manifests, build and patch hashes, loaded module, scene and executable. Each run matched all 441 host records of the corresponding control. The four raw captures contained 167,016 device packets in total. Four host writes interrupted device lines in the positive late run and one did so in the negative late run. The initial observer flagged the former. We preserved that flag, identified unique boundaries using the packet widths and control text and reproduced the separately supplied host and device streams byte for byte. No records were filled in. The path-masked startup lookup diagnostic was present throughout. Live module checks confirmed the expected GPU binary.

[Isolated contact updates](isolate.csv) · [Patch endpoints](patches.csv)

## How the checks work

We divide the 84–88 ms interval into the first 40 position passes, any further position passes before the boundary, the first velocity pass and the second call. A velocity pass can change kinetic energy without moving the body during that pass. One pass is 62.5 µs of simulated time for every position pass. Iteration numbers here start at one.

The plate calculation uses the measured solver velocities before and after each contact patch. For each normal update, multiply its signed change in impulse by the recorded response. Dot that change in velocity with the midpoint momentum to recover the change in kinetic energy. The angular components inside the solver already include the square root of the frozen inertia. A second calculation uses each row's projected contact velocity and inverse effective mass. The remainder includes friction work and floating-point arithmetic. A withdrawal reduces a previously accumulated impulse. Every accumulated normal impulse must stay nonnegative.

We check each finger before and after the contact rows, the constraint linking the two fingers and the motor. The ledger distinguishes energy moving between the plate and fingers from the change in the whole system. The full comparison includes both kinetic energies, stored spring energy and work by the applied load. Individual solver operations can add or remove energy before the next operation. Their work depends on the order and prior state. Clipping a row in isolation would change the later rows too.

To check travel, integrate the recorded plate velocities over the position passes. Compare horizontal travel and the angle obtained by composing the small rotations against the measured pose. The timing measure S uses the signed change in angle times inertia plus the signed change in horizontal travel times mass times 0.1305 m, with free drift removed. Its units are nN·m·s². A normal update contributes for the remaining duration, including its own position pass. The final velocity pass has no remaining duration. Weighting increments by time remaining and summing the running impulses over each pass yield the same result by construction. The independent comparison uses the actual exit pose.

## Included tables

[events.csv](events.csv) · [isolate.csv](isolate.csv) · [passes.csv](passes.csv) · [patches.csv](patches.csv) · [summary.csv](summary.csv) · [work.csv](work.csv)

Assisted by Codex
