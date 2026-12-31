# BRAKE040 · The jaws move after a cancelled approach

Assisted by Codex

**In 18 of 24 cases, both CPU and RTX gave the jaws momentum before contact.** An identical plate command would have stopped the approach in free flight with a positive gap. It instead reversed the plate, leaving the jaws moving apart. No overlap, drive, rotation or previous contact history was needed.

A plate approaches a stationary jaw at 7.62939453125 mm/s. The first call is about 62.5 µs long. We vary when the collision would occur, then either let the plate continue or subtract its original speed from the actual plate velocity at the boundary. The brake adds a fixed velocity increment. Setting the plate to zero would hide the response.

| Time still needed at the boundary in position iterations | Remaining clearance nm | Share of full impulse reported by then | Fastest reversal mm/s |
|---:|---:|---:|---:|
| 0.25 | 1.863 | 75% | 2.861 |
| 0.50 | 3.725 | 50% | 1.907 |
| 0.75 | 5.588 | 25% | 0.954 |
| 1.25 | 9.313 | 0% | 0 |

Each row covers three masses in two directions per device. Times and shares are rounded. In all 24 the first call would end before contact. On the CPU every one of the 18 early impulses starts on the first velocity iteration, after all the position travel is complete. The first-call contact impulse weighted by remaining time is zero. The largest first-call impulse is 259.943 µN·s. No further impulse appears in the braked second call. The RTX finding is from the reported impulse, travel and velocities. Only CPU internals were traced.

## Why the second call matters

Without braking, the worst error in total impulse across both calls for these 24 cases is below 0.00034 µN·s on each device. The second call usually makes up the difference. Braking exposes the early commitment. In case 13 the CPU has already handed over 134.786 µN·s with a 3.725 nm gap. The plate then moves backwards at 1.272 mm/s and each jaw opens at 2.543 mm/s. The ideal result is rest. The exact free path stays clear even if the rounding of the actual velocity increment is included.

The residual kinetic energy is not evidence of energy creation. In that example the brake removes 1.028335 µJ less energy than in free flight because the plate has already slowed. The earlier numerical impulse dissipates 0.771251 µJ, leaving 0.257084 µJ. The largest residual is 0.743701 µJ. Momentum accounting closes to within 0.00056 µN·s on the plate and 0.00032 µN·s on the jaws across both devices.

## Intervention and limitations

In this isolated CPU fixture, the only approaching face was omitted on the first call when free flight proved arrival would be later. Both faces returned for call two. All 24 braked trajectories stayed at rest after the command. With no brake all 24 later impacts were delivered on the second call. The six controls that genuinely strike in the first call matched their corresponding baseline in each brake setting.

The control contacts still show timing errors and up to 1.577 nm of first-call overlap. Some continued contacts also retain smaller overlap. The largest positive solver-only energy change across all cases was under 1 pJ. No correction was applied on the GPU. These are modified checked builds. Testing the same fixture on unmodified binaries is a separate experiment. An arbitrary contact could be driven into a collision by another constraint. Blanket omission would be unsafe for the model.

See host.md for the calculation and replay.
