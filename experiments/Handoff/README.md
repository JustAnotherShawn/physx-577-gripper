# Does the next step recover the hit?

[Experiment index](../README.md) · Historical simulation notes · Handoff

**Yes in free motion. An input between calls can make the difference persist.** With no intervention, both GPU builds matched the rigid calculation at the end of the next call in all 36 trials. With an input, a gap change of just 3.725 nm switched which build recovered the expected result.

## The order of events matters

In the opening solve, A and B reach 0.5 m/s. The independent second pusher C approaches B at 2.5 m/s. Both weigh 1 kg. We arranged for the meeting to occur at the end of a 488.28125 µs call, or slightly before or after it. We ran three equal calls. In half of the trials we added 1 m/s to B immediately after reading the first result, before starting the second call. We recorded both sides of this change without advancing time.

The reference resolves an impact exactly at the end of the first call before applying the new input. With this ordering, B and C reach 1.5 m/s together and the input raises B to 2.5. If there is still clearance when the input arrives, B goes from 0.5 to 1.5 first. C then catches B and they share 2 m/s.

| Relative to exact arrival | Calculation after input and subsequent motion, B / C in m/s | RTX V5 | RTX ENDPOINT |
|---|---:|---:|---:|
| 3.725 nm nearer | 2.5 / 1.5 | 2.5 / 1.5 | 2.5 / 1.5 |
| Exact arrival | 2.5 / 1.5 | 2.499996 / 1.500004 | 2 / 2 |
| 3.725 nm farther | 2 / 2 | 2.499752 / 1.500248 | 2 / 2 |
| 7.629 µm farther | 2 / 2 | 2.000252 / 1.999748 | 2 / 2 |

These results are from the third call. Both insertion orders agree at the shown precision. In the exact case, the earlier trace found a spurious 0.0582 nm clearance in the last solver visit. ENDPOINT therefore left the second impulse for the next call. With no input this was harmless at the next sampled endpoint. With input, the final position error reached **488.281 µm**. One representable step farther out, V5 paid almost the entire impulse too early. Its final position error reached **488.043 µm**.

This experiment specifies a discrete order. If a controller acts first at a shared timestamp, the expected answer at *exact* coincidence changes. The positive gap in the neighbouring trial removes that ambiguity. Real pad compliance and a finite actuator response can smooth the transition. The imposed velocity jump is a diagnostic input.

## Energy and checks

A prescribed change of speed adds different work depending on the incoming speed. For exact arrival, the external input added about 2 J in V5 and 1 J in ENDPOINT. The two outcomes therefore cannot be compared as though the input supplied equal energy. We checked the kinetic energy before and after the intervention, linear momentum, centre travel, contact impulses, overlap and energy change on every physical call.

The 16 predeclared GPU speed predictions all matched within 0.00001 m/s. Across both insertion orders and nine gaps per build, the third call with input matched the rigid speeds and travel in 12 of 18 V5 trials and 16 of 18 ENDPOINT trials. The CPU controls matched in 12 of 18 trials. Both builds passed all 18 no-input trials on each processor. Limits were 0.00001 m/s and 0.02 µm. This checks endpoints. It does not certify the within-call force history.

The audit checked 864 raw rows, 48 comparisons with prior controls, both module observations, the common executable and 66 returned file hashes. The selected tables below omit the original manifests and engine binaries.

## Included tables

[branches.csv](branches.csv) · [handoff.csv](handoff.csv)

Assisted by Codex
