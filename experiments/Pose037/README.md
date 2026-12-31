# Pose037 — Passive gripper pose and contact history

[Experiment index](../README.md) · Historical simulation notes · Pose037

This analysis joins two studies of the same geared passive gripper. Commit037 checks the positions that binary32 can represent. Long037 predicts how the local solver behaves when a continuing contact is rebuilt. RELDROP measurements are outside this package. These results do not establish an engine fix.

## Findings

- In Commit037, 10 of 150 launches admit a three-call sequence with exact gearing, no overlap and both travel-impulse errors at most 0.1 µN·s per call. Requiring the rounded preparation to recognize strictly positive clearance on deferred launches leaves six.
- In Long037, carrying the local clearance avoids all travel-weighted impulse errors above 0.1 µN·s over 2,700 later calls in each of two approximations. At the 32nd exit, 48 of 90 public poses still overlap. Rebuilding from ordinary public positions on the next call produces errors above the threshold in 42 of 90 histories in each approximation.

The geometric test scores displacements inferred from public poses. The longer forecast scores when solver impulses were delivered. Keeping the latter consistent still leaves a storage problem.

## Original replay checks

The original replay verified inputs, regenerated the three-call forecast and checked all ten output tables against their frozen SHA-256 digests. The full replay is omitted here.

The tables below summarize the results. The original schedule, reference, guard and model inputs are omitted.

## Included tables

[commit037-best.csv](commit037-best.csv) · [commit037-paths.csv](commit037-paths.csv) · [commit037-relaxed.csv](commit037-relaxed.csv) · [commit037-summary.csv](commit037-summary.csv) · [long037-drift.csv](long037-drift.csv)

Assisted by Codex
