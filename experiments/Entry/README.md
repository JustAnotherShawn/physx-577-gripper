# An edge can let go while the earlier push still matters

[Experiment index](../README.md) · Historical simulation notes · Entry

Two independent calculations agree on what should happen at the instant the plate goes vertical. In the ideal rigid case **the original two contacts must release**. Each opens at 4.053 mm/s. The other two take the impact and the plate keeps 99.84% of its spin. That is consistent with the earlier pressure having already moved the plate.

## The instantaneous impact

At the projected, overlap-free entry for the positive tilt the normal impulses on the new left and right contacts are 0.120405 and 0.094579 mN·s. The left contact sticks at 76.91% of its friction limit. The right slides. The jaws reverse from closing at 2.030 mm/s to opening at 2.027 mm/s. Only 0.48315 µJ of the 149.961 µJ kinetic energy is lost.

The independent projection matched the hand calculation to the quoted precision. The energy bound and contact exclusions in the proof leave only one admissible branch under the stated assumptions. Removing friction changes final angular speed by only 0.0155% but reduces the loss to 0.43640 µJ. This is a calculation for the instantaneous plastic impact. It excludes initial overlap and finite motor and load impulses during that instant.

## What the GPU does on the other side

In the longer PIVOT call we examined the first normal row on the pad that processes the original upper edge first. This is the right pad for the positive tilt and the left for the negative tilt. The gap used by that row becomes positive on pass 43 or 44, respectively. Pressure was already decreasing before the gap opened. By pass 46, the row saw outward motion of 4.58 / 4.88 mm/s and targets of −3.97 / −3.26 mm/s. That combination lets the solver reduce an earlier impulse.

We reconstructed every visit after the first from the previous exit, changes to the plate velocity while solving the opposite pad, and changes to this finger between visits. Each trial below changes a single input and resets to the actual measured state on the next visit. The entries are sums of signed changes on this one row during position passes 41–48.

| Local calculation | Positive tilt, mN·s | Negative tilt, mN·s |
|---|---:|---:|
| Recorded inputs | −1.438 | −1.070 |
| Ignore intervening plate velocity changes | −1.438 | −1.080 |
| Keep finger velocity at its previous exit | −1.846 | −1.697 |
| Set negative velocity targets to zero | −0.890 | −0.648 |

The negative targets explain about 38–39% of this row's net reduction under these local tests. Removing them leaves a substantial reduction. Holding the finger velocity fixed increases the reduction. Much of the outward motion was present when the preceding visit ended. A full rerun would change the later inputs, so these calculations cannot establish the outcome of a patch.

The next test asks whether predicting when the opposite edges will reach the pads gives the solver a better place to end the call. It uses new starting angles and checks the motion after crossing.

## Included tables

[comparison.csv](comparison.csv) · [sources.csv](sources.csv)

Assisted by Codex
