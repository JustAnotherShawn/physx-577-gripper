# The first opening step still applies friction

[Experiment index](../README.md) · Historical simulation notes · Half-Mu

We halved both friction coefficients from 0.5 to 0.25 just before the opening command at 310. All six histories matched the original through the pre-command read. At 310 the contact points, normal directions and gaps matched, and the reported normal impulses remained zero. **All 24 friction impulse magnitudes halved**, within 0.000021 nN·s of the predictions made before the run. The preset tolerance was 0.001 nN·s.

For the flat GPU case the left anchors each went from 159.875 to 79.938 nN·s. On the right each went from 163.668 to 81.834 nN·s. Including the measured friction impulses closes the linear momentum budget across all six cases within 0.018 nN·s. This supports the minimum normal impulse estimate reconstructed in the Grip Slip analysis. A final normal report of zero by itself does not establish that the pads exerted no force earlier in the step.

## What did not halve

The direction changed by up to 20.97° across the 24 individual vectors. The two flat CPU right anchor positions shifted by 19.9 and 42.5 nm. The other 22 positions matched. The net turning impulse therefore need not halve. On flat GPU the friction angular impulse about Y went from −0.000785 to −0.000287 µN·m·s. The plate finished the opening call at +227.171 µrad/s compared with +227.118 µrad/s in the control. This small difference cannot account for the much larger reversal during the earlier squeeze.

This diagnostic tests the numerical friction limit. It cannot establish the actual work done by the friction constraints or justify changing physical material properties to compensate.

## Included tables

[halfmu577-forecast.csv](halfmu577-forecast.csv) · [predictions.csv](predictions.csv) · [vectors.csv](vectors.csv)

Assisted by Codex
