# Following the solver

| Guide | Suggested use |
| --- | --- |
| [Solver field guide](PhysX-577-Field-Guide.md) | Trace a changed value from scene input through contact, TGS, articulation and readback. Search for `np-selector` or the heading “Rank the hull planes around each witness”. |
| [Prediction field guide](PhysX-577-Prediction-Field-Guide.md) | Separate broad-phase bounds, contact offset, predictive constraints, manifold reuse and actual CCD. Check which branches are active. |
| [Recovery and reactions](PhysX-577-Recovery-and-Reactions.md) | Work through normal rows, friction, momentum, displacement, joint constraints and final velocity iterations. |
| [Recovery experiments](Recovery-follow-up.md) | Compare isolated kernel changes, cold restarts, projection and ordinary grasp regressions. |

Source links point to the recorded [PhysX revision](https://github.com/NVIDIA-Omniverse/PhysX/tree/6dc53585d7db07346f53d0598a5fd3bfdce47d8d). These are reading paths. An available implementation is evidence of what can execute. Only measurements establish which path ran in a given case.

## Read the two pushes

Use [step measurements](evidence/steps.csv) to locate the clock. Filter [normal-row visits](evidence/ledger/normal-rows.csv) by frame, side, point and pass index. This extract contains mode 0, frames 19 and 20 only. Compare [motion](evidence/ledger/motion.csv), [jaw accounting](evidence/ledger/jaw-steps.csv), [plate work](evidence/plate/steps.csv) and [matched controls](evidence/ledger/controls.csv). Read [the worked explanation](../docs/reactions.md) first if the reported movement seems inconsistent with the final velocity.

See also the [interactive guides](../../guides/README.md). The historical descriptions of other experiments include measurements outside the selected tables. This directory contains the text edition and selected measurements.

Assisted by Codex
