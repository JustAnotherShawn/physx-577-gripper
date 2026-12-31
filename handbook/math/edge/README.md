# Independent tip-on-edge comparison

**The first push in A has almost exactly the same total normal impulse in both GPU runs. Its application height explains the difference in spin.** This is a separate two-body experiment. It cannot identify the cause of any articulated gripper event.

The independent calculation supplied two models. One resolves sequential inelastic impacts at zero geometric gap, using sticking Coulomb impacts in B. The other uses a converged 4 ms semi-implicit contact solve that allows the face to seat. It is an independent discretisation, with different integration and contact handling from GPU TGS. Neither model establishes the material compliance or impact law of a real object.

All four runs start with the same geometry and approach. A uses an immovable plate, zero friction and a −2.75 mm load height. B uses a free plate, friction 0.5, angular damping 0.05 s⁻¹ and −1.50 mm. The 0.053 N push and corresponding constant world moment act from 48 to 148 ms, frames 12–36 inclusive. The gap at 48 ms is about 30 µm. Independent first and second impacts fall at 49.3435 and 49.4902 ms in A, 49.3686 and 49.5381 ms in B. GPU frame 12 ends at 52 ms. The GPU records give no exact within-frame impact times. Frame 36 is the last loaded state, frame 37 the first unloaded one.

## Signed pitch in degrees and projected relative rate in rad/s

Each cell gives pitch / rate. Positive pitch swings the top of the tip away from the plate. Rates are angular velocity differences projected onto the moving plate pitch axis, which can differ from the derivative of the displayed angle.

|Case and time|Independent events|Independent 4 ms|Stock control|V5|
|---|---:|---:|---:|---:|
|A 52 ms|−0.34145 / −1.76079|0 / 0|+0.44359 / +1.94110|−0.00024 / −0.000007|
|A 148 ms|+7.82380 / +2.58766|0 / 0|+99.05150 / +35.50973|−0.00002 / ≈0|
|A 152 ms|+8.41685 / +2.58766|0 / 0|+106.38012 / +3.52868|−0.00002 / ≈0|
|A 2 s|−77.59482 / +2.58766|0 / 0|+120.03079 / +3.52875|−0.00002 / ≈0|
|B 52 ms|−0.19871 / −1.32014|0 / ≈0|−0.00028 / +0.01868|+0.00037 / +0.01036|
|B 148 ms|−0.53872 / +0.23279|+0.000002 / +0.000016|+0.00022 / −0.00615|+0.00044 / +0.00510|
|B 152 ms|−0.48543 / +0.23277|+0.000007 / +0.000038|+0.00228 / −0.00612|+0.00432 / +0.00512|
|B 2 s|+23.31564 / +0.20245|+1.51550 / +0.00515|+0.82339 / +0.00052|+2.00435 / +0.00936|

**A.** At 52 ms stock applies all 742.0009 µN·s near the tip centre height. V5 applies 547.6715 there and 194.3280 at −3 mm. Adding the impulse moments Σ(z − zCOM)J to the imposed 0.00014575 N·m × 0.004 s and dividing by 3.00333 × 10⁻⁷ kg·m² predicts both rates within 0.000001 rad/s using unrounded values. V5 tracks the seated solution on pitch, although its first two normal impulses are 742 and 212 µN·s versus 543.33 and 410.67 in the independent 4 ms model. Stock matches neither model. Its first unloaded frame carries a further 2150.798 µN·s and the spin drops sharply. Unwrapped at 2 s stock has turned +480.031°, the event calculation +282.405° and V5 essentially zero.

**B.** Both GPU pitch trajectories at these checkpoints are much closer to the seated solution. At 2 s, yaw / total 3D angle in degrees are −18.309 / 28.743 for events, −18.267 / 19.000 for discrete, −18.056 / 18.592 for stock and −17.742 / 18.554 for V5. V5 is closer to the discrete pitch, stock to discrete yaw and total angle.

## Reproduce

Run `python3 compare.py` with the standard library. It verifies log hashes, GPU module records and identical starting records, then regenerates `comparison.csv` for 32 checkpoints × 4 sources. Stock is the unmodified control build. The module fields in `runs.csv` come from the corresponding loaded-module records. The scene hash matches across all four. Executable hashes differ. The blind input files and two returned checkpoint tables are included. The independent solver was not rerun.

For normalized actor quaternions let u = R_tip n and (a,b,c) = R_plate (n,t,k) with axes in `inputs.json`. Pitch uses atan2(−u·c,u·a), yaw atan2(u·b,u·a), and total angle 2 acos(|q_tip·q_plate|). Yaw can jump by 180° when u·a changes sign during A's spin. GPU pitch is unwrapped through every pose. The supplied B event pitch is extrapolated while its unwrapped column uses the fine run. GPU impulses sum per-point callback vector magnitudes, excluding tangential friction. Console impulses use µN·s and the CSV uses N·s.

Assisted by Codex
