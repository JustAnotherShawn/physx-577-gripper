# What changes when we move the jaws back?

[Experiment index](../README.md) · Historical simulation notes · Pose

A position correction cleared the resting overlap without launching the plate. The same correction needed repeating on **every one of 500 calls** when the plate began moving into the jaw. We cannot treat it as a physical fix.

We tested ten scenarios twice on the same FLOOR GPU build. One arm measured the poses, the other adjusted them before each call. The adjustment moved the plate and jaws along X, kept the two opening increments equal and minimized mass-weighted squared displacement within joint travel. We recorded both sides of every adjustment. Independent checks reconstructed the signed gaps from the three cooked boxes.

| During a 0.10 N hold | Peak movement without edits | With edits | Peak depth before the next edit |
|---|---:|---:|---:|
| 10 mm aligned | 0.00 µm | 0.00 µm | 0.34 µm |
| 10 mm tilted 3° about Y | 23.51 µm | 58.58 µm | 2.55 µm |
| 1 mm, delayed load | 42.77 µm | 41.57 µm | 0.08 µm |
| 2 mm, delayed load | 0.00 µm | 4.68 µm | 0.12 µm |

Both resting cases cleared 500 µm of overlap and stayed at zero plate speed. The two clear approaches kept their initial 12.52 mN·s impacts. Position edits left stored velocities unchanged. Pose readback also showed tiny orientation changes and movements outside X of up to 30 nm.

The aligned hold required repeated corrections. At the measured stiffness of 400 N/m the positive changes in the ideal drive spring energy totalled 27.4 µJ over the 50 loaded steps. The tilted case totalled 172.8 µJ. These are estimates from joint position and target at the instant of each edit. They do not measure electrical input or energy delivered to the plate. The adjustments can also change orbital angular momentum when a body moves sideways.

The next test varies the number of position passes, stiffness and damping separately to identify why the jaws keep closing under steady pressure.

## Included tables

[summary.csv](summary.csv)

Assisted by Codex
