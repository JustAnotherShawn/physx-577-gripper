# Where the first push disappears

[Experiment index](../README.md) · Historical simulation notes · Carry

The RTX 3090 recorded the first impact correctly. **After the second impact the solver applied the entire first impulse in reverse.** In one order the bodies were already 7.629 µm apart. In the other the reversal occurred at zero gap and zero position bias. The second result rules out overlap recovery as a necessary cause of this reversal.

### The two hits

A and C are independent 1 kg pushers acting only on B, also 1 kg. A starts touching B at 1 m/s, B stationary. C starts 488.28125 µm back at 2.5 m/s. No gravity, drive, rotation, friction, damping or restitution. A one-way contact can slow each pusher. It cannot accelerate it forward.

| Time in µs | Contact in solver order | Impulse change in N·s | A, B, C afterwards in m/s |
|---:|---|---:|---|
| 0 | A hits B | +0.5 | 0.5, 0.5, 2.5 |
| 244.141 | C hits B | +1 | 0.5, 1.5, 1.5 |
| 251.770 | A revisited across open gap | −0.5 | 1, 1, 1.5 |
| 251.770 | C revisited | +0.25 | 1, 1.25, 1.25 |

The first two rows give the expected rigid inelastic outcome. With C processed first each pass, the third row occurs immediately after the second. B then moves too slowly for one pass and overlaps C by 3.815 µm. C adds 0.5 and gives back 0.25 N·s on the following two passes. **That overlap follows the reversal.**

### The operation responsible

In the tested V5 GPU source, `solver.cuh` lines 490–517 limit the negative update to the previously accumulated impulse. At 251.770 µs the A row sees a separating speed of 1 m/s, a bias of −0.25 m/s and an effective mass of 0.5 kg. It requests −0.625 N·s. The stored 0.5 limits this to −0.5. The balance stays nonnegative at zero, yet the update accelerates A from 0.5 to 1 m/s. With C first, zero bias still requests exactly −0.5. The solver has already integrated the earlier slower motion.

Two calls split right at the second hit. If A runs first it keeps its impulse because C hits on the final velocity pass and A gets no further visit before the next call. C first gives A that extra visit and the reversal returns. With four calls the original impulse has already been committed to the first call in either order.

This is a controlled demonstration on V5, with no proof yet that it explains every gripper launch. A simultaneous impact needs freedom to revise provisional impulses. Forbidding negative updates globally would break that case.

### Verification

One executable, V5 and trace-enabled ROW. We verified both live module records, the pre-launch receipt, all 67 returned file hashes and the earlier RELAY control. Removing 4,142 device packets reproduced the complete uninstrumented log byte for byte. All 40 host records matched RELAY lane 7. We tested both orders from each incoming state and checked the recorded velocities, separation, bias, stored impulse and updates at each visit. All 930 friction packets had zero tangential updates. The check rejected 17 individual changes to copies of the trace with host output held fixed.

## Included tables

[carry-path.csv](carry-path.csv) · [carry-summary.csv](carry-summary.csv)

Assisted by Codex
