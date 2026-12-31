# A sideways push with no net squeeze

[Experiment index](../README.md) · Historical simulation notes · Slide

Two free 1 kg spheres slide past each other at equal and opposite speeds. When they start 500 µm too close, one gives up **0.15625 N·s of sideways momentum** in 100 µs. Its speed along the contact normal ends exactly where it started. Neither sphere has a motor or an external load.

## Where the sideways impulse comes from

V5 is the geometry baseline. UNBIAS removes the initial overlap from the normal velocity calculation. Both still use that overlap to estimate how much friction a contact can support. In this controlled test, that estimate predicts the sideways impulse on UNBIAS within 0.00000024 N·s.

At 500 µm overlap and zero initial normal speed, the arithmetic for the single contact is simple.

1. Dividing the depth by 100 µs gives **5 m/s**. This is a value in the friction estimate. The spheres are moving sideways.
2. The reduced mass of two 1 kg spheres is 0.5 kg. Multiplying by 5 m/s gives a 2.5 N·s estimate. The TGS preparation code uses one quarter of it as a minimum, giving 0.625 N·s.
3. The solver takes the larger of this minimum and the accumulated normal impulse. With friction coefficient 0.25, this allows **0.15625 N·s** of tangential impulse. The spheres slide fast enough to reach the limit.
4. The first sphere’s measured Y speed falls from 1 to 0.84375024 m/s. The other sphere receives the opposite impulse. They spin up to about 24.2 and 25.0 rad/s. Their combined kinetic energy falls from 1 to 0.77103 J.

The same estimate predicts friction when the spheres are already moving apart at 0.5 m/s. With 500 µm overlap the tangential impulse falls to 0.140625 N·s. With no overlap and no approach it vanishes. A real impact at 0.5 m/s produces 0.25 N·s normal and 0.0625 N·s tangential impulse at the same friction coefficient.

The calculation follows `artiConstraintPrep2.cu` lines 775, 816 and 846 and `solver.cuh` lines 520–531 in V5. A joint can transmit a reaction through a neighbouring link. That is one reason the engine estimates a minimum for friction. Any revision must also hold a real load.

## A separate conservation problem

With friction set to zero, both builds preserve the endpoint velocities and the 1 J of kinetic energy in the same 500 µm setup. On V5 the sphere centres move apart along X by 300 µm in total. Their angular momentum about the pair’s centre rises from **0.03075 to 0.03105 kg·m²/s**. The increase is 0.98%. There is no spin to account for it.

For these initial velocities, the orbital angular momentum equals the X distance between the centres multiplied by 1 kg·m/s. Moving the centres increases the moment arm even though the velocities stay the same. On UNBIAS, X spacing and angular momentum remain unchanged and the bodies still overlap. A geometry repair needs to say which state represents the intended physical trajectory. An initially intersecting pair alone cannot tell us how it got there.

## What was verified

The [numerical forecast](slide-forecast.csv) was recorded before either build ran. Thirty cases, each with 4 and 64 position passes, produced **120 of 120** normal and tangential measurements inside the declared 0.0002 N·s tolerances on UNBIAS. Both builds used the same executable. The CPU and starting states matched. The checks independently recompute linear momentum, angular momentum and kinetic energy from the logged positions, velocities and spins.

The measurements are net changes across a call. They cannot exclude a normal impulse that the solver applies and takes back inside that call. This experiment uses a deliberately invalid starting overlap to isolate solver behaviour. It does not establish the correct response of a real compliant material.

## Included tables

[balances.csv](balances.csv) · [slide-forecast.csv](slide-forecast.csv)

Assisted by Codex
