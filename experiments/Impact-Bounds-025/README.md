# How long to solve the coupled impact before moving

[Experiment index](../README.md) · Historical simulation notes · Impact-Bounds-025

The 025 stopping rule holds in exact arithmetic for the specified undriven, frictionless model. Use the unrounded mass formula or the common threshold of 4.5 µm/s, with a separate allowance for momentum drift in finite precision. The formula measures error after the correct impact has been selected. It cannot determine whether contact should begin.

Independent rational replay of 13 masses in both row orders reached a certified gap prediction within 1 nm over 62.5 µs after 7–12 sweeps, at most two past the first accurate iterate. All first stops agreed in the two floating formats tested. Farther into convergence, rounding alone broke the exact consistency assumption in a way that made the raw inequality underestimate error in 326 of 1,690 single precision states. Adding the measured inconsistency term covered all states without delaying those first stops. The audit evaluates the comparisons in rational arithmetic and does not itself provide a rounded runtime implementation.

## Included tables

[check025.csv](check025.csv)

Assisted by Codex
