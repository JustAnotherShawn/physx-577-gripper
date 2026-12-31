# Did the second push cause the launch?

The left jaw still has 0.99142 mm of clearance at the start of frame 135. The plate is stationary. The incoming left jaw speed is about 30 mm/s. A constant-speed extrapolation gives about 0.120 mm over 4 ms. The direct check is the signed gap at that instant. Both the recorded cooked hulls and the GPU distance calculation show clearance. Clipping the selected faces sends the opposite result to the solver. A positive separation inside the contact offset is an ordinary speculative contact. A reported 10.99 mm intersection here contradicts the geometry.

| Frame | Jaw | Independent signed distance (mm) | GPU before clipping (mm) | GPU after clipping (mm) | Net X impulse on plate (N·s) | Plate energy after step (J) |
|---:|---|---:|---:|---:|---:|---:|
| 135 | Left | +0.99142 | +0.99142 | −10.99143 | −1.32460 | 1.855 |
| 136 | Left | −10.56925 | −10.56923 | −10.57080 | +1.97373 | 1.505 |
| 139 | Right | −21.14327 | −21.14325 | +0.56671 | −0.93188 | 0.057 |
| 142 | Right | −23.17498 | −23.17500 | +0.30670 | 0 | 0.057 |
| 143 | Right | −23.76626 | −23.76628 | −23.99514 | −1.19960 | 1.819 |

