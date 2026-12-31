# The extra opening rotation disappears when the plate leaves the contact solver

[Experiment index](../README.md) · Historical simulation notes · Open-Free

On call 307 the original opening histories still contained eight reported points per plate with zero normal impulse. The isolated control disabled the plate's collision shape immediately before the same opening command. All six incoming histories matched through the pre-command read. Pose and velocity stayed unchanged during the edit, and wake counters at the input matched. No contact points were reported after the edit.

The previous extra positive increment in both dominant quaternion components disappeared in all five affected cases. In the sixth case the component increments had already matched, yet the plate's loss of rotational energy on the first opening step changed from 9.001 pJ to 0.03245 pJ. This was the negative-tilt GPU case. For positive tilt on CPU a 3.577 pJ gain became a 0.03584 pJ loss.

All six opening checks passed. Maximum pitch rate error was 0.000181 µrad/s and maximum change-in-energy error was 0.000335 pJ relative to the damping-only prediction. First sleep stayed on 399, both pads supported every loaded call before release, and all subsequent free load checks passed. The largest final pitch error was 0.00000483° on the positive GPU tilt. In that run the two quaternion components rounded differently on calls 391 and 392 during free motion.

## Interpretation

This points to the remaining contact pairs or the integration path they select. Removing contacts can change the way an island is solved, even with unchanged iteration requests. A zero reported normal impulse cannot rule out transient reactions. This control neither separates friction from normal corrections nor explains the larger spin acquired while held. Disabling collision is an experiment, unsuitable as a repair.

## Included tables

[controls.csv](controls.csv) · [openfree577-forecast.csv](openfree577-forecast.csv) · [parity.csv](parity.csv) · [predictions.csv](predictions.csv) · [transition.csv](transition.csv)

Assisted by Codex
