# Checking the closing-drive calculation

[Experiment index](../README.md) · Historical simulation notes · Drive-030

The independent calculations agree at the displayed precision on the arrival limit, both worked cases, support and impact impulses, and energy. The 25 comparisons are in audit.csv. The original hand notes are unchanged. The following qualifications matter when converting a displayed number into a software decision.

## Use a conservative rounding direction

The driven threshold is 198.337457935831 nm. If the initial clearance has an uncertainty of ±0.5 nm, a hit is certain when the reading is at most 197.837457935831 nm. A miss requires a reading strictly greater than 198.837457935831 nm. At two decimal places use **at most 197.83 nm** and **at least 198.84 nm**. The hand table's 197.84 nm permits an actual gap of 198.34 nm, which misses.

For a simple force bound take 0 ≤ d ≤ 202 nm. Until impact the inward acceleration is at most [400(R + 101 nm) + 80v₀]/B, where B = m + M. Call this upper bound A. The speed stays above v₀ − AH, so [400R + 80(v₀ − AH)]/B is a lower bound. Both are positive, consistent with increasing closing speed and decreasing q. Integrating twice gives an outward-rounded bracket of 198.158 to 198.427 nm. Starting the force bound at R alone neglects the initial d/2 increment. Conservative two-decimal thresholds with the bracket are 197.65 and 198.93 nm. The example decisions are unaffected.

The 5.88 µs lead is specific to the 181.428571 nm example. At the driven arrival threshold the driven hit occurs at 62.5 µs and the passive hit at 69.418110 µs. Using the initial acceleration throughout gives an upper bound in this closing phase. The exact decision uses the integrated drive.

## Applying this to the engine traces

The hand calculation uses the nominal masses, radius, duration and clearances. The POINTTIME577 test used nearby representable inputs. Its ID 188 begins at 199.303031 nm and is a clean first-interval miss. Its ID 158 begins at 180.676579 nm and is a genuine driven strike. Use the separate test tables for these trajectories. The continuous rigid model excludes compliance, friction, external loading and other constraints.

## Included tables

[arrival.csv](arrival.csv) · [audit.csv](audit.csv)

Assisted by Codex
