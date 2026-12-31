# Two public velocity readings disagree during sleep

[Experiment index](../README.md) · Historical simulation notes · Link-Cache

After the two moving pairs went to sleep, reading each slider directly gave zero. Copying the same link's velocity to an articulation cache gave its previous speed, +0.9765625 or −0.9765625 mm/s. The cached joint speed and root speed were zero. The plate analogue did not move. This is evidence of stale reported state. It does not establish a physical impulse on wake.

The retained SYNCPOSE static core ran on both CPU and GPU with the original GPU library and the LIVEVEL library. In each process the discrepancy appeared in calls 5 through 11 for lanes 0 and 1 on both processors. That gives 28 differing samples per process, all during sleep. All other sampled links and joints agreed. The public motion histories exactly matched the earlier runs without cache sampling.

Call 4 shows a different issue. The original GPU library reported zero in six moving cases while awake, through both read paths. LIVEVEL corrected all six. It did not affect the later discrepancy during actual sleep. All 24 commanded collisions across the two processes still matched the coasting reference.

## Where to look

In the checked source at 6dc53585, DyFeatherstoneArticulation.cpp around line 334 reads link velocities from getMotionVelocities(). ScArticulationSim.cpp around lines 314–383 clears body and joint velocities on sleep but leaves that separate link array alone. The next host experiment tests a change at this point plus a pristine host control. This pair of runs alone cannot establish whether the earlier host changes introduced the discrepancy.

## Included tables

[cache_scores.csv](cache_scores.csv) · [cache_states.csv](cache_states.csv) · [held_scores.csv](held_scores.csv)

Assisted by Codex
