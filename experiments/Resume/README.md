# Does removing the wake kick hide a real collision?

[Experiment index](../README.md) · Historical simulation notes · Resume

The combined sleep diagnostic preserved the predicted impulse, both final speeds and the predicted kinetic loss in all 12 commanded CPU and GPU impacts. On the stock GPU, two impacts had the same input speeds after wake but differed by 12.5% of the expected impulse depending on the direction of travel before sleep.

## One-dimensional reference

Two 1 kg spheres, one on a freely sliding prismatic joint and one unrestrained. Radius 1/64 m, zero restitution, friction, drive, damping and gravity. TGS with eight position passes and one velocity pass, 1/256 s per call. The slider is free along the impact axis. Start each triplet moving together at +1/1024, −1/1024 or zero m/s. Reset the wake counter before step 1. Wake before step 32 and change only B's velocity by −1/64 m/s in the impact tests. A second triplet stays awake. The saved readbacks distinguish the sleep state, wake, applied command and first completed call.

For equal masses the final common speed is (vA + vB) / 2. The impulse on B is (vA − vB) / 2 in N·s, here 1/128. Kinetic loss is (vA − vB)² / 4 in joules, here 61.03515625 µJ. Measure from the actual commanded input. This excludes work by the command and the deliberate energy removal on sleep. For the stock cases with a sleep gap or overlap this reference describes the intended aligned pair. It does not prescribe how to correct an existing overlap.

| GPU after wake | Gap before collision, µm | Impulse, mN·s | Momentum change, µN·s | Loss, µJ |
|---|---:|---:|---:|---:|
| Stock moving right before sleep | −3.814697 | 8.300781 | +976.5625 | 68.426132 |
| Stock moving left before sleep | +3.814697 | 7.324219 | −976.5625 | 53.167343 |
| Stock initially stationary | 0 | 7.8125 | 0 | 61.035156 |
| Combined diagnostic, all three | 0 | 7.8125 | 0 | 61.035156 |

The stock momentum discrepancy equals exactly one slider's pre-sleep momentum. Half that discrepancy appears in the contact impulse, a ±6.25% shift. The stock CPU hits the reference velocities on the first call but retains the pre-existing geometric error there. All six kept-awake controls and all six two-rigid trajectories were identical across builds in every recorded field. In the combined build the three-body chain remained aligned and all unforced cases held still for eight calls after wake including the floating root. No additional root change was required here.

## Open timing question

In this pair of launches all six isolated GPU articulations (fixed and floating) reported sleep at step 4 with the diagnostic and step 5 on stock. The first difference is only the sleep flag. The four moving cases differ in travel by a call. This pair cannot distinguish run variability from an effect of the change. CADENCE577 was requested to repeat both retained executables in alternating order. The early zero velocity readback in awake GPU cases also needs investigation.

## Recheck

Read scores.csv for all 72 trajectories, states.csv for component samples, impacts.csv for the 24 commanded collisions and changed.csv for every recorded field differing across builds. GPU 0 means CPU and GPU 1 means GPU. Lanes 0–2 are fixed sliders, 3–5 chains, 6–8 rigid pairs, 9–11 floating bases, 12–14 wake impacts and 15–17 awake impacts. The open gripper question involves driven contacts, friction, rotation and load. This test cannot establish a fix there.

## Included tables

The original analysis also used `states.csv`. That table is omitted from this selection.

[changed.csv](changed.csv) · [impacts.csv](impacts.csv) · [scores.csv](scores.csv)

Assisted by Codex
