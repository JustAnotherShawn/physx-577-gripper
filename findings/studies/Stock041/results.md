# STOCK041 · The response before contact survives on stock PhysX

Assisted by Codex

**The unmodified 0.6.4 CPU and RTX builds both reversed 18 of 24 approaches when a boundary command should have brought the plate to rest before contact.** Neither device uses a solver hook or a contact modifier in this test. At 64 position and 16 velocity iterations every first-call record matches BRAKE040. Changing the position iteration count changes the time window in which that early impulse appears.

| Requested position / velocity iterations | CPU and RTX first-call impulses over 0.1 µN·s, out of 24 | CPU / RTX reversals | Largest reverse speed mm/s | Worst first-call fraction delivered on a genuine strike |
|---|---:|---:|---:|---:|
| 32 / 16 | 24 | 24 / 24 | 3.338 | 99.9996% |
| 64 / 16 | 18 | 18 / 18 | 2.861 | 99.9997% |
| 128 / 16 | 6 | 8 / 6 | 1.907 | 99.9998% |
| 64 / 1 | 18 | 18 / 18 | 1.907 | 66.272% |
| 64 / 0 | 0 | 0 / 0 | 0 | 26.923% |

All 24 cases have positive clearance at the end of free flight, even accounting for the realized command. The 128 / 16 CPU additionally reports four positive impulses of at most 0.00001456 µN·s. Two reverse the plate by a tiny amount. All measurements remain in the tables. All six real strikes are detected in every configuration. Turning off velocity iterations leaves those strikes with only 26.9% to 33.3% of the required first-call impulse. That setting fails the load test.

## What the timing model explains

In the last velocity passes, a positive remaining gap permits closing at the gap divided by the duration of one position interval. Faster closing triggers an impulse even if travel has already ended. The earlier CPU packet study identified that calculation directly. This stock experiment measures outputs. Its forecast of early impulse share agrees to within 7.2 parts per million of a full strike on both devices across the six modes. This is a numerical time window. No wall-clock delay or inherited overlap is necessary.

## What remains

With the command withheld, the stock CPU has a second discrepancy. Across the same 24 later arrivals, six two-call totals fall short by over 0.1 µN·s. The worst shortfall is 24.316 µN·s. RTX stays within 0.00034 µN·s. BRAKE040's modified CPU stayed within 0.00029 µN·s. A matching first call does not establish matching subsequent motion. The CPU builds and host paths differ, so these data alone do not isolate the cause of the second-call divergence.

The largest plate and jaw momentum residuals across all cases stay below 0.00065 and 0.00032 µN·s respectively. First-call overlaps on genuine strikes reach 1.577 nm. The brake is an instantaneous velocity increment on the plate. A separate experiment tests a bounded force. This axial fixture does not establish the cause of every gripper launch or provide a general engine fix.
