# Why the plate gets ahead before the strike

[Experiment index](../README.md) · Historical simulation notes · Clock-032

In all 24 SEATKEEP combined CPU cases, the plate initially lagged the physical solution for three position updates. By update 16 it was ahead in every case. The first interval with a physical right strike starts after 57 to 63 updates. At that point the extra plate travel was 0.0985 to 0.1288 nm.

## Separating the errors

Sample the continuous seated velocity at the end of each update. Using that velocity for the entire update overestimates travel while the motor accelerates the pair. On its own this explains **115% to 151% of the observed excess**. The remaining speed errors partially cancel the effect.

In impulse units, scale travel error by plate mass divided by call duration. The integration contribution is +0.699 to +0.772 µN·s. The difference in inferred drive impulse contributes −0.0201 to −0.0166 µN·s. The departure from seated velocity contributes −0.181 to −0.076 µN·s. One early right update in ID 176 contributes −0.101 µN·s. Rounding contributions are below 0.0001 µN·s. The ranges span different cases.

To check this directly, let u be plate speed, v mean opening speed, m the geared mass, M plate mass, B their sum, and D the signed drive impulse inferred from jaw momentum. With e the plate momentum residual and stars denoting ideal seated quantities, the per-sample identity is

B(u − u*) = m(u + v) − (D − D*) − 2 J_R + e.

The packet order is right first. Read the plate speed before R and each jaw speed before its own update. The right row does not directly change the left jaw. The independent continuous exponential solution is checked against a power series at each sample.

## A check on centering

Reintegrating the same measured velocities with endpoint averages cuts the largest absolute plate displacement error to 0.0446 nm. This improves all 24 plate and approaching-pad displacements. It improves the seated gap in only five cases. This calculation holds measured velocities fixed. Changing the live integrator will feed back into contact and drive speeds.

## Included tables

[compiled.csv](compiled.csv) · [last.csv](last.csv) · [prefix.csv](prefix.csv) · [schedule.csv](schedule.csv)

Assisted by Codex
