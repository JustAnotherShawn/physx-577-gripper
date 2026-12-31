# Removing a central force can leave energy without feeding spin

[Experiment index](../README.md) · Historical simulation notes · Unload-Model

The modeled rate after 40 ms is **+16.03 µrad/s**. The CPU grip reached −421.83 µrad/s in NEARSPREAD. That difference rules out this narrow planar reference as a complete description.

## Equal pads

The 1 N, 41.03 mm pad model at 1 µm compression has a combined normal restoring coefficient of 280.57682 N·m per radian. Initial downward tangential forces of 0.447636 N left and 0.452364 N right balance both the 0.9 N external load and the small initial tilt. The normal force couple and spring torque cancel initially.

For vertical motion z and pitch change φ from this balanced state, each spring changes by K(z − xφ). Equal stiffness on the two sides cancels the cross terms. Removing the vertical load changes the equilibrium for z alone. Pitch therefore follows

I φ″ + (Kn + 2Ka²) φ = 0
    φ′(t) = ω₀ cos(187.18504 t)

The vertical mode has frequency 1270.00127 rad/s. The sum of the two force amplitudes and the static differential preload bounds each traction magnitude by 0.453590 N. Both stay below 0.5 N, so the elastic solution is self-consistent.

The initial modeled mechanical energy is 202.54 nJ, but the oscillatory pitch mode has only 0.00943 nJ. The measured Y speed at 40 ms would require 0.8394 nJ about that axis in this reference. There is enough total energy. Symmetry prevents the transfer.

## Trying to break the symmetry

We kept the preloads and varied the two pad stiffnesses in opposite directions. Once traction reaches the cap, the affected pad can slide. A fit to the measured angular speed at 40 ms is possible with one pad about 2.21 times stiffer. The fitted case predicts −110.5 µm/s vertical speed and −1.727 µrad pitch. The recorded CPU state had −3.764 µm/s and +0.253 µrad. Fitting that one speed misses the other two measurements.

These assumed springs do not establish the actual material law or the source of a torque in PhysX. The model omits horizontal motion, moving jaws, out-of-plane motion and drive reactions. The 501 elastic calculations in asymmetry.csv give sufficient no-slip bounds and flag sample excursions beyond the caps.

## Included tables

[asymmetry.csv](asymmetry.csv) · [plastic.csv](plastic.csv) · [plastic_events.csv](plastic_events.csv) · [plastic_grid.csv](plastic_grid.csv) · [plastic_verify.csv](plastic_verify.csv)

Assisted by Codex
