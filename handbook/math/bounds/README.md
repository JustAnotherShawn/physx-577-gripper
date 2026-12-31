# Simultaneous velocity bounds

Run `python3 -B feasible.py` to reproduce [the results](results.csv) using the [device contact rows](../data/device_P.csv) and [baseline motion](../entry/logs/stick-0/original_10-1.log). No GPU is required.

Each jaw is allowed to open at 0.1 m/s horizontally for the whole 5 µs call. This is favourable for the plate. It is a hypothetical choice of velocity at the recorded geometry. The jaws' actual incoming motion can differ.

| Call start | Least spin | Energy at least spin | Least plate kinetic energy | Spin at least energy |
|---|---:|---:|---:|---:|
| 830 µs | 31.070 rad/s | 4.821 J | 4.061 J | 36.579 rad/s |
| 835 µs | 48.712 rad/s | 7.035 J | 6.927 J | 50.617 rad/s |

These bounds ask for at least 3 m/s separation at both left points. The right points can close no farther than their initial gaps. At the least-energy solution the second left point separates slightly faster than 3 m/s. Demanding exactly 3 at both left points raises the energy minimum to the values in the middle column.

## Assumptions and cross-checks

The normalized row normals are parallel up to sign. Let n point from the left jaw toward the plate. The plate speed along n at a point is v + (r × n) · ω, where v is the centre velocity projected onto n and r runs from the recorded centre of mass to the point. A jaw opening adds 0.1 times the X component of n to the relative separation speed. The plate term enters with opposite signs on opposite jaws. The right-hand lower bound is minus the initial gap divided by the 5 µs interval.

For the spin minimum, eliminate v by pairing each left lower bound with each right upper bound. For the kinetic energy minimum, retain v and weight it by the plate mass, and weight the components of spin in body coordinates by their principal moments of inertia. Tangential centre velocity has zero benefit here. For both convex quadratic problems, the script enumerates active constraints and verifies feasibility and nonnegative multipliers.

- `main` uses the nearest right row. `both` uses both right rows. The farther point imposes no additional constraint here. `exact` also imposes upper bounds on the left rates of 3 m/s.
- `closed` allows no additional right closure. `sat` substitutes the measured full-box clearance for the nearest reported gap, keeping the same lever arms. The latter reduces the 835 µs energy minimum to 6.808 J.
- As an independent check, the last columns advance the original boxes at each chosen constant velocity with rotation about the centre of mass. Both least-energy solutions in the primary test retain about 0.17 µm right clearance after 5 µs.
- This calculation ignores friction, acceleration, impulse feasibility, intermediate joint velocities and changing contact geometry. It bounds a simultaneous velocity request at fixed points. It does not constrain every intermediate solver pass or require that the engine realize the 3 m/s correction limit. A 3 m/s separation rate over 5 µs corrects only 15 µm of initial overlap.

Assisted by Codex
