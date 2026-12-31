# Jaw creation order in the tilted gripper

[Experiment index](../README.md) · Historical simulation notes · Jaw-Order

**Reversing jaw creation changed none of the 3,000 paired motion samples in the tilted gripper.** The CPU prediction held. The RTX prediction failed. In the separate zero-gap sphere control this same change altered every RTX endpoint. That result establishes an order dependence in the control. It cannot explain the gripper trajectories by itself.

The sole source change from TIMECUT577 off is the direction of the loop constructing the two links and attaching their shapes. The left joint retains the drive, the right joint still mimics it, and the physical actor labels are unchanged. We compared the mass, geometry, starting conditions, drive settings, contact information, pose and velocity words, sleep and wake state, loading and release.

## What did change

On CPU the link numbers exchanged in all 7,410 observer records. Every other field was identical. At −0.30° and −0.25° the right pad received the first positive normal impulse, and its contact row came first when both sides were visited at call 146. At +0.30° it was the left pad. All 3,705 paired pre- and post-update comparisons preserved the same physical side and order. This is consistent with the first arriving pair mattering more than link numbering in these histories. It is not proof of how constraints are scheduled.

On RTX the callbacks changed reporting order on calls 250–312 inclusive for all three tilts. These 189 changes coincide with the start of the applied load and extend into release. When matched by physical jaw and site, reported normals, friction anchors, geometry, impulses and resultant forces from those impulses were unchanged. RTX has no internal row trace here. An order change in the reports cannot establish an order change in the solve.

## Measurements for both orders

| Device | Start | Peak plate energy before load, µJ | Peak overlap, µm | Opposing impulse, mN·s | Peak Z travel under hold, µm | Final pitch, degrees |
|---|---:|---:|---:|---:|---:|---:|
| CPU | −0.30° | 114.059 | 0.857 | 180.020 | 0.00590 | −0.00084519 |
| CPU | +0.30° | 113.911 | 1.613 | 180.020 | 0.00944 | −0.00000483 |
| CPU | −0.25° | 108.839 | 1.236 | 180.014 | 0.00826 | −0.00002415 |
| RTX | −0.30° | 114.043 | 0.882 | 180.021 | 0.07879 | +0.00007730 |
| RTX | +0.30° | 113.902 | 1.156 | 180.007 | 0.92387 | +0.00088385 |
| RTX | −0.25° | 108.834 | 0.883 | 179.997 | 0.63913 | +0.00001449 |

Each history has 500 unsplit calls. Both jaws pushed throughout the 60-call hold. The last positive normal push occurred on 309. The later free pulse had no contact reports. All comparison screens passed against the original histories. The original physical discrepancies, including overlap, remain.

## What to distinguish next

In the tilted gripper the first left and right positive pushes occur on separate calls. The sphere impacts in SIBLING577 begin with both faces touching. BIRTHORDER577 varies the contact search margin and link creation order at fixed physical approach to test whether simultaneous and staggered first contact reports lead to different outcomes. Earlier reporting can affect speculative contact as well as ordering, so the first nonzero push and the actual trajectory must be compared separately.

## Included tables

[match.csv](match.csv) · [metrics.csv](metrics.csv) · [metrics_146.csv](metrics_146.csv) · [metrics_windows.csv](metrics_windows.csv) · [visits-calls.csv](visits-calls.csv)

Assisted by Codex
