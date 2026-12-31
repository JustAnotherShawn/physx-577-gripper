# BODYHIT577 · Keeping the right impulse at the right time

[Experiment index](../README.md) · Historical simulation notes · Bodyhit

**The measured CPU runs preserved all ten expected impacts and all fourteen quiet cases when both gaps came from independent body motion.** That includes two impacts on the opposite jaw. Ordinary preparation also got all ten impact decisions right, but eight of those ten had a timing error above the existing 0.1 µN·s screen. Final velocities alone would have missed all eight.

| Final CPU call | Expected impacts | Worst impulse error µN·s | Worst weighted error µN·s | Weighted errors over 0.1 | Largest stored overlap nm |
|---|---:|---:|---:|---:|---:|
| Body, no command | 0/8 | 0 | 0 | 0 | 7.258 |
| Hit, body motion | 8/8 | 0.000239 | 0.000125 | 0 | 7.577 |
| Direct, ordinary | 8/8 | 0.000037 | 5.415369 | 6 | 0.715 |
| Away, body motion | 2/8 | 0.000011 | 0.000012 | 0 | 0 |
| Reverse, ordinary | 2/8 | 0.000102 | 0.183230 | 2 | 0 |

In case 103 the ordinary calculation ends with 88.72764 µN·s, close to the ideal 88.72768. Yet the plate moved as if the contact delivered 94.14305 µN·s at the start. A purely compressive impulse cannot produce that displacement with the reported momentum. Both local and world motion confirm the inconsistency in four direct cases. Rebuilding from the two body records puts the weighted value at 88.72761. The temporary peak falls from 150.479 to 98.402 µN·s. These peaks are solver accumulators, not impact forces.

In cases 0 and 5 the reverse command makes a real opposite impact. Ordinary preparation puts the impulse centroid about 221 ns early. Preparing the two faces from their own body motions reduces the centroid error below 0.003 ns. In the six other reverse cases no physical impact is due and both methods remain quiet. The motion-based neutral run also reproduces the complete earlier RELDROP carry output.

## Regressions and limits

The command is a deliberate external change of plate momentum. Its actual work is subtracted before assessing solver energy. None of the 40 final calls increased kinetic energy after that subtraction. Across the 24 motion-based final calls, the largest difference from ideal dissipation was 2.34 pJ or less. The plate momentum residual stayed below 0.00065 µN·s and the jaw residual below 0.00023 µN·s. Small numerical discrepancies remain, including a maximum excess of 0.000155 µN·s over the compressive timing bound.

The stored positions are still wrong. In hit, six of eight cases end in visible overlap. Its 7.577 nm worst overlap is larger than direct's 0.715 nm even though its impulse timing is much better. The local motion records put those six faces at closure. A reader using the public positions can still see a false penetration. This is a passive axial diagnostic with deliberately selected histories. The GPU runs are unchanged controls. No general fix is established.

## Included tables

[faces.csv](faces.csv) · [forecast-check.csv](forecast-check.csv) · [forecast.csv](forecast.csv) · [ledger.csv](ledger.csv) · [outcomes.csv](outcomes.csv) · [packet-pairs.csv](packet-pairs.csv) · [summary.csv](summary.csv)

Assisted by Codex
