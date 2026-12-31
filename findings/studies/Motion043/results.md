# MOTION043 · Which displacement does the contact solver use?

Assisted by Codex

When the CPU solver used the displacement accumulated directly from the jaw velocities, it retained the expected total impulse in all 24 late arrivals within 0.000284 µN·s. Reconstructing the displacement by subtracting rounded world centres caused six shortfalls. Updating the joint position more accurately while continuing to subtract the world centres made the count worse. The preregistered numerical predictions classified all 120 second calls correctly using a 0.1 µN·s threshold. These are passive, axial, uninterrupted impacts. This test does not address the original GPU face selection, a braking pulse or general contact recovery.

| Second-call CPU mode | Solver travel | Joint update | Short of expected in 24 late arrivals | Maximum absolute error in µN·s | Largest endpoint overlap in nm |
|---|---|---|---:|---:|---:|
| Off | Centre difference | Ordinary | 6 | 24.31588 | 0.6901 |
| Pose | Centre difference | From cumulative motion | 10 | 38.41878 | 0.6899 |
| Motion | Integrated velocity | Ordinary | 0 | 0.000284 | 0.9314 |
| Both | Integrated velocity | From cumulative motion | 0 | 0.000284 | 0.6224 |

The first changed jaw travel and raw gap for all six off-mode failures occurred on position visit 1 of the second call, after just one integration. For IDs 19 and 22, the remaining clearance at the first velocity pass was 0.67206 nm. Dividing by the 0.9765625 µs interval permits 0.68819 mm/s of closing speed. Multiplying by the reduced mass of about 35.33 g accounts for the 24.316 µN·s deficit. The frozen model produced all 120 second-call plate and approached-jaw centre positions exactly. Its maximum discrepancy in the second impulse was 0.001368 µN·s.

The motion and both modes matched all 60 prior BRAKE040 blocks of 320 CPU packets. Their public poses still differ, so equal impulse cannot certify pose accuracy. With the switch off on call two, the 180 public records match the pristine STOCK041 run. Every RTX control matched across all four launches. Only the CPU switch changed. All 38,400 packet pairs replayed exactly. Maximum plate and gear momentum residuals were below 0.000646 and 0.000313 µN·s, respectively.

The six arrivals already due on the first call still had endpoint overlaps up to 1.577 nm. The first-call early response was common to the late trials and remains present. These modes are diagnostic. The results isolate where one error enters and show why correcting only the displayed joint position cannot guarantee a better solve.
