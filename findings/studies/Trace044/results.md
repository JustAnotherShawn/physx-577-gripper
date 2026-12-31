# TRACE044 · The CPU applied the impact and then withdrew it

Assisted by Codex

**In the weak-brake test the contact had already moved both bodies before its accumulated impulse went back to zero.** The withdrawal took place during the position iterations themselves. Disabling only a later velocity correction cannot fix this example.

The controlled test uses stationary geared jaws, one approaching plate and a finite external brake on that plate. The 25 N brake cannot prevent impact from the measured entry at offsets 64 and 96. The matched 100 N pulse can. Offset 32 is different because a premature impulse was already present at the start of the pulse. Each row below represents a left and a right approach with the same measured timings. Numbers are zero-based CPU visits, and impulses are in µN·s.

| Offset at 25 N | First push | Peak visit | Peak | First zero after peak | Zero from | Final | Time-weighted |
|---|---:|---:|---:|---:|---:|---:|---:|
| 32 | 11 | 12 | 161.49544 | 45 | 50 | 0 | 44.09994 |
| 64 | 18 | 20 | 213.77232 | 56 | 63 | 0 | 67.62298 |
| 96 | 30 | 33 | 176.08497 | 61 | 61 | 0 | 35.11872 |

The other four weak-brake histories and all ten strong-brake pulse traces had zero normal impulse throughout the pulse. The positive peaks, first touches and both zero crossings match the frozen model. The largest per-visit accumulator difference was below 0.000015 µN·s. Independent reconstruction from the incoming packet reproduced all 3,200 outgoing updates exactly. The plate received 1,280 checked force increments across the 20 observed pulses.

At offset 64, the solver made positive increments totalling 478.362 µN·s and withdrew the same total. This sum counts repeated corrections and is not a physical collision impulse. A remaining-time weighted value of 67.623 µN·s agrees with the actual local plate and jaw travel. Any push-only history would have a weighted value between zero and the final impulse. The final impulse here is zero. The ideal plastic strike from the measured CPU entry requires about 193.88 µN·s. Freezing the numerical peak would overstate it.

Silent and observed 25 N logs match byte for byte. Each of the three public logs, including the stronger brake, also matches its unmodified PULSE042 reference across both devices. Only the diagnostic CPU path supplies internal values. The GPU observation establishes matching public outcomes in these fixtures. This experiment addresses genuine contact after braking, separate from the GPU wrong-face error that initiated #577. It supplies a regression test, with no general solver change proposed.
