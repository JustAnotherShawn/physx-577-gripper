# Why the negative tilt stands out before waking

[Experiment index](../README.md) · Historical simulation notes · Wake-Ledger

In all six GPU runs the two jaws and plate were at rest and asleep from call 212 through 249. All recorded body and joint states stayed unchanged over those 38 calls. The 0.1 N upward load woke the plate at input 250. Both plate and articulation were awake by the end of the call.

**Only the negative-tilt GRIPBIAS run went to sleep with two diagonally opposite gaps.** Its plate had retained −19.050 µrad of pitch, about −0.00109°. The vertical variation in penetration across the 41 mm patch was 0.782 µm. At the centre line the left pad pressed into the upper edge but cleared the lower edge, and the right pad did the reverse. This is visible in the pre-wake geometry alone.

| GPU run | Sleeping pitch in µrad | Peak overlap in µm | Vertical depth span in µm | Lateral depth span in µm | Wake pitch rate in µrad/s |
|---|---:|---:|---:|---:|---:|
| Baseline flat | 0.000 | 0.640 | 0.000 | 0.301 | −205 |
| Baseline +0.25° | −3.456 | 0.601 | 0.142 | 0.167 | +594 |
| Baseline −0.25° | −2.107 | 0.733 | 0.087 | 0.318 | +809 |
| GRIPBIAS flat | −0.169 | 0.633 | 0.007 | 0.306 | −36 |
| GRIPBIAS +0.25° | +2.529 | 0.604 | 0.104 | 0.266 | −396 |
| GRIPBIAS −0.25° | −19.050 | 0.636 | 0.782 | 0.081 | +2,999 |

The flat and negative GRIPBIAS peak overlaps differ by only 3 nm. Their signed joint sums, measuring departure from mirrored jaw positions, are −1.179 and −1.172 µm respectively. Neither scalar separates them well. The vertical depth span does. This is a retrospective distinction among six trajectories. No threshold or causal prediction has been validated on independent runs.

## Geometry cross-check

Using only the sleeping poses and box vertices, solve for each plate face X coordinate at Y = 0 at the top of the pad and the bottom of the plate. Positive depth means penetration. Left upper/lower values were +0.595/−0.187 µm, right upper/lower −0.224/+0.558 µm. The average reported signed depths on call 250 were +0.592/−0.192 and −0.220/+0.563 µm. At the actual reported Y,Z points the largest discrepancy across all 48 contacts was 17.73 nm. The gradient of the reported depths independently gives −19.087 µrad. The geometry is consistent with a residual tilt still present at wake.

## Angular impulse on call 250

In the negative GRIPBIAS case the normal X impulses on the plate were +4.32690 and −3.66257 mN·s. Split the normal pitch impulse about the pre-call centre into the following contributions, in µN·m·s. The reference height is the mean Z of all eight contact points.

* Contact height relative to that reference, multiplied by each X impulse, contributed **+134.756**.
* Net X impulse acting at the reference height relative to the centre contributed **−86.678**.
* The remaining term from normal Z components was +0.00076. The total normal contribution was **+48.078**.
* Friction contributed **−19.785**, leaving **+28.292** against measured angular momentum change +28.292. The plate finished at +2,998.76 µrad/s and −9.778 µrad pitch.

The flat GRIPBIAS case gave +1.934 normal and −2.274 friction, leaving −0.340. Friction signs were inferred independently from linear momentum on calls 260–289. Across the six wake calls the largest linear residual was below 1.1 nN·s and the largest pitch residual below 0.00003 µN·m·s. Contact reports give accumulated impulses, so a positive impulse at a point initially separated does not establish simultaneous force across an open gap.

## Energy available during the wake

The closing target stayed zero. For joint 7 the nominal 400 N/m spring energy released is 200 × (q_before² − q_after²). The mimic joint adds no second drive. Closing 154.60 nm released **309.15 nJ**. Work by the 0.1 N load from centre displacement was approximately **5.00 nJ**. Plate translation gained 178.53 nJ, plate rotation 55.21 nJ and jaw motion 0.10 nJ. The 80.31 nJ remainder is compatible with losses. The endpoint calculation cannot measure pass-by-pass drive, friction, damping or constraint work. The spring alone has enough energy to account for the kick. This leaves its physical correctness open.

In the flat case the drive moved outward 0.93 nm, raising nominal spring energy by 1.86 nJ. Load work was +0.12 nJ and kinetic gain 0.015 nJ. That small energy deficit is on the scale of the single-precision pose and joint readbacks. It should remain unresolved.

A useful control is to wake the same sleeping state without applying the load and compare the first 4 ms. If the stored geometry dominates, the diagonal contacts, drive closure and large positive pitch impulse should persist.

## Included tables

[sites.csv](sites.csv) · [wake.csv](wake.csv)

Assisted by Codex
