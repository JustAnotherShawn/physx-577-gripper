# Source indexes and measurements for PhysX #577

The interactive guides follow the contact solver from geometry to motion. This companion lets readers find the corresponding code, inspect recorded values and rerun the arithmetic. The [handbook edition](../handbook/guides/) includes the three text guides, a follow-up and [selected tables](../handbook/guides/evidence/).

## Start with a single row

1. Open the [recovery guide](PhysX-577-Recovery-and-Reactions.html#row/0/20/1/L0) at mode 0, frame 20, pass 1. In [normal rows](evidence/ledger/normal-rows.csv) inspect the approaching surface, the accumulated impulse and the signed change. The alternative bias and speed calculations hold that input fixed. They cannot predict the rest of a changed run.
2. Compare the [displacement calculation](evidence/ledger/positions.csv), [impulse weights](evidence/ledger/weighted.csv) and [path](evidence/ledger/path.csv). A correction that returns an earlier impulse can leave travel behind. The entry term accounts for changes before the first contact.
3. Use [jaw passes](evidence/ledger/jaw-passes.csv) and [jaw totals](evidence/ledger/jaw-steps.csv) for the joint reaction. Use either the contact subtotal or its normal and tangential components to avoid counting twice. For the plate, see [work and inertia conventions](evidence/plate/METHOD.md), [individual passes](evidence/plate/passes.csv) and [whole steps](evidence/plate/steps.csv). The plate calculation accounts for one body. Establishing the energy of the assembly also requires drive and jaw work.

## Offline replay

From the directory containing this file, run `python3 -B evidence/verify.py` with Python 3.11 or later and the standard library. It checks [the companion manifest](evidence/SHA256SUMS) relative to this directory, validates source-ID joins, then recomputes 14 tables in a temporary copy. The simulation does not run. This replay covers the V5 diagnostics used by the guides. See the [separate findings](../findings/) for the scope of later geometry experiments.

The 46 run directories contain four short instrumented GPU captures, 39 control logs and three pass-count controls. The comparison checks matching host records for the four instrumented runs. Printed device text can arrive late or split around a host line. The decoder repairs those interruptions and uses ordered groups, separation and impulse checks to establish alignment. The [run checks](evidence/run-checks.csv) record the comparisons.

The reconstructed tables include 23,920 normal-row visits, 11,960 link updates, 92 plate calls and 11,180 plate patch visits. The [independent tables](evidence/independent/) cover 9,912 records for frames 19 and 20. The [additional recovery comparisons](evidence/recovery-checks/) supply 28 summary and comparison tables for the [follow-up](../handbook/guides/Recovery-follow-up.md). The verifier checks these additional tables by digest only.

Module observations retain binary and scene digests. Paths were removed from module records and startup diagnostics. In the four instrumented runs, raw_sha256 identifies the original capture and files.sha256 identifies the published log. The source scenes, native executables and driver sources are excluded. The analysis checks recorded identities and numerical consistency. It cannot authenticate live module loading again.

## Source locations

The [file list](indexes/files.csv) pins line counts, original file IDs and SHA-256 after line-ending normalisation. The upstream revision is `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`. Join file_id to the [functions](indexes/functions.csv), [calls](indexes/calls.csv), [writes](indexes/writes.csv) and [control flow](indexes/control-flow.csv) tables. These are syntactic matches. Check indirect calls, specialisations, masks and actual branch outcomes in the source or the recorded data. All lab paths remain in the file list for identification. The four detailed listings exclude the lab files.

| Guide | Branch decisions | Field use | Code ranges |
|---|---|---|---|
| [Recovery](PhysX-577-Recovery-and-Reactions.html) | [Branches](indexes/guide-branches.csv) | [Fields](indexes/guide-fields.csv) | [Locations](indexes/guide-locations.csv) |
| [Prediction](PhysX-577-Prediction-Guide.html) | [Branches](indexes/prediction-guide-branches.csv) | [Fields](indexes/prediction-guide-fields.csv) | [Locations](indexes/prediction-guide-locations.csv) |
| [Solver](PhysX-577-Trace-Guide.html) | [Branches](indexes/solver-guide-branches.csv) | [Fields](indexes/solver-guide-fields.csv) | [Locations](indexes/solver-guide-locations.csv) |

Prediction and recovery share the same 2,372 files. The solver guide uses an earlier 2,358-file subset. Use the [solver ID map](indexes/solver-files.csv) to translate its original links to file_id. The two editions assign different numbers to 2,347 files with the same contents. CSV links target local HTML after checkout. The [trace worksheet](trace-worksheet.csv) is a blank template for another investigation.

Upstream notices are included for the [repository](licenses/LICENSE.md), [PhysX](licenses/physx-LICENSE.md) and [OVPhysX](licenses/ovphysx-LICENSE.txt).

Assisted by Codex
