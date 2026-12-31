# Continuous seating and the 64-visit approximation

[Experiment index](../README.md) · Historical simulation notes · Seat-031

The independent system solution, a separate power series and direct backward Euler iteration confirm item 031 at the stated precision. At 64 steps the raw half-clearance error is −0.153016 nm. Trapezoidal accumulation of the same numerical velocities leaves +1.042867 pm. Of that, 1.037451 pm is accumulated speed error and 0.005416 pm is quadrature error. The proposed hand correction leaves −0.020845 pm. Both corrections to item 030 also check out.

There is one qualification about order. With H held fixed the hand correction retains a small term proportional to h. For the linear state equation with generator A, the backward Euler result is (I − hA) raised to the power −H/h applied to the initial state. Expanding its logarithm gives the leading error in q as Hh times the final acceleration divided by two. Substituting into the hand formula leaves a coefficient

H (a(H) + a(0))/2 − (v(H) − v(0)) = −4.67285668 × 10⁻⁹ m/s.

This is the acceleration trapezoid error across the entire duration. Its small size explains why the ratio of successive residuals starts near four. That ratio falls to 2.36 at 1024 visits and 2.00022 at 2,097,152. The latter results evaluate the exact discrete modes directly. The script also iterates explicitly through 2048 visits.

For this smooth linear problem subtract Hh a_N / 2 from q_N to remove the full leading term. That leaves +0.021625 pm at 64 and does converge quadratically. Further subtract h² (H j_N / 3 − H² s_N / 8) for jerk j and snap s. The remaining error at 64 is −0.00000335 pm. This is a diagnostic for smooth constrained motion. No such expansion spans a collision.

## Included tables

[clock.csv](clock.csv) · [refinement.csv](refinement.csv)

Assisted by Codex
