# Friction during the hold and the opening call

[Experiment index](../README.md) · Historical simulation notes · Grip-Slip

**On opening, all 48 anchors report nonzero friction while every reported normal impulse is zero.** This occurs across both hosts, both processors and all three starting tilts. The anchor magnitudes lie between 137.75 and 183.10 nN·s. The effect is much smaller than the earlier 308–309 reversal.

## Opening at call 310

The flat GPU SYNCPOSE plate has 596.715 nN·s of unexplained linear impulse before including the anchors. Including them leaves 0.00782 nN·s. Their Y angular impulse is −0.00078451 µN·m·s. Together with nominal damping of −0.00042880 this accounts for the measured −0.00121317 µN·m·s change. Across all 12 cases, the greatest linear residual after including the friction reports is 0.02678 nN·s.

The checked GPU source predicts a minimum normal impulse for articulation friction. Under physx/source, see gpuarticulation and gpusolver, specifically gpusolver/src/CUDA/artiConstraintPrep2.cu lines 775–856 and gpusolver/src/CUDA/solver.cuh lines 520–532. For each of the four contacts per jaw I used the preceding body velocities, plate angular damping factor 1 − 0.05 dt, measured point, separation and normal, and world inertia. With n pointing toward the plate and r measured from its centre of mass,

vrel = n · (vplate + ω × r − vjaw)
    response = 1/mplate + (r × n) · I⁻¹(r × n) + (nx² + 0.025)/mjaw
    estimate = max(0, −separation/dt − vrel) / response
    predicted magnitude per anchor = 0.25 × mean(estimate) × 0.5 / 2

The prediction matches all 48 anchor magnitudes within 0.000052 nN·s. The two flat GPU SYNCPOSE values are 159.875 and 163.668 nN·s per left and right anchor. The earlier overlap supplies the estimate even when the final normal impulses vanish. This is an enabled allowance, and whether it is exhausted depends on the solver. The impulse evidence cannot exclude intermediate normal reactions.

A clean driver control would change both friction coefficients from 0.5 to 0.25 immediately before 310. Check that the material change takes effect, that the trajectories through 309 and the contact geometry at 310 agree and that reported normal impulses remain zero. If both anchors remain saturated, predict 79.938 and 81.834 nN·s each. Record changes to anchor positions, counts or history. This diagnostic tests the floor and gives no reason to halve friction in a real grasp.

## The preceding hold

For each recorded world anchor, take the plate velocity plus ω × r and subtract the jaw velocity. Project onto the tangent plane with the pad's summed normal direction. Track the plate material point to the end of the call. Match adjacent reported anchors on the same pad by minimum total squared world distance. A spatial match does not establish solver history identity.

On 308 the upper left GPU SYNCPOSE flat anchor reports +1.00026 mN·s along Z. Its vertical relative velocity goes from +1.829 to +15.788 µm/s. The full tangential impulse has positive dot product with both endpoint slip vectors. On 309 the same holds with +0.99147 mN·s. The upper left reported anchor stays fixed in world space from 307 to 308 and moves 5.588 nm essentially along the normal into 309. At both transitions its positions agree with the previous point carried by the jaw. On 308 all four anchor positions are unchanged, even though the corresponding plate points would have moved by about 18–34 nm.

A fixed positive multiple of the net anchor vector combined with linear interpolation between those two endpoint velocities would violate instantaneous passive friction at this anchor. But neither assumption is measured. For the **sum** of four anchors, applying their net impulses at midpoint velocity gives −0.686 nJ on 308 and +1.011 nJ on 309. The actual work cannot be recovered from endpoint states.

A conditional bound helps illustrate the ambiguity. Assume each anchor's tangential velocity remains within ε of its endpoint mean while impulse acts, and total impulse variation summed over anchors is at most µ times total reported normal impulse. Then work differs from the midpoint estimate by at most ε µ Jn. With ε set to the maximum half endpoint difference, the interval is [−36.53, +35.16] nJ on 308 and [−32.55, +34.57] nJ on 309. All 120 hold intervals span zero. Neither the assumed speed bound nor the impulse-variation bound is guaranteed inside an iterative solve. At opening the data directly contradict the latter bound from final normal reports. To resolve the work question record the relative tangential velocity immediately before and after each applied impulse increment, its direction, and the stored bias separately.

## Included tables

[opening.csv](opening.csv) · [work.csv](work.csv)

Assisted by Codex
