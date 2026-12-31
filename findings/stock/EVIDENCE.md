# Three contact timing tests for PhysX

Assisted by Codex

These sphere tests isolate solver behaviour from the convex face selection in #577. **STOCK041 and PULSE042 use unmodified PhysX** at upstream revision `6dc53585d7db07346f53d0598a5fd3bfdce47d8d`, without the geometry candidate. Only public state and contact reports were collected. Separate CPU diagnostics cannot establish GPU internals.

## A real strike can finish with zero impulse

In [PULSE042](PULSE042.csv), a 106 g plate approaches two stationary geared jaws. Compare two brakes delivering the same opposing impulse. A 100 N pulse stops the plate clear. A 25 N pulse lasts four times as long and permits a plastic impact. The measured incoming velocities still equal their launch values. Each direction gives the same result.

| Offset | Backend | Entry gap nm | Time to strike at 25 N, µs | Required J, µN·s | Reported J | Jaw travel implies W, µN·s |
|---:|---|---:|---:|---:|---:|---:|
| 64 | CPU | 59.5701 | 9.0832 | 193.8785 | 0 | 68.665 |
| 64 | GPU | 59.6156 | 9.0915 | 193.8094 | 0 | 67.902 |
| 96 | CPU | 89.3724 | 15.3617 | 141.5578 | 0 | 35.095 |
| 96 | GPU | 89.4179 | 15.3731 | 141.4632 | 0 | 34.332 |

For measured gap g, closing speed w, plate mass M, paired jaw mass m and brake F, the impact speed is c = √(w²−2Fg/M). The first closing root is 2g/(w+c) and J = mMc/(m+M). The 100 N controls have no root and zero jaw travel. No subsequent coast impulse exceeds 0.000016 µN·s.

An independent check uses only jaw motion. For pulse duration T, outward jaw speed v and opening coordinate q, compression requires

    J = m(v₁ − v₀)
    W = m(Δq/T − v₀) = ∫(1 − t/T) dJ
    0 ≤ W ≤ J

For all eight weak-brake entries, even allowing half a binary32 spacing at the recorded endpoints, world centres require W above 32.043 µN·s while velocity allows |J| below 0.0000201 µN·s. The contradiction survives rounding of the final state. These bounds do not cover prior integration drift.

## A future strike can affect the present

[STOCK041](STOCK041.csv) tests two 62.5 µs calls. Between them subtract the original plate velocity from its actual velocity. Free motion then stops clear in all 24 late cases. At 64 position and 16 velocity iterations, 18 reverse on each backend. One CPU example at offset 4 and 106 g carries 134.786 µN·s across a 3.725 nm gap. After the command the plate retreats at 1.272 mm/s.

At 32, 64 and 128 position iterations with 16 velocity iterations, respectively 24, 18 and 6 first-call impulses per backend exceed 0.1 µN·s. At 128 the CPU also records two tiny reversals below that impulse screen. With zero velocity iterations no early impulses remain, but the six due controls receive only 26.9–33.3% of their required first-call load.

Withhold the command and inspect both calls together. Six CPU totals fall short by over 0.1 µN·s, up to 24.316 µN·s. GPU errors stay below 0.00034 µN·s. Thus testing only the final unbraked speed can hide an early transfer.

## What the modified CPU experiments establish

* [BRAKE040](BRAKE040.csv) records the first early impulse on velocity visit 64, after all 64 position visits. Remaining gap divided by the position interval sets the permitted closing speed. The predicted fraction of a full strike is max(0, 1−gP/(UH)) × [1−(M/(m+2M))^V], where g is the free gap after duration H, U is approach speed and P and V are iteration counts. It fits stock late-case outputs within 7.2 parts per million of a full strike.
* [TRACE044](TRACE044.csv) follows the finite brake. At offset 64 the CPU accumulator rises to 213.772 µN·s at position visit 20, reaches zero at 56 and stays zero from 63. The weighted integral remains 67.623 µN·s. The withdrawal precedes velocity iterations. The public records matched PULSE042.
* [MOTION043](MOTION043.csv) changes how CPU jaw travel is measured on the second unbraked call. Subtracting rounded world centres reproduces six shortfalls. Updating only joint pose gives ten. Using integrated local motion gives zero, although endpoint overlap can still reach 0.932 nm. The original early transfer remains.

## Directions to test

Keep speculative velocity corrections separate from elapsed motion. For an isolated pair, check the first closing root within the remaining interval before committing load. Other constraints may bring an apparently distant contact into reach. Preserve integrated relative travel and audit final public poses independently.

Commit velocity, displacement and sustained support together. [Finite035](Finite035.csv) distinguishes zero-speed grazing at exactly 51.7578125 N from strict avoidance for the nominal offset-64 case. [Support036](Support036.csv) adds jaw closing force. At 25 N it requires 328.283 µN·s of impact plus 210.861 µN·s of support. Their W columns use different horizons, 1 ms and 32.3486328125 µs respectively. [release044](release044.csv) is a reduced numerical model. Even a floor at the correct impact impulse missed the exit gap by up to 2.726 nm across 40 clean schedules. An event-time update recovered J, W and gap in these controls. General coupled contacts, friction, limits, rotation, runtime cost and native integration remain open.

## Reproduction details

Run `python3 -B check.py` for the offline numerical checks. The CSVs are selected measurements and reference rows, with source table names and digests in [sources.csv](sources.csv). The checker recomputes the counts, physical strike and support values and tests the supplied bounds and diagnostic summaries. It does not run PhysX. GPU flag 0 means CPU and 1 means GPU. Impulses and weighted impulses use µN·s. Visits start at zero.

For independent replication use SI binary32 inputs, TGS, external forces every iteration and articulation contact last disabled. Use three equal-radius spheres R = 0.005 m with 0.00030 m contact offset and zero rest offset. Set gravity, drive, friction, restitution, damping and sleep thresholds to zero. A fixed-base articulation has two 26.5 g opposed prismatic jaws with unit mimic ratio, zero offset, zero constraint force mixing and a 0.1 m/s speed limit. Jaw centres start at ±(R+q). The free central sphere starts at x with velocity sU for s = ±1 and U = 0.00762939453125 m/s. Set the same iteration counts on both actors. Let e = 2⁻³⁰ m and d be the offset.

* STOCK041 uses q = R+1024e, x = s(512−d)e and masses 53, 106 and 318 g. Use d = −4 for due controls and 2, 4, 6, 10 for future hits. Only `run` withholds the boundary command. Both `run` and `brake` use P64/V16.
* PULSE042 uses q = R+17550e and x = s(17550−8192−d)e. Approach for 1 ms at P192/V16. Apply −sF to the plate alone for T = MU/F at P64/V16, then coast for 1 ms minus T. Round the product MU and T to binary32. Compare light (25 N) with fine (100 N) at d = 64 and 96. Use the returned pre-pulse state and readback mass for the table above.
