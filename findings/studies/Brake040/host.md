# BRAKE040 · Inputs, timing and independent checks

Assisted by Codex

The checked LOCALSTEP CPU and ROT V5 RTX control run the same 30 inputs in four serial processes. The three nominal plate masses are 53, 106 and 318 g. The fixed-base geared pair has 53 g effective mass m. Positions, masses and call length H are the exact binary32 launch values. The motor, gravity, friction, restitution and damping are off. The initial speed magnitude U is 0.00762939453125 m/s, h = H/64 and the closing gap is (512 + offset) × 2⁻³⁰ m. Offset −4 gives a first-call impact. Positive offsets 2, 4, 6 and 10 give a later impact under uninterrupted motion.

Run continues freely. Brake changes the plate speed by minus the original velocity between calls. Defer repeats run with only the strictly later face absent in CPU call one. Stop repeats brake with that same CPU omission. All commands are applied on both devices. Repeated control rows are not independent trials.

The independent plastic impact impulse is U m M/(m+M). The CPU solver initially sees only one finger. Its response includes 2/m + 1/M. The gear then shares jaw momentum. At the velocity stage the remaining gap g stays fixed. Closing faster than g/h triggers an update. With no previous load the predicted accumulator after n velocity visits is

    J(n) = max(0, U − g/h) m M/(m+M) [1 − (M/(m+2M))ⁿ].

This predicts all 384 recorded velocity accumulator values for the 24 ordinary future approaches within 0.00005 µN·s using the reconstructed rounded travel. Skipping only the first velocity visit would leave fifteen further visits. Setting the bias to zero alone would increase the early impulse. This calculation assumes the specified unloaded one-dimensional mechanism.

The reference calculation used rational arithmetic to predict events, plastic loss and impulse timing. A separate approximate iterative forecast was frozen before receipt with SHA256 30bf830db8c5379a72fb7445c749a8724783ffad9e3dc23d7827abb253409619. It predicts the first positive visit for all 240 CPU calls and their impulses to within 0.00041 µN·s. The two-call W column uses weight 2−t/H, and J is the total normal impulse. We use packet moments only for the CPU. The energy ledger includes actual external work calculated from the measured velocity change and mean plate speed across the command. See scored.csv and two-call.csv.

The included files describe the original experiment and its measured tables. [Offline checks](../../stock/EVIDENCE.md) cover selected rows and analytical bounds. Native build files and full solver traces are outside this release.
