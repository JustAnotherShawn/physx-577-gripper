# Repeated impacts under load

[Experiment index](../README.md) · Historical simulation notes · Loaded

A test of the ideal contact model exposed a case where **infinitely many real impacts fit inside one simulated step**. The time between hits shrinks in a geometric sequence. We can calculate where it ends, the impulse on each body and the energy loss without choosing a speed at which to stop.

This is an independent mathematical stress test of a reduced system. It does not establish that the original gripper follows this sequence.

## A case we can check by hand

Two independent pushers A and C can each push B from behind. They can pass through one another. All three masses are 0.125 kg. Starting speeds are 1, 0 and 1.5 m/s. A already touches B and C starts 7.45058 nm away. Constant external forces are +4000, −2000 and +2500 N. Impacts are perfectly inelastic. There is no friction.

A and B initially move together. C catches B after 7.45025 ns, releasing A. Its load brings A back, knocking C free. The returning speed halves on each hit. When A is free its relative acceleration towards B is 30,000 m/s². When C is free the corresponding value is 12,000 m/s².

| Quantity | Independent calculation |
|---|---:|
| Time from the start until the impacts accumulate | 100.016391 µs |
| Common position at that time, with surface offsets removed | 0.143364 mm |
| Common speed | 2.033530 m/s |
| Total dissipation through that time | 0.0729241 J |
| Subsequent normal forces from A and C | 2,500 and 1,000 N |
| Common speed after 488.28125 µs | 6.692708 m/s |

All [12 quantities checked against the hand calculation](hand-check.csv) agreed to its stated precision. The mean contact forces over the repeated impacts after C first arrives are 2,083.33 and 1,208.33 N. Substituting the later steady values of 2,500 and 1,000 N for that interval would assign the wrong impulses.

## Deciding how far to advance

For this alternating sequence, assume one pusher is moving with B and the other has just arrived with positive closing speed. With positive masses and constant forces, compute the common acceleration from total force divided by total mass. Each pusher must have strictly positive force left after subtracting its own mass times that acceleration. Only then does each released pusher return and the alternation continue indefinitely. A zero reaction can be consistent with staying together without implying a continuing alternation.

For a released pusher departing at relative speed w and closing under relative acceleration a, the return takes 2w/a. After each catch the newly released speed is scaled by the arriving pusher’s mass divided by its mass plus B’s. Multiply the two successive factors to get q. The sum of the first two flight durations divided by 1 − q gives the remaining time to accumulation.

At the limit the positions and velocities coincide. Centre-of-mass motion gives the state. Momentum balance gives each total contact impulse and the difference between external work and kinetic energy change gives dissipation. When a call ends earlier we advance only through whole pairs of returns, scaling velocity differences by q raised to the number of pairs. We then finish the remaining partial motion explicitly.

One counterexample shows why equal speeds alone cannot end a sequence. Use unit masses, initial contact on both sides, speeds 0, 0.75 and 0.75 m/s, and forces 2, −4 and 2 N. After 0.25 s all speeds equal 0.5 m/s but A is still 93.75 mm behind B. At 0.5 s the positions coincide but the speeds differ. They stay together from 1 s.

The checks cover 2,592 uniform-acceleration cases with an exact reference, 4,320 load cases with mirrored runs, 108 comparisons to explicitly stepped impacts at three stopping points each, a quadratic arrival, 101 signed holding loads and 36 overlap cases. In the initial implementation a 60-event guard stopped a 100:1 mass-ratio case and rounding moved one exact limit outside the step. The revised code sums complete pairs, computes the accumulation duration from rational values of the represented inputs and checks both cases. It retains a guard for unresolved events and uses finite precision.

The model rejects pre-existing overlap by default. The optional mass-weighted position projection accounts separately for the change in external potential. For example, moving a 10 N load back by 50 µm adds 500 µJ of potential energy even if velocities are untouched. This projection remains a diagnostic.

The segment table covers example unit-mass cases. It omits intervals handled by the geometric formulas. The accumulation table reports complete sequences that end inside the test window, across all mass choices.

## Included tables

[hand-check.csv](hand-check.csv) · [loaded-motion.csv](loaded-motion.csv) · [overlap.csv](overlap.csv) · [tails.csv](tails.csv)

Assisted by Codex
