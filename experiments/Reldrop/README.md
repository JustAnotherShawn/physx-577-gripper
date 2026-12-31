# RELDROP577 · Withholding the local gap after 32 calls

[Experiment index](../README.md) · Historical simulation notes · Reldrop

**The hidden overlap is still consequential.** On the last CPU call, dropping the carried gap caused four of eight deliberately selected trajectories to move in a way that their zero reported contact impulses cannot explain. Widening the stored centres on that last call also failed all four. With the carried value intact, no trajectory failed this test.

The three runs shared 32 identical CPU calls, including 81,920 packets per run, and all GPU controls matched. The first three calls reproduced the selected RELCARRY histories. Every one of 126,720 CPU PRE-to-POST updates passed replay. The CPU fixture is passive, axial and modified. The test withholds one value in the diagnostic host. It does not establish whether or when the stock engine would lose a contact cache.

## How the discrepancy grew

In ID 103, local motion put the jaw and plate at zero clearance after 32 calls. Stored body positions placed the plate 7.024937 nm inside the jaw. Accumulated rounding of the joint coordinate accounts for 6.961940 nm. Plate position rounding accounts for the remaining 0.062997 nm. Conversion of the stored joint to the jaw centre contributes zero net drift in this example. Mirrored ID 108 shows the same signal.

| Final call in ID 103 | Input gap nm | Peak accumulated impulse µN·s | Final impulse µN·s | Weighted impulse µN·s |
|---|---:|---:|---:|---:|
| Carry | 0 | 0 | 0 | 0 |
| Drop | −7.450581 | 61.909821 | 0 | 5.435989 |
| World | −7.024937 | 58.372978 | 0 | 5.125434 |

The prior Drop predictions were 61.91 and 5.436 µN·s. The stored endpoint and integrated plate travel independently require at least 1.0646 nm more movement than the zero reports permit. IDs 114 and 119 also exceed the 0.1 µN·s threshold. Two lighter controls show a smaller World response of 0.091617 µN·s, below the threshold.

The temporary impulse is not an equal-sized change in final momentum. The solver reverses the impulse but has already integrated part of the altered motion. Drop reduced the maximum visible final overlap to 0.631 nm, yet its maximum positive kinetic change was 1.036 pJ. Carry avoided the extra push but its visible overlap reached 7.258 nm. All eight strikes in the first CPU call were preserved, and the initial kinetic loss exceeded subsequent gains. No mode establishes a complete correction.

## Included tables

[forecast-check.csv](forecast-check.csv) · [histories.csv](histories.csv) · [packet-pairs.csv](packet-pairs.csv) · [predicted.csv](predicted.csv) · [reference.csv](reference.csv) · [summary.csv](summary.csv)

Assisted by Codex
