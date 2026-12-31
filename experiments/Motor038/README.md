# Motor038 — Timing of the motor and pad reactions

[Experiment index](../README.md) · Historical simulation notes · Motor038

Across 24 driven axial strikes, the motor's contribution to jaw travel arrives 470.43–507.31 ns early relative to the continuous reference. Half a position visit is 488.28 ns. Earlier left-pad support offsets part of that error.

**Centering the motor alone fails the contact test.** In the reduced feedback replay, it moves the first positive right impulse to the expected visit in case 176 but delays case 169 by one visit. First-call load errors above 0.1 µN·s rise from 7 to 10 cases with the mean correction. All 24 right strikes survive.

## Evidence and limits

Drivegap037 reconstructs the first-call right gap from recorded support, drive, gear and storage terms. Driveclock038 independently integrates the continuous motion, checks the packet-derived motor impulse and changes the timing of motor travel in a reduced model.

The five input CSVs are frozen SEATWORK tables. The off label identifies the control configuration of the modified CPU simulation. Its motor is active. The alternative timing results are Mac predictions for a one-dimensional, geared, frictionless fixture. This package tests no native modification, GPU behavior or full rotating gripper.

The tables below summarize the calculations. The full input histories and replay programs are omitted.

## Included tables

[driveclock038-clock.csv](driveclock038-clock.csv) · [driveclock038-control.csv](driveclock038-control.csv) · [driveclock038-feedback.csv](driveclock038-feedback.csv) · [driveclock038-onset.csv](driveclock038-onset.csv) · [drivegap037-drive.csv](drivegap037-drive.csv) · [drivegap037-terms.csv](drivegap037-terms.csv)

Assisted by Codex
