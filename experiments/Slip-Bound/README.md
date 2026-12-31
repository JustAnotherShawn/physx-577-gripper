# How far must slip depart from a straight path?

[Experiment index](../README.md) · Historical simulation notes · Slip-Bound

For the flat GPU SYNCPOSE reversal on 308, consider the upper left anchor in the plane of the pad. Its measured Y,Z slip changes from (−4.055, +1.829) to (+2.160, +15.788) µm/s. In the direction (−0.911594, +0.411092) both projections are positive, at least **4.448 µm/s**. The measured friction impulse on the plate projects onto that direction at **+0.35288 mN·s**.

If friction always acts directly against slip, the projected slip must reach zero or go negative during the call. Otherwise every force contribution projects negatively and cannot yield the measured impulse. The actual velocity path would have to depart from the straight segment between endpoints by at least 4.448 µm/s. Call 309 needs 4.609 µm/s at that site. This is a lower bound on distance in velocity space, independent of when or how strongly each contribution acts.

## Scope

The test assumes a consistent pair of material points at each anchor, dry isotropic sliding friction or sticking at zero slip, and a net impulse equal to the sum of those physical contributions. It uses Y and Z projections of tangent quantities reconstructed from the initial contact normal and the two endpoint motions. A moving point of application, changing normal or a spring model can violate these assumptions. Endpoint reconstruction and rounding errors are outside the bound. The reports alone cannot show that friction did positive work. Physical time and solver iteration number are different. A trace should preserve both and distinguish changes to a trial impulse from momentum transferred over physical time.

Across 480 anchors on calls 300–309, 320 have a bound above 1 µm/s and 96 above 10 µm/s. At least one anchor exceeds 10 µm/s in 40 of the 120 sampled calls. The largest bound is 49.10 µm/s on the original host's flat CPU call 309. These are deterministic comparisons on a small set of trajectories.

## Included tables

[bounds.csv](bounds.csv)

Assisted by Codex
