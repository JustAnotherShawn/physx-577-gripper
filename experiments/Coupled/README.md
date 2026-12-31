# Solving grip and contact together

[Experiment index](../README.md) · Historical simulation notes · Coupled

In a small mechanical model we can keep both jaws stationary at 1 N per side, release on command and stop a genuine impact. The key is to use the motor and the jaw coupling in **both** the calculation of contact impulse and the resulting change in velocity.

This is a mathematical reference tested on the Mac. No GPU solver code changed. It omits friction, travel stops, velocity and force caps, and changes in the contact geometry within a step. It cannot by itself resolve a missed collision or decide how to repair an initial overlap.

## How a plausible impulse can still add energy

One jaw starts touching a stationary plate. The other has 0.2 mm clearance. The two 26.5 g fingers are coupled, the plate has mass 1.24 kg, and the single 400 N/m spring with 80 N·s/m damping is closing the jaws. In one 62.5 µs interval both methods compute the same **121.803 µN·s** impulse.

| How the impulse changes velocity | Final gap at the touching jaw | Kinetic plus spring energy change |
|---|---:|---:|
| Include the drive and coupling in the response | 0 nm | −6.29 nJ |
| Correct the impulse calculation alone | 12.39 nm | +18.99 nJ |

In the second case the computed impulse is too strong for the response used to move the bodies. The jaw moves away despite a positive end-of-step reaction. The separate mechanical balance also fails.

## Reference calculation

Let M be the generalized mass matrix. Row b measures the velocity error in the jaw coupling, row g maps velocity to drive speed, and rows of N give normal separation rates. The coupling starts aligned. The motor has stiffness k, damping d, target minus current position e, and acts for time h. A prime denotes transpose.

U = inverse(M)
    P = U − (U b′)(b U) / (b U b′)
    a = h (d + h k)
    G = P − a (P g′)(g P) / (1 + a g P g′)
    free velocity = G (M initial_velocity + h k e g′)
    end velocity = free velocity + G N′ J

Choose nonnegative impulses J such that each final linearized gap is nonnegative and the impulse at each positive final gap is zero. The matrix linking the impulses to the gap rates is N G N′. Shared contacts have off-diagonal terms. The reference solves the small system jointly by testing which contacts carry load.

With fixed target, initially valid gaps and no other applied work, the end velocity satisfies

change in kinetic plus spring energy
      = −J′ initial_gaps / h
        − h d (g end_velocity)²
        − ½ velocity_change′ M velocity_change
        − ½ k (h g end_velocity)²

All terms on the right are nonpositive. An existing overlap reverses the sign of the first term. In the undriven test, forcing 1 µm of overlap clear in one interval produces 6.51 µJ from rest. Ignoring old penetration avoids the kick but leaves the full overlap.

## Checks and limits

Two independent formulations matched over 1,865 cases including single and opposing contacts, rotating targets, dense mass matrices, opening, separation and two degenerate cases. One formulation eliminates the drive and coupling algebraically. The other solves for their impulses explicitly. The largest difference in any generalized velocity component was 3.28 × 10⁻¹⁵. These checks establish agreement with the equations of this model.

Contact timing remains a separate problem. On the centred approach, the exact impact occurs at 63.44 µs. With 63 equal intervals in 4 ms, the first interval ends almost exactly at impact. The endpoint method delivers just 0.00101 mN·s by then, against about 1.33 mN·s for an instantaneous plastic impact. By the end of 4 ms the totals agree within 0.001%. A whole-step impulse check alone would miss that difference.

## Included tables

[benchmark.csv](benchmark.csv) · [negative.csv](negative.csv) · [step_counts.csv](step_counts.csv) · [summary.csv](summary.csv)

Assisted by Codex
