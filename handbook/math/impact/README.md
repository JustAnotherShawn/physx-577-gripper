# Can the overlap shrink without storing an extra kick?

**Yes, in a one-step rigid model.** From the recorded 835 µs state, the left contacts are overlapped and already opening. The calculation predicts a right-side impact about 0.459 µs later. The plate loses 0.0274 J while spinning slightly faster. Applying a separate pose correction takes the deepest overlap from 760.53 to 745.53 µm. It would reach 753.43 µm through physical motion alone.

The earlier trajectory has already produced an impossible rigid overlap. These forecasts assume that overlap stores no elastic energy. They offer conditional comparators for the next 5 µs. They cannot recover a unique real impact history or establish longer-term stability.

## Forecasts and measurements at 840 µs

The incoming plate has 1.43124 J and a spin magnitude of 22.654 rad/s. Impulses below are normal magnitudes. All rows use the same 835 µs prefix. The first three use a hard jaw speed limit.

| Method | Left N·s | Right N·s | Plate J | Spin rad/s |
|---|---:|---:|---:|---:|
| Resolve first new touch, correct pose separately | 0 | 0.09760 | 1.40385 | 23.042 |
| Constrain the end gap, correct pose separately | 0 | 0.08317 | 1.40581 | 22.977 |
| Require 3 m/s recovery in the end-gap velocity solve | 2.85490 | 2.11767 | 6.98510 | 50.999 |
| Recorded V5, 3 m/s | 1.58116 | 1.26315 | 3.82924 | 38.054 |
| Recorded V5, refreshed 0.1 m/s | 0 | 0.12127 | 1.38507 | 22.982 |

Measured rows are PUSH modes 0 and 6 from the parent study. The coupled forecast enforces its recovery condition to convergence. It tests the effect of storing the recovery motion, without reproducing the TGS iteration schedule. Its left impulse appears when the recovery request exceeds the roughly 1.45 m/s opening rate in the end-gap solution. Reducing the pose-only request from 3 to 0.1 m/s leaves all impulses and physical velocities in the first model unchanged.

## Inputs and equations

- `start.txt` contains binary32 mass records, frame 19 poses and the interval from the uninstrumented PUSH 0 log. The `input_*.csv` files select frame 20, mode 0 from the parent device tables. P gives four world contact points and gaps. A gives the incoming solver velocity after preintegration and the joint-speed rescale from 0.11126 to 0.1 m/s. J and M check the speed bound, gearing and starting joint position. No output impulse is fitted.
- Work in the incoming mass frame for this short interval, with the plate inertia rotated into world coordinates. The velocity vector is (plate COM velocity, world angular velocity, jaw closing speed s). Jaw velocities are (+s, −s) along X. The two 26.5 g sliders give a reduced mass of 0.053 kg in s. This enforces the mimic constraint exactly. The base is fixed, so it can supply reactions. The two speed inequalities impose |s| ≤ 0.1 m/s. Joint travel limits are distant. The link 7 drive uses backward Euler with closing force 400q₇ − 80s in N and q₇ decreasing as s increases. The 100 N cap stays inactive. Gravity is zero.
- Each contact direction d acting on the plate has row (d, r × d, −σdₓ), with r measured from the incoming COM, σ = +1 at left and −1 at right. Positive normal speed means opening. The four initial rates are +1.4523, +1.5931, −0.3891 and −0.5293 m/s. The two right gaps are 402.405 and 0.243 µm. These are the recorded solver gaps. The independent full-box gap of 0.415 µm at the closest right point would change the timing.
- Each normal impulse is nonnegative and acts only at an active velocity bound. Tangential impulse opposes the final slip and is projected onto the Coulomb disk of radius μ times that point's normal impulse, μ = 0.25. An opening point with zero normal impulse carries no friction. This idealization omits friction-anchor history, estimated preload and constraint force mixing. The jaws have one combined speed reaction. The division of that reaction between coincident limits is unspecified.
- **impact** finds the first new zero by bisection, using trapezoidal free-flight displacement and implicit drive. It resolves a perfectly inelastic impact and then solves the remaining interval with drive. The already overlapped left points must avoid further closing. **end_gap** uses one step with a normal speed floor of min(0, −gap / dt), so the right point may finish at zero gap while still closing. **coupled** uses min(cap, −gap / dt) for the stored velocity instead. It intentionally mixes overlap recovery into momentum.
- For the first two methods, a separate frictionless projection finds the smallest mass-weighted change to the step's mean motion satisfying the recovery floor and jaw speed limits. Only the pose receives that change. At 3 m/s the first method adds 3.25 µm of COM displacement and 0.141 mrad of rotation. The deepest contact still overlaps by 745.53 µm. A continuing simulation must check the new geometry and avoid drift.

## Momentum and checks

The impact forecast gives ΔP = (−0.098592, +0.017330, +0.010065) N·s and ΔL about the plate COM = (+0.002332, +0.014800, −0.002640) N·m·s. The right tangent impulse is 0.02440 N·s. The closing-axis speed reaction is +0.08795 N·s and net drive impulse +0.0000448 N·s. The jaws finish opening at 0.09987 m/s. Turning the motor off changes the predicted right normal impulse by 0.000040 N·s. Varying μ from 0 to 0.5 gives 0.09715–0.09824 N·s. Relaxing the speed bound to 100 m/s, with the same input speeds, gives 0.02372 N·s.

Run `python3 -B reference.py` in this folder with Python 3.10 or newer. It verifies 18 rows in [predictions.csv](predictions.csv), checks the input slices against their originals if present, reverses the contact order, checks the frictionless single-contact answer algebraically and checks the physical impulse balances. Use `--write` to regenerate. The CSV reports touch time from 835 µs, signed gaps in µm, plate and combined kinetic energy changes, world momenta, the generalized jaw balance and solver residuals. L0, L1, R0 and R1 denote left and right contact indices.

In these solves, momentum balance errors are below 10⁻¹⁰ in SI units and active normal residuals below 10⁻⁹ m/s. As a sensitivity check, rotating the frozen inertia at fixed angular momentum changes plate energy by less than 0.000001 J. Finite rotations of the same points along the same normals change projected gaps by less than 0.001 µm. Those checks measure numerical consistency. Changes in contact features, friction law, jaw compliance and earlier collision history can matter much more.

Assisted by Codex
