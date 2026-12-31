# STOCK041 · Reproduction and definitions

Assisted by Codex

The stock source is commit 6dc53585d7db07346f53d0598a5fd3bfdce47d8d. The build verification compares 2,170 source archive members with a pre-existing host-only CMake inclusion. The seven static libraries and checked stock GPU module match NATIVEGRIP577 stock. The one new executable uses no solver callbacks or contact modification. Requested position and velocity counts are read back from the plate and articulation. There are no internal iteration traces in this test.


Run and brake use 64 position and 16 velocity iterations. Only run withholds the command. Half and twice change only the position count to 32 and 128. One and zero change only the velocity count to 1 and 0. Each test has 30 cases, two mirrored directions, three plate masses, six actual initial impacts and 24 possible future impacts. Braking subtracts the original plate velocity from the actual final velocity after call one. Kinetic changes are reconciled with the realized external work. The plate and jaws are frictionless and passive. Each time step H is the binary32 encoding of 62.5 µs.

Let g be the free gap at H, U the initial speed magnitude, m the combined jaw mass and M the plate mass. For a strictly later impact the model predicts the first-call impulse divided by U m M/(m+M) to be max(0,1−gP/(UH)) times [1−(M/(m+2M))^V]. The forecast was frozen at SHA256 95668797ccb34a58bd462acb28d5c805050ba67559fb3e40ac459fc812bd6ff9. The model predicts no early impulse for zero velocity iterations. It makes no load prediction for the already due controls. The independent physical solution does cover them.

Distances in the tables use nm, speeds mm/s, impulses µN·s and energies µJ unless the header specifies another unit. The two-call early and reversed counts are strict signs, with a separate 0.1 µN·s screen in the report. World travel estimates include pose rounding. The two reference W columns describe required timing and an estimate derived from the public plate displacement. No internal impulse time is inferred from a single row.

The included files describe the original experiment and its measured tables. [Offline checks](../../stock/EVIDENCE.md) cover selected rows and analytical bounds. Native build files and full solver traces are outside this release.
