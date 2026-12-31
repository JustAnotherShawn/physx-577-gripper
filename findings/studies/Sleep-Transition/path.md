# Three moments in one sleep transition

This map accompanies the fixed-base COAST577 experiment. Line numbers refer to the checked native source at commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`, under `physx/source/`. The three moments below have different effects on publicly visible state.

## 1. A counter expires

At `gpuarticulation/src/CUDA/forwardDynamic2.cu` lines 3286–3306, a change from a positive maximum link wake counter to zero raises the articulation deactivation flag. At `gpusolver/src/PxgContext.cpp` lines 747–770 the GPU readback code flags both island graphs and zeroes the host copies of link and joint velocities. Lines 776–805 copy the updated values into the host representation. The graph operation at `lowlevel/software/include/PxsIslandSim.h` lines 629–633 marks the node ready for sleep. Other nodes can still keep the island awake.

In the original moving COAST pairs the GPU returned zero for both the joint and link velocities one step before either sleep flag was set. The opposing rigid body still reported its incoming speed. The CPU did not show this discrepancy. Both patches below leave that earlier readback code alone.

## 2. The island sleeps

`lowlevel/software/src/PxsIslandSim.cpp` lines 1952–1980 test the whole island. Lines 905–920 queue its nodes by type. A dynamic island is a group of bodies connected through the solver. The rigid route in `simulationcontroller/src/ScPipeline.cpp` lines 2645–2679 rolls back the pose, updates cached geometry and clears velocities. The articulation route at lines 2695–2706 calls `putToSleep`. In `simulationcontroller/src/ScArticulationSim.cpp` lines 314–383 the corresponding pose rollback is commented out. The method clears host velocities and requests an update.

SETTLE changes only the decision to restore the old rigid pose. For an island containing an articulation it retains the integrated rigid poses. The existing cache and velocity code still runs. The per-type counts and island lookup are in `lowlevel/software/include/PxsIslandSim.h` lines 349–354 and 578–579. The guard covers other rigid bodies in that island, including ones connected through an intervening rigid. A missing contact edge, stabilization freeze or CCD interaction could change the result. Tests must include separate rigid islands to check the old behavior there.

## 3. Cleared velocities must reach the device

The GPU stores solved joint rates in `gpuarticulation/src/CUDA/forwardDynamic2.cu` lines 3025–3033. The scene's update call routes through `gpusimulationcontroller/src/PxgSimulationController.cpp` lines 498–500 and `gpusimulationcontroller/src/PxgBodySimManager.cpp` lines 118–139. Queueing an articulation marks its membership in the update list. Each property has a separate flag.

STILL uses `setArticulationDirty(eDIRTY_VELOCITIES)` at the end of the host's sleep operation. The helper at `simulationcontroller/src/ScArticulationSim.cpp` lines 622–625 sets the flag and makes the same update call. The normal joint setter uses that flag at `simulationcontroller/src/ScArticulationJointCore.cpp` line 206.

- `gpusimulationcontroller/src/PxgSimulationController.cpp` lines 1933–1934 and 2248–2252 reserve space and copy the joint rates only when flagged.
- `gpusimulationcontroller/src/CUDA/updateBodiesAndShapes.cu` lines 836–852 and 911 apply the flagged data and set the update mask.
- `gpuarticulation/src/CUDA/forwardDynamic2.cu` lines 557–573, 654–694 and 742–751 load joint rates. The separate root velocity path at lines 764–768 requires independent tests.

The ordinary GPU scene uses a host controller. Direct GPU API scenes automatically disable sleeping in `physx/src/NpPhysics.cpp` lines 353–356. A successful fixed-base test would not establish free-base behavior. A separate wake with a genuine input is necessary to check preservation of newly requested motion.

Assisted by Codex
