# CPU gripper | Which changes could the same rigid contacts produce?

[Experiment index](../README.md) · Historical simulation notes · Anchor-Consistency

The original analysis required byte-exact reproduction. The portable comparison reports any last-digit variation separately and accepts only numeric fields within 10⁻¹⁰ relative or 10⁻⁷ absolute in the printed units. The original analysis used the output, push and anchor traces and checked the MEMSWAP friction table by SHA-256. This edition includes the [chord](chord.csv) and [moment](moments.csv) calculations.

## Same motion, two translations

Every observed solver packet on call 184 matches across preclose, precross and give. Replaying the same 64 post-left plate velocities in binary32 gives −429.626 nm accumulated displacement, −581.145 nm from 64 world additions and −432.134 nm from one final world addition. Both world results match their respective incoming poses at 185. See oneadd-dynamics.cpp lines 1177–1187, 1225 and 1323–1330. The resulting 149.011612 nm discrepancy is arithmetic. A real common translation could yield that same left error change if the whole plate moved. The transfer alone holds the plate fixed. It does not demonstrate actual slip.

The left sites share birth 182, matching local identities and a fixed jaw orientation. For the jaw chord D from slot 0 to 1, and the logged jaw-minus-plate error e, the plate chord is C = D − (e₁ − e₀). Rigid transport must preserve length because the host co-locates each seed at birth (memswap577.cpp lines 83–115). The unchanged and common-shift cases preserve length within 0.000005 nm. First and second are synthetic single-slot probes. They change the length by −88.109 and +88.109 nm. At fixed X the corresponding additional plate Y differences needed to restore length are −109.254 and +109.255 nm. These paired changes would rotate the projected chord about X by roughly ±2.661 µrad relative to preclose. The actual 185 projected rotation from birth was −0.052 µrad. In chord.csv, chord_roll_urad records the projected angle *before* adding the missing Y displacement. The hypothetical length-preserving angle change follows from the vertical change divided by the signed 56 mm transverse span to first order. A projected chord angle alone does not uniquely determine the rotation in 3D. The rigid length check assumes the same two material point pairs. A model with contact migration or deforming material need not satisfy this assumption.

## Retention and support

At 182 and 183 left callback magnitudes use 95.7%, 76.1% and then 82.5%, 87.4% of the equal per-slot budget. Both calls report zero lower normal impulse but a lower anchor magnitude of 1030 and 885 µN·s respectively. No per-visit trace covers those two solves. At 184 the solver sets the left patch break flag on visits 0–10 and 15–20 and finishes with that flag clear. These visits are solver revisions within one call. A temporary flag does not establish physical sliding. Final projected T1 errors of −3.03 and −5.40 nm differ from the next prepared errors. Retention is no proof of uninterrupted sticking.

In gain-prep.cpp, lines 1185–1210 assign half the patch friction budget to each anchor and install the selected error. Lines 2987–3001, 3043–3087 and 3179 reset the broken flag locally, OR the two clamp tests and store that visit's result. Lines 1913–1915 write back breakage. V5 source/lowleveldynamics/src/DyContactPrepShared.h lines 72–101 reuses eligible unbroken patches with ID 65535. DyFrictionCorrelation.cpp line 175 skips regrowth at two anchors.

## Necessary local friction bound

Hold the measured normal impulses Nᵢ at the reported callback sites. Let wᵢ = Nᵢ/ΣN, P be their weighted centroid, R the weighted RMS distance in YZ from P and A = 0.5 ΣN. If friction impulses fᵢ at those same sites sum to F and obey |fᵢ| ≤ A wᵢ, then for nonzero weights the weighted variance of fᵢ/wᵢ is at most A² − |F|². Zero weights allow zero impulse. Subtracting F inside the centered moment sum leaves it unchanged. Cauchy–Schwarz gives |Mₓ about P| ≤ R √(A² − |F|²). This allows any impulse direction and makes no slip assumption.

| Case | Absolute callback moment, µN·m·s | Allowed | Allowed with 10 ppm extra capacity |
|---|---:|---:|---:|
| preclose right 184 | 10.490 | 0.140 | 0.285 |
| preclose left 185 | 4.882 | 0.087 | 0.236 |
| preclose right 185 | 0.068 | 25.641 | 25.643 |
| give right 185 | 7.865 | 2.139 | 2.159 |

The two-anchor patch can deliver a callback wrench impossible under these same local loads. A pass is inconclusive. This checks reported impulse locations on the jaw, without inferring actual body torque from them. Moving pressure, alternate normal distribution, compliance and changing support within a call require separate tests. The centroid shift column is a lower bound if R and total capacity remain fixed. The minimum coefficient is also a lower bound.

Next, replay the fixed 184 right and 185 left and right patches with the same total friction budget distributed across the four normal sites in proportion to their measured normal impulses. First compare feasible wrenches offline at fixed F. Then test coupled responses with site-local limits and matched bias preparation. Separately trace 182–183 if uninterrupted sticking matters. Preserve the original gain and position controls in both tests.

## Included tables

[chord.csv](chord.csv) · [moments.csv](moments.csv)

Assisted by Codex