At frame 135 the [face selector](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L589-L675) admits the opposite face at the tolerance boundary. Ranking by signed distance puts it first. The near plane falls outside the strict comparison window. The [clipping path](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpunarrowphase/src/CUDA/cudaGJKEPA.cu#L898-L995) accepts near-parallel faces of the opposite sign. The reported depth is approximately the plate thickness plus the actual gap. At frame 139 the initial overlap is genuine and the final single point suggests clearance. This conflict lasts through frame 142. Positive separation can still produce impulse if closing quickly enough.

## What feeds the reaction

The gripper fingers are articulation links. GPU TGS [dispatches their contacts separately](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solverMultiBlockTGS.cu#L891-L899) from the rigid-body edge experiment. [Constraint preparation](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L738-L829) uses separation minus rest distance, normal, contact position, linear and angular velocity, articulation response, restitution and solver parameters. The accumulated normal impulse starts at zero at line 826. [The solver](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L440-L530) updates the gap for motion within the step, combines its bounded correction speed with normal velocity and target speed, then applies just the change of the limited impulse. Each update can change linear and angular motion. The old velocity is part of the next state. A previous frame’s impulse is not reapplied as a force.

The first two steps change plate X momentum by −1.324601 and +1.973730 N·s. The normal callbacks agree within 0.000001 N·s using the plate sign. The equivalent mean net X forces are −331 and +493 N over 4 ms, with no instantaneous peak inferred. Friction can contribute to the net X impulse later when normals tilt. The drive’s 100 N limit applies to the joint drive. It is not a limit on plate contact force.

## How rotation changes the second contact

Using the end-of-frame-135 jaw poses, holding the plate fixed leaves 0.557 mm of clearance on the left. Translating the plate centre of mass without rotating gives 2.809 mm of penetration. Allowing just the measured change in orientation around the old centre gives 7.202 mm. Applying both changes gives 10.569 mm. These [eight pose combinations](measurements/step_two.csv) use [the same measured vertices](measurements/step_two_vertices.csv). They are static evaluations, without a new solver pass.

The [independent point calculation](measurements/jaw_geometry.csv) follows a point at the positive Y side of the jaw. The actor origin moves 3.375 mm, rotation moves that point another 7.753 mm toward the jaw, and the jaw moves inward 0.434 mm. Subtracting 0.991 mm initial clearance gives about 10.571 mm of overlap along X. This differs slightly from the shortest separating translation. The actor origin and centre of mass are distinct.

The [moment audit](measurements/moments.csv) reconstructs the world-space callback positions from the host's local coordinates. The first two active points are 109.970 mm below the plate’s centre of mass. Their normal impulses give 0.145666 N·m·s about Y. The plate's measured angular momentum change about Y is 0.145168 N·m·s. That is within 0.35% in this direction. It explains the source of the turn. The callback excludes tangential impulse. Gyroscopic integration, contact motion, damping and rounding also limit this comparison. The second step changes the sign of the moment.

The second hit reduces plate translational energy from 0.712 to 0.176 J. Rotational energy rises from 1.143 to 1.330 J. Their sum falls by 0.350 J. The solver starts with two intersecting rigid solids because of the previous step. Agreement on its depth does not establish the exact corrective force a physical gripper would exert. Material compliance and the microscopic impact history are unknown.

## Why the motion seems instantaneous

The [motion table](measurements/launch.csv) uses the 1.24 kg mass times the change in centre velocity. Rotational energy uses the recorded principal inertia and the angular velocity transformed to body coordinates. This is plate energy only. The gripper and drive can exchange energy with it. At 10 mm, frame 157 has the largest X impulse, 2.664 N·s in magnitude. The plate reverses direction eight times along X. After frame 160 there are 339 identical linear velocity readings. Gravity is zero. At 9.999999 mm the first false contact is frame 140 after five steps with reported clearance. It leaves contact much later. See [exit motion](measurements/exit_motion.csv).

Full contact captures from five new processes reproduce all 500 printed STATE records for each comparison with the earlier run. Both stock reruns have all 81 and 910 point records respectively. V5 at 10 mm has 536. The host calculations use the measured 8-vertex hulls with identity local poses and scale, and 15 possible box separating axes. A positive geometric reading bounds the separation from below. A negative value gives the shortest separating translation. Each comparison uses the preceding pose. Device printing can perturb later motion. The [matched records](measurements/jawtrace.csv) identify the relevant step and jaw by relative translation in the recorded pose window, and compare each GPU result with a matching point in the uninstrumented run. [Clipping records](measurements/clipping.csv) also show the frame minima. No host log position is taken to identify a GPU frame.

## Should the grip still produce force?

Yes. The test input gives one driven prismatic joint a 400 N/m stiffness. The second joint mimics it at unit gearing. The probe sets the closing target to zero. At rest a 5 mm displacement gives about 2 N of generalized spring force. Both jaws move by the same magnitude. Virtual work for an inward displacement dq balances the drive force times dq with two equal resisting forces times dq. With symmetric contact and negligible speed and acceleration, the expected inward force per jaw is therefore 400 × 0.005 / 2 = 1 N.

The original 9.9999 mm case and V5 10 mm case each have no normal impulse for reported frames 135–143. On frame 144 the original has about 1.147 and 1.138 N in opposite directions. V5 gives 1.148 and 1.138 N. These are normal impulse sums divided by 4 ms. The small overshoot at first loading is outside the static calculation.

V5 on frames 160–200 has 4.99891 mm mean driven displacement. The near-static prediction is **0.999783 N per jaw**. The [independent callback sums](measurements/pinch.csv) give **0.999784 N on the left and 0.999790 N on the right**. The net force is close to zero because the jaws oppose one another. After the plate sleeps, missing reports are not interpreted as zero holding force. The near-static estimate uses the measured joint displacement and the specified stiffness and neglects damping, mimic error and compliance. It is a consistency check, not experimental calibration.

## What the speed limit controls

The original actor and both jaws report 3 m/s as the maximum depenetration velocity. The [articulation preparation](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/artiConstraintPrep2.cu#L637-L680) uses the tighter of the pair’s limits. The cap applies to the correction speed inside the normal row. The resulting impulse also depends on velocity, effective mass, other contacts, the articulation and the remaining solver passes.

At the authored 64 position iterations per 4 ms, the substep is 62.5 µs and the [ordinary contact bias coefficient](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/lowleveldynamics/shared/DyCpuGpuBiasCoefficient.h#L25-L34) is 0.25. A raw depth of 10.991 mm would request about 44 m/s in the overlap term on an initial unmodified rigid contact row, before the 3 m/s limit. This is a scale calculation, not a measured substep velocity. The separate [GPU contact solver](https://github.com/NVIDIA-Omniverse/PhysX/blob/6dc53585d7db07346f53d0598a5fd3bfdce47d8d/physx/source/gpusolver/src/CUDA/solver.cuh#L482-L517) uses updated separation and current normal speed and revises the impulse on each pass.

Five [live speed tests](measurements/limits_test.csv) used one host executable with an optional plate-only setting. The two fingers retained their original limits. The three 10 mm runs all start the impact with the same pre-step geometry and the same reported −10.99143 mm separation.

| Limit (m/s) | First X impulse (N·s) | First spin (rad/s) | Peak drift (mm) |
| ---: | ---: | ---: | ---: |
| 3 | −1.32460 | 15.7469 | 1870.418 |
| 1 | −0.40947 | 4.8664 | 29.675 |
| 0.1 | −0.01313 | 0.1565 | 1.508 |

At 9.9999 mm, the 3 and 0.1 m/s runs give identical printed states. Their normal holding loads are available in the [baseline pinch table](measurements/pinch.csv). Changing the limit does not address how an input with positive separation became a deep contact. None of the proposed collision patches alters this limit.

## Does the corrected gripper still react to a real intersection?

The [six matched restarts](measurements/restarts.csv) use the live RTX 3090. They restore the plate pose, linear velocity, angular velocity and both joints’ positions and velocities from the published 0.6.4 run. Each pair uses one host executable and the original 10 mm scene. The GPU libraries are shipped 0.6.4 and V5. Their measured initial bodies match within each pair. These are fresh starts. They do not import earlier contact points, the simplex, friction history or internal solver state. Reapplying the orientation slightly rounds the plate quaternion. The norm of the difference stays below 0.000000085. Frame numbers below refer to the intended source frame. The first fresh solve is always step zero.

| Source | Signed box value (mm) | Build | First reported minimum (mm) | Points | First net X impulse (N·s) | Plate kinetic energy before → after (J) | Offset at 2 s (mm) |
|---|---:|---|---:|---:|---:|---|---:|
| 135 | +0.99142 | Shipped | +0.99141 | 2 | 0 | 0 → 0 | 0.0057 |
| 135 | +0.99142 | V5 | +0.99140 | 8 | 0 | 0 → 0 | 0.0008 |
| 136 | −10.56925 | Shipped | −0.58108 | 2 | +1.030 | 1.855 → 0.060 | 2575.7 |
| 136 | −10.56925 | V5 | −10.56925 | 1 | +1.818 | 1.855 → 1.102 | 6.5 |
| 139 | −21.14327 | Shipped | +0.56673 | 1 | −0.932 | 1.501 → 0.057 | 2693.2 |
| 139 | −21.14327 | V5 | −21.14327 | 4 | +0.252 | 1.501 → 2.146 | 1314.4 |

The shipped restart does not reproduce the original failure at 135 or the original full depth at 136. It does reproduce the hidden penetration at 139. History and last-bit changes are not separable here. The first-contact diagnosis relies on the uninterrupted runs and GPU clip records. The restarts test the response at common initial states.

### Which way are the surfaces moving?

[The direction calculation](measurements/exit_axis.csv) checks face axes and all nonzero cross products of box axes. Positive signed distance change means opening. The independent check transports the two measured poses by their starting twists for 0.1 and 1 µs without solving any contacts and measures the new signed box values. At the second restart the left jaw penetration initially grows at 3.35011 m/s. V5 sends an impulse opposing that motion. At the third restart the plate already moves along the shortest exit from the right jaw at 2.08971 m/s.

For the third pose the minimum translation axis is a plate face normal. At the right jaw’s supporting vertex, project the relative point velocity onto this normal. The plate point velocity is centre velocity plus angular velocity crossed with the vector from centre to the point. This calculation gives 2.08971328 m/s and the shorter finite difference gives 2.08971345 m/s. The [initial four V5 normal speeds](measurements/exit_axis.csv) are all opening, at 2.090, 2.568, 3.145 and 2.665 m/s. The only active normal impulse is on the slowest point. In the stock restart, the reported normal acts in the opposite direction.

V5 gives the plate another 0.645 J on that first step at 139. The jaw kinetic energies and a simple spring energy estimate are in the restart table. The reduction in nominal spring energy is about 0.00091 J. The initial intersection is deeper than the plate thickness and is not a physically valid starting configuration for rigid bodies. The simulation must choose a way to undo it. It would be unsound to infer an experimental rebound from this numerical recovery. [The first 30 steps](measurements/restart_steps.csv) show how the overlap clears. A later collision at fresh step 27 changes the outgoing velocity again. The final offset should not be attributed solely to the first recovery impulse.

## Same incoming motion, different correction speeds

Six live V5 runs use the same host with an optional plate speed limit. The initial poses and velocities match the corresponding V5 restart. The measured normal and separation of every first contact match its reference. All other body limits remain unchanged. First-step normal impulse is the sum of magnitudes reported by the contact callback. Energy change is for the plate only, including its spin.

| Source frame | Motion | Limit (m/s) | First normal impulse (N·s) | Plate energy change (J) | Final speed (m/s) |
|---:|---|---:|---:|---:|---:|
| 139 | Opening | 3.0 | 0.276453 | +0.644901 | 0.69068 |
| 139 | Opening | 2.2 | 0.000000 | -0.001830 | 0.64067 |
| 139 | Opening | 2.0 | 0.000000 | -0.001681 | 0.64360 |
| 139 | Opening | 0.1 | 0.000000 | -0.001681 | 0.59030 |
| 136 | Closing | 3.0 | 1.817084 | -0.753314 | 0.00957 |
| 136 | Closing | 0.1 | 1.019316 | -1.794785 | 0.06786 |

With the surfaces opening, 3 m/s gave a 0.276 N·s normal impulse and added 0.645 J to the plate. Both 2.0 and 2.2 m/s ended with zero reported normal impulse. We expected a small one at 2.2 m/s. The correction still altered the motion. After the step the two overlaps differed by 0.357 mm. With the surfaces closing, a 0.1 m/s limit still gave 1.019 N·s. That lower limit also changed the spin. The test distinguishes correction from impact, without establishing a universally correct setting.

See the [six comparisons](measurements/rates.csv) and the [first 30 steps](measurements/rate_steps.csv).

Our simple initial-row estimate does not predict the final accumulated impulse at 2.2 m/s. The 2.0 and 2.2 m/s experiments have 12.736 and 12.378 mm of remaining geometric overlap after the first solve. A zero normal callback does not prove that earlier passes did nothing. We did not instrument the articulated solver inside these runs. Net X momentum changes also include tangential motion. At 139 the plate is already moving when restored. Its final offset exceeds one metre in every setting tested. Reducing the extra kick cannot undo the motion it already has.

## Interpretation

For the original uninterrupted gripper, fix the sign and choice of contact at the point of generation. Check the supporting feature and lever arm as well as the depth. An early rejection of every fast impulse would suppress genuine impacts. The preservation checks include the loaded grip, a closing overlap, the fixed tipping boundary and the ordinary free-corner impact. In the separate 4 ms nominal free-corner fixture the original first normal impulse is about 396 µN·s. No speed setting in these diagnostics is proposed as a default.

Recovery after a deeply intersecting start is a separate solver question. A useful next comparison would keep the same contact geometry and velocity constraints while measuring how much of the position repair remains as outgoing motion. Assess remaining penetration, relative separation speed, impulse and angular momentum together. The reported measurements do not uniquely determine the real rebound of a compliant physical gripper.

Assisted by Codex
