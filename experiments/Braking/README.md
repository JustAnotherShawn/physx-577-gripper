# The same stop can receive too much or too little impulse

[Experiment index](../README.md) · Historical simulation notes · Braking

**The finger can stop in the right place while the force report is wrong.** A simulated 26.5 g finger reached the same fixed stop in both runs. V5 reported 2.65 mN·s of impulse. With the experimental speed limit change it reported 42.65 mN·s. The continuous, inelastic calculation gives 22.65 mN·s.

## When the push reaches the stop

The finger already travels at its 0.1 m/s limit. A steady 10 N force pushes it toward a fixed stop. Gravity, friction, damping and rebound are zero. The finger has no drive or second jaw. We measured 4 ms of motion on an RTX 3090. The time at which the finger reaches the stop determines how much of that push the stop should receive.

For a 200 µm gap, travel takes 2 ms. During the approach the speed limiter balances the applied force. On contact the stop receives 2.65 mN·s of incoming momentum and another 20 mN·s during the last 2 ms. The remaining 20 mN·s belongs to the limiter.

## What the GPU actually reported

| Starting condition | Inelastic reference | V5 once | V5 every pass | T3 once | T3 every pass |
|---|---|---|---|---|---|
| Already touching, at rest | 40.00 | 2.65 | 40.00 | 40.00 | 40.00 |
| 100 µm to travel | 32.65 | 2.65 | 32.025 | 42.65 | 42.65 |
| 200 µm to travel | 22.65 | 2.65 | 22.025 | 42.65 | 42.65 |
| 300 µm to travel | 12.65 | 2.65 | 12.025 | 42.65 | 42.65 |
| Coasting 200 µm with no push | 2.65 | 2.65 | 2.65 | 2.65 | 2.65 |
| Out of reach | 0 | 0 | 0 | 0 | 0 |

Impulse in mN·s, one 4 ms call. “Once” and “every pass” describe how PhysX applies external forces. In the actual gripper scene we read this flag at reset and after all 500 steps. Both builds used the once-per-call mode. V5 is our earlier contact geometry patch. T3 adds a running total to the joint speed limit.

The 200 µm endpoints differ by less than 0.001 µm from the stop in both one-call runs. V5 attributes almost the entire push to braking. T3 passes the entire push on to the stop, including the time before the finger got there. These are measured contact reports. The braking contribution comes from momentum balance. A later [free-target comparison](../Free-Target/README.md) checked the reported impulse independently.

## What changes when the calls get shorter

We kept 4 ms of simulated time and 64 total position passes. Splitting the motion into 16 calls put the 200 µm arrival at the boundary of two calls. All four cases then gave 22.65 mN·s to the precision shown. Each extra call also adds a velocity pass and resets the stored impulses. This comparison cannot identify which change mattered on its own.

## The earlier jaw motion has a separate explanation

In the gripper, T3 reached 0.118844 m/s before any reported contact despite a 0.1 m/s setting. V5 reached 0.100008 m/s. The speed constraint uses a small regularizing term that softens its response. Applying it to the entire braking impulse on every visit leaves a speed error proportional to that total.

A reduced model of the drive, coupled jaws and speed limit predicts 0.117005 m/s for the driven jaw at the end of the first call. The GPU measured 0.117006 m/s. The model reproduces the T3 positions of both jaws within 0.028 µm across the first 131 frames. It has a larger error of 2.22 µm or less on V5. ## The approach improved, the braking error remains

In T3R we applied the regularization to the remaining speed error. The first reported contact returned to frame 135 from 131. All 500 printed plate states and 104 contact reports match V5. The joint positions still differ in 40 frame reports by at most 0.02 µm at printed precision.

T3R held the plate’s final energy to 9.34 pJ in the single-sided 5 µm test at 100 µs. It still left 1.854 J at 500 µm. It also gave the stop 42.65 mN·s in the one-call, 200 µm braking test. Restoring the jaw’s approach speed has isolated a second problem with when the speed limit can release an earlier reaction.

## Evidence and limits

We verified the host and loaded GPU library hashes, the 120 setup records and 864 samples for each braking run. The CPU controls agree between V5 and T3. The two earlier attempts stopped before simulation because the mass readback differed by one binary32 spacing. The corrected test accepts only the input value or its immediate lower neighbour. No physical input changed. The first two attempts supplied no measurements.

[V5 and T3 endpoints](brake-verified.csv) · [T3R endpoints](brake-t3r.csv) · [Joint readbacks](jaw-verified.csv) · [Reduced model comparison](approach-check.csv)

## Included tables

[approach-check.csv](approach-check.csv) · [brake-t3r.csv](brake-t3r.csv) · [brake-verified.csv](brake-verified.csv) · [jaw-verified.csv](jaw-verified.csv)

Assisted by Codex
