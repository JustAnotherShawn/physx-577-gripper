# A bounded normal moment can reproduce the two shear impulses and pitch travel

[Experiment index](../README.md) · Historical simulation notes · Shear-Geometry

**Yes, if each pad’s load can change independently within the call.** A planar example with memoryless Coulomb friction reproduces both integrated normal loads, both side normal angular impulses, the two vertical shear impulses and the recorded change in pitch. The force split varies sharply. This is an existence test. The recorded endpoints cannot reconstruct a unique force history.

## Which arms are available?

For the ANCHORTRAVEL CPU +0.30° run switched on at 250, call 300, divide each nonzero normal Y angular impulse by its normal impulse magnitude. The short arms are 110.02150–110.02156 mm and the long arms with nonzero load are 150.99974–151.00026 mm. The impulse-weighted arms are **110.021503 mm left and 111.513052 mm right**. Both left long-arm points reported zero load. arms.csv gives all eight records.

In the reported-arm cases, keep that point distribution fixed within each side. Scale all its normal forces together and use the effective arms throughout. This preserves each point’s normal impulse and normal angular impulse. The net normal torque in every phase also lies between 0.1101 Nᵣ − 0.1510 Nₗ and 0.1510 Nᵣ − 0.1101 Nₗ, in N·m for forces in N.

The rounded lower arm limit 110.1 mm is actually above the measured left mean. A separate rounded-split example enforces both individual arm bounds with 110.200 and 111.688 mm. It preserves the total normal angular impulse and both normal load integrals. Exact separate normal moments are infeasible under that rounded lower limit.

## One construction

m dv/dt = Fₗ + Fᵣ
    I dω/dt = bᵣ Nᵣ − bₗ Nₗ + a(Fₗ − Fᵣ).

In each phase use constant positive normal forces and shear within ±0.5 times each normal force. The example below uses measured effective arms and targets pitch travel without imposing a vertical travel constraint. Forces are in N.

| Phase | End in µs | Left normal | Right normal | Left shear | Right shear |
|---|---:|---:|---:|---:|---:|
| A · Both sliding down | 20.00 | 1.043698 | 0.932881 | +0.521849 | +0.466440 |
| B · Both stuck | 1678.86 | 2.342976 | 2.416615 | −1.170642 | +1.170642 |
| C · Left stuck, right sliding up | 1728.86 | 1.033688 | 0.051684 | +0.096389 | −0.025842 |
| D · Left sliding down, right up | 4000.00 | 0.000212 | 0.004243 | +0.000106 | −0.002121 |

Solve A for simultaneous rest. In C choose the right normal as 5% of the left and solve the zero left slip acceleration for its shear. In D reverse that load ratio. The two remaining impulse scales in C and D follow from final vertical and angular momentum. Use the unused impulses in B. They balance both force and torque at rest. Since the phase endpoint rates depend only on impulses, durations can then be chosen to give the specified pitch change. All slips are affine within a phase, so their endpoint signs suffice to check saturated sliding and sticking throughout.

The resulting shear impulses are −1926.430152 and +1945.146010 µN·s. The normal angular impulse is +14.826604 µN·m·s. The pitch change is −1.180110 µrad. Friction dissipates 0.178709 nJ. The prescribed normal torque supplies 1.008663 nJ in the two-coordinate model. Passive friction does not imply that the external normal reactions are passive.

## Velocity checks and precision

The model exits at −0.846716 µm/s and −457.967071 µrad/s. The recorded rates are −0.846655 µm/s and −457.971910 µrad/s. Those small differences remain because the model fixes the shear arms, ignores the vertical component of the normals and omits damping and other axes. The recorded endpoint mean rates times 4 ms give −33.574 nm and −0.87133 µrad. These are two-point estimates. Motion within the call need not be linear.

**The centre’s Z travel is unresolved.** The −8.260793 nm figure comes from reconstructing the actor pose plus its rotated centre offset. All eight trace rows entering 300 and 301 give the same plate mass Z word 3e8006c1, or 0.2500515282154083 m. The binary32 spacing there is 29.802322 nm. Equal rounded values cannot establish zero travel either.

The same impulse and pitch constraints admit +2.18049 nm (reported-pitch), zero (reported-zero), and the optional reconstructed −8.26079 nm (reported-four and reported-split). For the latter sensitivity tests two duration equations impose both pitch and vertical displacement. Splitting A and D into unequal force intervals reduces the largest normal force from 12.66 to 3.97 N while taking one pad as low as 0.000000187 N. These examples depend on very unequal, nearly unloaded intervals. No claim is made that the actual pads can sustain such a profile.

## Scope and replay

The impossibility result for constant pad loads survives. Independent load variation changes the instantaneous friction capacities. This construction treats the normal loads as inputs. It does not solve horizontal motion, jaw compliance, changing contact geometry, nonpenetration, the full three-dimensional friction cones or actuator energy. It does not establish that the solver followed any of these phases.

## Included tables

[arms.csv](arms.csv) · [cases.csv](cases.csv) · [history.csv](history.csv) · [precision.csv](precision.csv)

Assisted by Codex
