# Can a final contact check repair a missing push?

[Experiment index](../README.md) · Historical simulation notes · Before-Input

The controlled replay of the RTX 3090 ENDPOINT states matched the rigid reference in all 18 trials with an intervening input, up from 16. V5 and both CPU controls stayed at 12 out of 18. All cases without input were already within tolerance by the second call. These are calculations starting at the measured end of the first call. No engine was rerun.

## Test

The binary32 positions and velocities come from the two SHA-256 pinned HANDOFF logs. A and C can each push B from behind and all masses are 1 kg. A never closes on B after the first call in these data. We add a single impulse only if the B and C surfaces coincide and C is faster. The impulse is half their velocity difference. We apply it before increasing B's velocity by 0 or 1 m/s. Two exact rational continuations, one with and one without that extra impulse, use the same collision law afterwards.

The unmodified replay matched all 288 measured second and third call endpoints to within 0.00210 µm and 0.000000120 m/s. The comparison gates are 0.02 µm and 0.00001 m/s. The rigid reference uses centre-of-mass motion and counts a collision on the boundary before the input. All replay branches checked momentum, external input work, collision losses, integrated C travel and non-overlap. The corrected GPU ENDPOINT states agreed exactly with the reference at both sampled times. The only added impulses were in lane 4 on the GPU, 1 N·s on ENDPOINT and 0.000003815 N·s on V5. Earlier impulses at positive gaps remain in the state.

## Counterexample to a position-only decision

Translate the start by 93.75 mm in X. Lane 4 and lane 5 have distinct exactly representable initial coordinates. Under free motion at the recorded entrance speeds, lane 4 reaches exact contact at the first boundary. Lane 5 still has 3.7252903 nm of clearance. Rounding the final centres to binary32 gives the **same B and C positions** in both cases. Given identical pre-impact velocities, a final check on those coordinates treats lane 5 as touching too. The subsequent 1 m/s command leaves C 0.5 m/s too slow and the gap 488.28125 µm too wide by the end of the next call.

Among 4,097 synthetic common translations from −125 to 125 mm spaced by 1/16384 m, 2,048 preserve all initial coordinates exactly. Twenty of these merge the pair of endpoint positions. This calculation models only final coordinate rounding. It does not predict the number of actual GPU failures. The result motivates retaining relative motion from before world-coordinate rounding.

## Keeping the relative displacement

In the same axial example, subtract the two initial centres first, subtract the sum of the radii, then add the relative velocity times the elapsed time. Rounding each of those operations to binary32 preserved all 4,096 gaps from the 2,048 valid translations. This calculation has exact axis geometry and constant velocity. It cannot correct a non-unit normal, rotation or an earlier erroneous impulse.

## Included tables

[replay.csv](replay.csv) · [translation.csv](translation.csv)

Assisted by Codex
