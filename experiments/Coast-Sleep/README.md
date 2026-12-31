# Two touching spheres drift apart on wake

[Experiment index](../README.md) · Historical simulation notes · Coast-Sleep

**Stock PhysX reproduced a one-step position mismatch on both CPU and GPU. The GPU also resumed motion after reporting zero speed.** In the clearest case the spheres already had a gap and the contact report showed zero impulse. The moving link resumed its exact original velocity. The CPU kept both bodies at rest. The experiment isolates two effects without a motor, a gripper model or an external load.

## Test

Two touching spheres of radius 1/64 m and mass 1 kg translate together at ±1/1024 m/s. Their relative speed starts at zero. The left sphere can move freely along X on a prismatic joint with a fixed base. The right sphere is an ordinary dynamic rigid body. With no drive, damping, gravity, friction or restitution, no relative motion is required. Sleep intentionally removes motion. A consistent stop at either end of a step should preserve the separation.

The time step is 1/256 s with eight TGS position passes and one velocity pass. Each sphere travels exactly 1/262144 m per step, or 3.814697265625 µm. We supplied short wake counters, reset them once after the first step and let the engine decide when to sleep. We issued wakeUp() to both objects before step 32 and applied no force. The long-counter controls, zero-speed pairs and pairs of ordinary rigid bodies shared the same scene. All ten control lanes maintained zero gap and zero reported impulse.

## Two different times at sleep

At the end of step 4, both spheres had advanced together and both still reported awake. The GPU already reported zero speed for the articulated link and joint while the ordinary rigid body still reported its original speed. The CPU reported both original speeds.

At the end of step 5, both were asleep. The link advanced one further step while the rigid body retained its previous position. No contact impulse was reported before wake. Both objects still reported zero velocity immediately after the wake commands, before simulating step 32.

## First simulated step after waking

| Path | Initial travel | Gap at rest, µm | Contact impulse, µN·s | Link velocity, mm/s | Right velocity, mm/s | Kinetic energy, µJ |
|---|---|---:|---:|---:|---:|---:|
| CPU | Right | −3.814697 | 0 | 0 | 0 | 0 |
| CPU | Left | +3.814697 | 0 | 0 | 0 | 0 |
| GPU | Right | −3.814697 | 488.28125 | +0.48828125 | +0.48828125 | 0.238419 |
| GPU | Left | +3.814697 | 0 | −0.9765625 | 0 | 0.476837 |

The rightward GPU result exactly fits an equal-mass plastic impact if the link re-enters at its original speed and the other sphere starts from rest. Reversing direction removes any need to resolve overlap. The link again acts as though it retained its former speed. After eight wake steps the positive gap reaches 34.332275 µm on GPU and remains at 3.814697 µm on CPU. The CPU's negative gap closes over subsequent calls even though its reported endpoint velocities stay zero.

In either GPU direction the pair's change in X momentum from the reported rest state has magnitude 0.9765625 mN·s. An internal contact impulse cancels in that sum. The prismatic X direction has no drive or active limit. This isolates a discrepancy between the exposed rest state and the subsequent trajectory. It does not identify which internal buffer supplied the speed. The original incoming energy of the pair was 0.953674 µJ. This is a partial return of motion after sleep, with no evidence here of a net gain over the entire run.

## What the evidence establishes

One checked native host from commit 6dc53585d7db07346f53d0598a5fd3bfdce47d8d ran once per GPU library, with the pristine static core. The loaded stock and experimental V5 libraries produced byte-identical logs, including the CPU and GPU portions. Each process recorded 984 state samples, 24 setups and 24 wake inputs. The audit verified the requested source hashes, executable and module evidence. The pose treatment appears in multiple releases. Only the tested binaries have runtime evidence here.

ScPipeline.cpp restores the previous rigid pose at line 2655. ScArticulationSim.cpp leaves the corresponding link restore commented out at line 323. A separate diagnostic tests changing just that timing for rigid bodies in an island with an articulation. It may leave the velocity problem intact. The original gripper impact remains under investigation.

## Included tables

[history.csv](history.csv) · [scores.csv](scores.csv) · [wake.csv](wake.csv)

Assisted by Codex
