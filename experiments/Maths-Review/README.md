# When the right calculation gives the wrong push

[Experiment index](../README.md) · Historical simulation notes · Maths-Review

**PhysX #577 · maths review · 30 December 2026**

We checked whether a small assumption could cause a large error even if the arithmetic is correct. We found one exact example in the contact geometry and a second, measurable effect in the recovery rule. The isolated control shows why the recovery rule alone cannot explain the launch.

## 1. Which side of the plate?

Put the witness on the near surface of an exact slab. Let the slab thickness equal the admission tolerance T. The two signed plane distances are 0 and −T. Both enter. The minimum is −T, so the near face misses the strict comparison 0 − (−T) < T by equality. This needs no rounding error. It can turn the normal of the opposite face into the winner before any force is computed.

We recompiled the isolated contact generator on the Mac and replayed 74 frozen poses in both body orders under two compiler settings. The 296 evaluations per variant share the same poses. This is a host replay of captured geometry.

| Ranking and cutoff | Wrong signs | Depth errors above 10 µm |
|---|---:|---:|
| Signed, strict | 21 | 72 |
| Signed, inclusive | 10 | 32 |
| Magnitude, either cutoff | 0 | 16 |

Equality fixes the ideal slab. An outward witness shift of just 0.931323 nm is enough to defeat that change on a recorded neighbouring plate. Magnitude alone still gives a depth error up to 228.886 µm. This is the original wrong-face problem at frame 135.

## 2. Which gap sets the recovery speed?

We looked at a later, separate V5 restart from the state before frame 137. In a 5 µs step with 64 position passes, each pass covers 78.125 ns of simulation. The measured 3 m/s limit is reached at **0.9375 µm** if the point starts embedded, but at only **0.234375 µm** if it starts clear and crosses into overlap during the solve. That fourfold difference comes from keeping the slope chosen when the constraint was prepared.

At step 19, pass 53, the right point had started 5.225651 µm clear. It was now 0.233120 µm inside and opening at 0.888808 m/s. Its stored rule requested 2.983934 m/s and added 0.049894 N·s. Re-evaluating just that visit as an overlap asks for 0.745984 m/s and releases 0.003401 N·s of existing support. The total normal impulse stays positive. Seven such changes of sign occurred in the two-step calculation with the other inputs frozen.

## 3. Does changing that assumption stop the launch?

It changes a hard articulated row with zero restitution and zero target only after an initially positive gap becomes negative. Early braking, initially embedded rows, the host setter and velocity iteration count were left alone. The instrumented V5 traces establish the rule and pass counts. The live outcomes below come from two uninstrumented builds using the same executable.

| Plate kinetic energy | V5 | Changed rule | Change |
|---|---:|---:|---:|
| Reached 830 µs | 2.247559 J | 2.247559 J | 0 |
| 835 µs | 1.431242 J | 1.413427 J | −0.017816 J |
| 840 µs | 3.829242 J | 3.852470 J | +0.023228 J |
| 875 µs | 7.285301 J | 7.294273 J | +0.008972 J |
| Cold restart, 835 µs | 1.599327 J | 1.540938 J | −0.058389 J |
| Cold restart, 840 µs | 4.005065 J | 4.031831 J | +0.026766 J |

At 835 µs the plate already spins faster despite the smaller energy, 23.264 versus 22.654 rad/s. The first changed recorded body state is at the end of the 830–835 µs call. Restoring the state directly at 830 µs gives the same direction of change on the two calls, with different magnitudes.

All 14 extra impact and coasting pairs retained their peak combined energy. Ten trajectories changed. In the ±1° tests the first change is at 500 µs, after the peak at 200 µs. On 41 ordinary grips every recorded trajectory changed somewhere. The largest sampled positional difference from V5 was 3.697 µm. There were no reported separations at or below −1 mm. Small differences still need a physical explanation. **Do not promote this diagnostic to a fix.**

## 4. Can a gentler first step hide a later kick?

Change only the call at 830 µs and restore the usual 64 position passes and 5 µs steps immediately afterwards. All starts match at 830 µs. One velocity pass remains. The GPU trace confirms the six position counts and the live cap. Energy here includes the plate and both moving jaws. The first column of energy ends at different times for the longer calls, so use the common clocks for comparison.

