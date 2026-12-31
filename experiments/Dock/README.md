# Closing from fully open jaws

[Experiment index](../README.md) · Historical simulation notes · Dock

**Splitting the first encounter improved one tilt and worsened its mirror.** The more striking difference appeared much later. After the assembly came to a standstill, four tilted runs retained more than 1.3 µm of overlap. All four showed a transient increase in mechanical energy when the 0.10 N load started. Both tilted runs with little or no overlap lost energy in that same interval. The experiment did not record sleep flags. A wake without load is the next discriminating test.

## The first encounter

Nine RTX 3090 runs used the original 10 mm scene, fully open jaws, one driven joint and the same ROT V5 GPU build. A small tilt rotates the plate about its actor origin. Modes 0, 1 and 2 denote flat, +0.25° and −0.25°. Arms 0, 1 and 2 use an uninterrupted 4 ms call, equal halves or a boundary near the predicted first touch. The split adds one velocity pass and contact refresh and changes call duration. All three schedules keep 32,000 position passes across two seconds. Histories agree exactly before each intervention. These are individual simulations.

From the actual pose and jaw motion, the unloaded motor model predicted first contact 63.38 µs into slot 144 for flat and 3,388.29 and 3,383.46 µs into slot 137 for the two tilts. All nine first positive impulses landed in those slots as forecast. The nearest pass selected 62.5 µs and 3,375 µs. At that boundary each plate already had momentum despite positive reconstructed gaps of 0.024, 0.394 and 0.255 µm. These snapshots cannot exclude a touch inside the interval. Predictive contact is another possible explanation.

The instantaneous plastic reference at the projected incoming speed gives 1.329 mN·s for perfectly centred flat contact and 1.286 mN·s for either tilted corner. The latter puts 2.655 µJ into the plate. The tilted split runs accumulated 0.542 and 0.595 mN·s by the split and 2.221 and 2.212 mN·s by the end of the slot. The drive continues to push during each finite call. The instantaneous result is not a ceiling for the whole interval. Even the nominal flat approach has a roughly 3 nm difference in the two face gaps. See the separate offset calculation.

## The return to motion

All nine have zero kinetic energy and unchanged measured positions and pitch from the end of slot 202 through 249. Reported contact points are absent throughout slots 203–249. The first loaded call covers 1.000 to 1.004 s. The table uses the greatest overlap of either pad just before loading. Gain equals the change in kinetic plus drive spring energy less the upward load's work.

| Tilt | First slot schedule | Overlap at rest, µm | Spring change, µJ | Plate kinetic energy, µJ | Gain over 4 ms, µJ | Gain over 200 ms, µJ |
|---|---|---:|---:|---:|---:|---:|
| +0.25° | Whole | 1.687 | +1.618 | .343 | +1.959 | −.417 |
| +0.25° | Halves | 1.918 | +2.076 | .353 | +2.431 | −1.399 |
| +0.25° | Predicted | 0 | −1.173 | .349 | −.825 | −2.821 |
| −0.25° | Whole | .099 | −1.225 | .338 | −.883 | −2.549 |
| −0.25° | Halves | 1.472 | +1.146 | .348 | +1.494 | −6.819 |
| −0.25° | Predicted | 1.351 | +.978 | .346 | +1.325 | −5.524 |

In all six tilted cases the plate picks up nearly the same kinetic energy. The key difference is which way the spring moves. The load contributes less than 0.003 µJ in absolute work over the first call. Flat controls stay within 0.023 µJ of zero net gain. All six tilted gains are negative over the complete load. This flags a transient energy discrepancy in a rigid model. It does not establish its cause or show a sustained runaway.

## Checks and limitations

Average summed normal force during the loaded hold was 1.9985 to 1.9996 N at displayed precision. Vertical motion over the hold stayed within 2 µm. Every run last reported positive impulse in slot 309, immediately before the opening command. The free pulse changed vertical speed by 0.01612903 m/s in every run, within 2×10⁻⁸ m/s of 0.02 N·s divided by 1.24 kg. Residual drift after release remains, including final pitch up to 0.00859° in magnitude.

Gaps use oriented cooked boxes. Energy uses body velocities, angular inertia, the measured driven joint and a 400 N/m spring. The target is fixed over each measured interval to exclude command changes. The last sample of each run uses the linked pose for the final joint position as marked by jointRead. The return-to-motion calculation has direct joint readings at both ends. Using pose instead changes those gains by less than 0.004 µJ. The ledger excludes hypothetical elastic energy stored in contact overlap. Reported normal impulses have limited precision. The momentum remainder includes friction and any numerical residual. Accounting identities check arithmetic, not solver correctness.

## Included tables

[approach.csv](approach.csv) · [decisions.csv](decisions.csv) · [ideal.csv](ideal.csv) · [scores.csv](scores.csv) · [wake.csv](wake.csv)

Assisted by Codex
