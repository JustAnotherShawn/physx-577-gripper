# Repeating the same executables

[Experiment index](../README.md) · Historical simulation notes · Cadence

The same SYNCPOSE executable can report isolated GPU sleep at either step 4 or step 5. The original launch gave 4. All four additional launches gave 5, matching all five stock runs. Every other trajectory, including all CPU results, repeated its own build's original samples exactly in the logged fields.

A counter reaching zero is a possibility for sleep. In one of five SYNCPOSE runs all six isolated GPU cases entered sleep a call earlier. In the four moving cases the position difference then stayed at one velocity step, 3.814697265625 µm. The two initially stationary cases differed only in that sleep flag. The step-4 flag is the earliest recorded difference. Within one process all six share a scene, so these are five launches per build. The repeated launches use a different staging directory than the originals. No timing cause or regression rate can be inferred yet.

Across all five launches the combined sleep diagnostic gave the exact predicted normal impulse and kinetic loss in 60 of 60 collisions, including controls kept awake. The stock GPU wake collisions from nonzero pre-sleep travel reproduced their ±6.25% error every time.

## Included tables

[differences.csv](differences.csv) · [impacts.csv](impacts.csv) · [scores.csv](scores.csv) · [summary.csv](summary.csv)

Assisted by Codex