| Passes | Call (µs) | First end (J) | At 850 µs (J) | At 875 µs (J) |
|---:|---:|---:|---:|---:|
| 4 | 5 | 0.842930 | 8.423025 | 8.404186 |
| 16 | 5 | 0.087896 | 6.333268 | 7.358889 |
| 64 | 5 | 1.431570 | 6.232302 | 7.285760 |
| 128 | 5 | 3.106467 | 6.493989 | 7.372093 |
| 64 | 10 | 1.614952 | 5.501336 | 7.088137 |
| 64 | 20 | 1.800898 | 1.800898 | 6.794035 |

With 16 position passes the system has only 0.088 J left at 835 µs, then reaches 7.359 J by 875 µs. A low first reading would have been misleading. Changing the number of passes changes both the substep and the coefficient β = min(0.8, 2/√P). It also changes how often other constraints act. This sweep cannot assign the resulting differences to β alone.

## 5. Does a saturated correction necessarily leave a kick?

We used a 1 kg sphere opposite a fixed sphere with no drive, gravity, damping, friction, restitution or spin. Fourteen combinations of step size and pass count, sixteen signed starting depths, five speeds and two backends gave 2,240 lane histories. Each has a starting record and 12 simulation calls. A 1.000240 µm overlap at rest with 64 passes and 5 µs lies above the theoretical 0.9375 µm threshold. The GPU moved the sphere 1.000240 µm and ended at zero speed. The CPU moved it 0.996515 µm and also ended at zero speed. Across the resting lanes, the highest observed outgoing speed was 2.39 × 10⁻⁷ m/s or less.

A numerical push can move a body during position passes and be given back by the velocity solve. In the gripper, other contacts, limits and coupling change what can be taken back. A cap by itself does not explain the persistent gain. This control uses the rigid sphere path, separate from the articulated jaw rows.

### A one-call difference in the collision clock

With a nominal 10 µm clearance and approach at 0.5 m/s, CPU and GPU differed in speed by more than 10⁻⁶ m/s on two of 13,440 paired post-step samples. Both were the fourth call at 5 µs and either 64 or 128 passes. The CPU was still travelling towards the wall at 0.5 m/s. The GPU had stopped. Both had stopped by 25 µs.

| Elapsed | CPU gap (µm) | GPU gap (µm) |
|---|---:|---:|
| 5 µs | 7.614493 | 7.499009 |
| 10 µs | 5.230308 | 4.999340 |
| 15 µs | 2.846122 | 2.499670 |
| 20 µs | 0.461936 | 0 |
| 25 µs, 64 passes | 0.018626 | 0 |

The CPU adds each increment to the world coordinate. At this coordinate the binary32 spacing is 3.72529 nm. A requested 39.0625 nm move rounds to 37.2529 nm. After 256 such additions it has travelled only 9.536743 µm. The GPU accumulates a local displacement before adding it to the world position. Repeating each backend’s arithmetic reproduces every pre-impact position and the remaining CPU gap exactly.

As a control, reverse the motion so contact cannot occur. These two accumulation rules match all 168 sampled positions on each backend, bit for bit. This is a timing difference in simulation explained by numerical precision. It supplies no evidence of a wall-clock delay and does not establish the cause of the gripper’s launch.

## 6. Which constraints supplied energy?

For one frictionless row at fixed geometry, ΔK = J u + ½ R J². A positive impulse at opening speed u ≥ 0 always adds kinetic energy. Even for u < 0, an impulse greater than −2u/R adds energy. R is the physical change of relative velocity per unit impulse. The regularized solver denominator includes a further term. It cannot be substituted for R in this identity.

We independently reconstructed the plate and both sliders during the V5 835–840 µs step. Contact normals added 4.600262 J, tangential contact removed 0.119715 J, the speed limits removed 1.885099 J and the mimic constraint removed 0.196856 J. Drive and entry terms removed about 0.000520 J more. The measured combined gain was 2.398070 J. The reconstruction agrees within 2.3 µJ. These are changes in kinetic energy in solver order. Removing one constraint would also change the inputs to the rest.

The next question is how much of the separation velocity survives once another constraint reacts. Test a free pair first, then add a sliding joint, a speed limit and a second contact one at a time. Keep the incoming relative velocity, gap, inertia and time step fixed. Track the first pass where the accepted correction can no longer be released. Check genuine braking, slip, angular impulse and renewed overlap as well as energy.

This summary includes the reported results only. The underlying case histories are omitted.

Assisted by Codex
