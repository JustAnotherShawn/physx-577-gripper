# PULSE042 · A real hit can finish with zero reported impulse

Assisted by Codex

We used the same approaching plate twice. In the decisive pair its gap was about 59.6 nm after 1 ms of travel. The jaws were still stationary and the plate still had its full approach speed. A 100 N brake on the plate can stop it before contact. A 25 N brake applied for four times as long must let it hit. The stock CPU and RTX 3090 gave effectively stationary final velocities and zero reported contact impulse for both. The jaw moved during the weak brake. The resulting motion and momentum cannot both come from a compression-only contact in this fixture.

## What the clean entries require

These rows use the state returned immediately before the force, including each backend's small position differences. The light arm had 192 position iterations on the approach, followed by 64 during force and 64 during coast. No prior impulse was reported at either offset. Each result repeated with the opposite sign. Time is measured from the start of the 25 N pulse of about 32.35 µs. The reference is a frictionless rigid plastic collision followed by immediate separation.

| Offset | Device | Gap in nm | First hit in µs | Required impulse in µN·s | Reported in pulse | Jaw moment in µN·s |
|---|---|---:|---:|---:|---:|---:|
| 64 | CPU | 59.5701 | 9.0832 | 193.8785 | 0 | 68.665 |
| 64 | RTX | 59.6156 | 9.0915 | 193.8094 | 0 | 67.902 |
| 96 | CPU | 89.3724 | 15.3617 | 141.5578 | 0 | 35.095 |
| 96 | RTX | 89.4179 | 15.3731 | 141.4632 | 0 | 34.332 |

For incoming relative speed w, plate mass M, paired jaw opening mass m, gap g and brake magnitude F, the squared relative speed at impact is D = w² − 2Fg/M. When D is positive, first contact occurs at 2g/(w + √D). Zero restitution requires impulse Mm√D/(M+m). Even the lowest force needed to stop short among these four entries exceeds 34.49 N. Changing from assigned to reciprocal readback mass alters the inferred impulse here by less than 0.00002 µN·s.

For an impulse history dJ ≥ 0 over duration T, the time-weighted impulse W = ∫(1−t/T)dJ must satisfy 0 ≤ W ≤ J. Jaw travel gives W = m(Δq/T − v₀) for mean opening q. Independently, plate travel toward the struck face gives W = M(u₀ − Δx/T) − FT/2. The latter includes a discrete integration contribution of FT/128 for 64 equal velocity-first updates. Subtracting the observed noncontact offset-512 control instead gives 67.62 and 35.11 µN·s on CPU, 67.62 and 35.07 on RTX, respectively. The same comparison stays under 0.05 µN·s for all 68 entries with no predicted impact from the actual pulse start. With the measured velocity changes, the plate and gear momentum residuals during the pulse are each below 0.00015 µN·s. Thus the missing net transfer is visible independently of the contact report. A small late CPU impulse at offset 96 is only 0.00001543 µN·s per direction.

## Why the approach matters

With 64 position iterations on approach, a 100 N brake reversed the plate in four of ten trials per device where it should stop clear. Those trials already carried about 134.786 or 67.393 µN·s of contact impulse before the brake despite a positive gap. Using 192 iterations removed these early impulses at 64 and 96. It left one closer pair with an early impulse, and exposed the missing real strikes above. At offset 32 even 100 N must allow contact in the original trajectory. The largest force alone cannot determine whether to suppress a push.

Across 80 histories the original physics predicts 32 strikes in the force interval. Only 12 remain due when starting again from the actual velocities and positions at force entry. Eight of those entered without an early impulse. No case reported positive impulse in the force interval. Endpoint overlap reached 0.8641 nm or less in magnitude on RTX and none on CPU. At offset 64 with the weak brake and clean approach, the ideal original trajectory ends with about 0.532 µJ of kinetic energy. Both devices ended near zero. Comparing brake work alone would confound the altered path and the approximately 0.048 µJ baseline integration discrepancy.

This isolates two requirements for any repair. A future contact must leave the present call free to accept a changed command. A real impact must retain its momentum transfer when the external force subsequently separates the pair. These stock runs expose only public state and reports. They establish neither the internal GPU sequence nor the cause of every gripper failure. The nanometre fixture is a numerical test, with no hardware validation or proposed production patch.
