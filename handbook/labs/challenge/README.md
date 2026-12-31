# The second push

Twenty three-body restarts on two GPU builds at the same source revision. No robot controller. See [protocol](protocol.md), [stock](stock.csv), [V5](v5.csv), [stock calls](stock-steps.csv) and [V5 calls](v5-steps.csv).

## The most revealing two calls

Test 14 starts with a stationary 10 mm plate turned one degree about its centre. The initial width between the fingers is 10.2 mm. Rotation puts the two diagonally opposite edges about 0.38944 mm into the jaws. The rigid model here assigns no stored elastic energy to that intersection. Drive effort and gravity are zero. This is a deliberately inconsistent starting pose. No claim is made that a real compressed part would store no energy.

Stock also launches the plate from rest. At +1° the first two calls reach 1.738 and 1.802 J on stock, versus 3.674 and 9.524 J on V5. Stock peaks much later at 12.198 J after 17.4 ms. At −1° stock peaks at 8.381 J after 34.5 ms, below the V5 peak of 9.524 J at 0.2 ms. Choosing just one angle or one instant changes the verdict.

| Time in µs | Left gap in mm | Right gap in mm | V5 kinetic energy in J | Plate spin in rad/s |
|---:|---:|---:|---:|---:|
| 0 | −0.38944 | −0.38944 | 0 | 0 |
| 100 | −0.30748 | −0.31883 | 3.67365 | 39.54 |
| 200 | −0.14186 | −0.16120 | 9.52372 | 63.67 |
| 300 | +0.04340 | +0.04745 | 9.52336 | 63.67 |
| 400 | +0.03022 | +0.03009 | 9.52326 | 63.67 |
| 500 | −0.04641 | −0.06035 | 0.00108 | 0.36 |
| 600 | +0.00768 | +0.01105 | 1.27629 | 23.28 |

The second call on V5 adds 5.85007 J. By then all four points with reported impulse above 10⁻⁷ N·s have positive relative normal speed at the start of the call, between 0.942 and 1.032 m/s. These values reconstruct the entering velocity field at reported contact locations. They do not measure the internal speed at each solver iteration. Other constraints can reverse a point mid-solve. The two signed gaps are still negative and shrinking in magnitude.

At 200 µs the plate centre is 3.76 µm from its starting point. Its two opposite pushes create torques of the same sign. Using the rounded contact reports to estimate the impulses on the plate gives about −0.06211 and −0.06234 N·m·s around world Z in the second call. The observed angular momentum change around its centre is −0.11337 N·m·s. The balance leaves +0.01108 N·m·s unresolved by those reported vectors. No specific source is assigned to this difference. Test 15 flips the initial angle and reverses the spin, with nearly the same peak energy. By 500 µs the plate has crossed through clearance and both jaws overlap it again. At 600 µs the energy has risen again.

## Controls

Both V5 cases 8 and 9 start with 0.06726 J. Reversing translation and rotation switches the contact surface from moving in to moving out relative to the left jaw. The centre always moves opposite the lower edge in these two initial states. The two measured first-call energies are 1.92117 and 1.91391 J. A candidate that uses only the direction of the centre velocity will misclassify the incoming motion.

All thirteen V5 starts with geometric overlap crossed the energy review threshold. None of the seven separated starts did. The first significant nonzero impulse on V5 ends at 200 µs in the two opposing approaches, the oblique case and the pure rotation test. The case leaving the near jaw first responds at 3.8 ms on the opposite side. Both stationary clearance controls stay still. The isolated 2 µm overlap produces a peak of 0.699 mJ. Case 0 reproduces the earlier SLOW 2 across all 500 reported states, all contact records and all shared exact pose words.

With stock, 18 of the 20 trials cross the energy threshold, including all five moving trials started in clear space. Seventeen end above 1 µm of penetration, compared with none on V5. Across all 20 pairs V5 has a lower peak in 17, an equal peak in 2 and a higher peak in 1. End depth alone would hide the large second push. Peak energy alone would miss the need for real braking. The cases were deliberately chosen to expose failures and do not estimate a real-world incidence rate.
