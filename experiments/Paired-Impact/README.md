# A jaw can finish open and still have pushed

[Experiment index](../README.md) · Historical simulation notes · Paired-Impact

**A coupled calculation that keeps the first impact matched an independent event solver exactly in 31,360 rational cases.** Simply projecting once for position and again for velocity failed 724. Every failure involved a first jaw that had already pushed before the opposite side hit and opened it. Dropping that earlier impulse makes the final state depend on whether the simulation step was split.

This is a closed-form test for two geared, passive, rigid jaws and a translating plate with frictionless, perfectly plastic impacts. It assumes no overlap initially and counts a hit at the end of a step. No PhysX engine change, tilted body, external drive, friction or finite contact compliance is tested here.

## A physical discontinuity within this ideal model

Take jaws of 26.5 g each moving inward at 10 mm/s and a stationary 159 g plate. With 156.25 nm clearance on each side, both strike at 15.625 µs and everything stops. Now decrease one clearance by 0.5 nm and increase the other by 0.5 nm. One jaw arrives at 15.575 µs, the second at 15.775 µs. The plate leaves at 1.25 mm/s in the direction of the first push, carrying the second jaw with it. Swapping the clearances reverses the motion. The first jaw receives no further pressure, but its 397.5 µN·s still counts. There is no energy gain. Of the 2.65 µJ initially available, 0.165625 µJ remains.

In exact arithmetic the same exit speed occurs for arbitrarily small positive differences giving distinct impact times. A tie is a different impact law. See edge.csv for the sweep with fixed mean clearance. The smallest offsets are mathematical limits, far below the resolution of these native scenes. Real materials have finite contact duration. This result cannot decide whether a physical gripper would respond this way, or whether a solver should group numerically ambiguous contacts. It does distinguish a change in arrival order from sensitivity to the order of object creation with identical geometry.

## The two calculations

Let m be the combined jaw mass, M the plate mass, g the two entering gaps, s their rates (positive opens) and h the duration. Set d = 1/m + 1/M, r = (M−m)/(M+m), and B the matrix with diagonal 1 and off-diagonal r. Normal impulses J change rates by d B J. Time-weighted impulses W = ∫(1−t/h)dJ change displacement by h d B W. Both impulses and time weights must be nonnegative, with W ≤ J componentwise.

The plain calculation projects q = g/h + s onto nonnegative final gap rates of travel, solving q + B w ≥ 0 with w ≥ 0 and zero componentwise products. Here w = d W. It then projects the original speeds s on just the rows with zero final gap, obtaining k = d J. These are two small coupled solves. The first controls displacement and the second controls exit speed. Projection is in the original mass metric.

For r ≤ 0 a push cannot open the opposite jaw. Once a face has pushed it stays closed, including at a second impact. Thus physical W and J satisfy these two complementarity problems. The response is positive definite, so the solutions are unique. This reasoning also covers an isolated or simultaneous impact for either sign of r. A face that merely grazes without a push contributes zero.

For r > 0 an impact can release the other face. Only two distinct free arrivals within the step require an order check. A push increases the opposite gap rate, so an unreachable face cannot be made reachable. Use cross multiplication to identify the earlier arrival i, keeping ties simultaneous. For the other face j,

w_i = −q_i           k_i = −s_i
    Q = q_j + r w_i
    if Q > 0             w_j = k_j = 0
    otherwise            w_j = −Q,  k_j = −s_j − r k_i

The first pair follows from free approach followed by zero gap speed at i. Q is the other face's extrapolated end gap divided by h with only that impact. If the second hit occurs, its incoming speed is s_j + r k_i. Its impulse reopens i, whose positive outgoing speed no longer invalidates the earlier impulse. At Q = 0 the second hit changes velocity without changing travel. Return gaps h(q + B w), rates s + B k, J = k/d and W = w/d. Neither impact time needs explicit division.

## Checks and limits

The independent reference flies to each collision and projects feasible body velocities at that time. The grid includes 14,440 no-hit cases, 14,328 with one impact time, 2,592 with two, and 2,494 with an endpoint impact. All 724 errors of the plain calculation changed velocity, 702 changed displacement, and 460 violated W ≤ J. That inequality alone misses the remaining failures.

## Included tables

[edge.csv](edge.csv) · [grid.csv](grid.csv) · [histories.csv](histories.csv)

Assisted by Codex
