# Four contacts and a reversing jaw

[Experiment index](../README.md) · Historical simulation notes · Point-Replay

**The plate and jaw were already moving apart.** The two replay angles begin with four overlapping points on the left pad. The same two deep points get the special recovery rule in every measured start. During the call, the shallower contacts briefly push, the jaw can reverse, and the second deep contact can retain almost exactly the impulse seen in the final report.

The best place to see the difference is visit 34 in the instrumented later-release build. Immediately before it, the two deep contacts together hold 0.29315 N·s in all five traces, and the plate carries about 89.55 mJ of temporary kinetic energy. The jaw is moving in opposite directions in the quiet and kicked examples.

| Mode | Peak stored on shallow pair | Jaw X entering release | Deep B remaining after release | Plate energy at end |
|---|---:|---:|---:|---:|
| 13 | 0 | −99.90 mm/s | 0.557 mN·s | 1.706 nJ |
| 106 | 4.023 mN·s | −26.38 mm/s | 0.553 mN·s | 0.271 nJ |
| 107 | 7.396 mN·s | +38.84 mm/s | 17.776 mN·s | 0.338 mJ |
| 108 | 12.095 mN·s | +99.93 mm/s | 44.854 mN·s | 2.165 mJ |
| 15 | 73.999 mN·s | +99.94 mm/s | 44.854 mN·s | 2.164 mJ |

A negative velocity points outward for this jaw. The three middle angles are 25.31, 29.53 and 33.75 µrad from mode 13. They span about 0.00048°. These are samples across the transition. They do not locate an exact threshold.

## Where the push survives

1. **Visit 5.** In mode 15, shallow A now asks for 2.209 m/s of separation while its current gap rate is 1.871 m/s. It adds 8.027 mN·s. Shallow B adds 1.471 mN·s. At visit 4 the gap rates had exceeded both requests. The two shallow points never build any normal impulse in mode 13.
2. **Visits 6 to 16.** Mode 15 builds up 74.0 mN·s on the shallow pair by visit 9. As those impulses are unwound, the jaw reverses. Its X velocity after the joint limit changes from −60.8 mm/s on visit 10 to +78.2 mm/s on visit 11. The speed limit and the constraint linking the fingers have already acted on the outward push. The shallow pair has returned to zero by visit 16. Mode 106 also gets a brief push on visits 6 and 7, but the jaw stays outward and the final impulse is zero.
3. **Visit 34.** In each replay, the first deep point gives the plate its full 146.58 mN·s back. With an outward jaw, that first row also brings the jaw’s normal component close to zero. With an inward jaw, the give-back rule leaves it moving inward. Deep B consequently sees a different relative velocity even though the plate point is moving at almost exactly the same speed.
4. **The remaining visits.** In mode 13 the last 0.557 mN·s disappears at visit 35. In mode 15 the remaining normal load is redistributed between the two deep points. They finish with 8.783 and 36.130 mN·s. Both shallow points finish with zero.

### Why the remainder is so close to 0.045 N·s

On the second deep row in mode 15, the plate point is moving at 0.32934 m/s and the jaw at 0.09994 m/s along the push direction. The row sees 0.22940 m/s of separation. Its plate response is 2.25513 m/s per N·s. The return to the plate is 0.22940 ÷ 2.25513, or 0.10172 N·s. Deduct that from 0.14658 N·s and the stored remainder is 0.04485 N·s.

Holding the other operands fixed and setting only the jaw term to zero in that row would leave 0.000537 N·s. The jaw term accounts for 0.04432 N·s of the observed 0.04485 N·s. This is a one-row arithmetic check. It does not justify zeroing a real jaw velocity.

### How much depends on this candidate?

We ran the same two initial states on the retained V5 library without C1. Both ended with zero reported normal impulse and less than 0.19 µJ in the plate after the single call. That identifies a new sensitivity in the later-release experiment at these specific starting states. It does not clear V5 of the larger kick when starting the full trajectory at 0.5 mm overlap. The default C1, the counted variant and a future candidate must be evaluated separately.

# PhysX 577 · the starting condition for the angle pair

These traces are a cold replay of the seventh 100 µs step. The ordinary 10 mm geometry was kept. Modes 13 and 15 carry the starting velocities measured after six calls on the later-release diagnostic. The GPU library is V5 plus C1 plus COUNT +1. This holds the release until the 34th position visit, with 64 position visits and one velocity visit. No sine change is present. Gravity and the jaw drive were off, the joint speed limit was 0.1 m/s and the mimic constraint and fixed support were present.

## What moves at the contact?

All four left contacts start overlapped and separating. The plate's local surface is initially moving less than one micrometre per second along the normal. The left jaw is moving out at about 29.8 mm/s. Both jaw velocities reverse sign by the end of mode 15. The plate has 2.164 mJ of kinetic energy then. The plate and both jaws together rise from 23.53 µJ to 2,418.48 µJ. The same total in mode 13 rises from 23.53 to 43.07 µJ despite a nearly stationary plate.

| Contact | Depth at start, mode 13 | Depth at start, mode 15 | Reported impulse in 15 | Plate speed at end of 15 | Gap rate at end of 15 |
|---|---:|---:|---:|---:|---:|
| Deep A | 95.98 µm | 103.37 µm | 8.783 mN·s | 89.09 mm/s | −8.91 mm/s |
| Deep B | 95.46 µm | 102.89 µm | 36.130 mN·s | 98.14 mm/s | +0.14 mm/s |
| Shallow A | 7.12 µm | 17.31 µm | 0 | 119.55 mm/s | +21.55 mm/s |
| Shallow B | 7.64 µm | 17.80 µm | 0 | 110.50 mm/s | +12.50 mm/s |

The jaw’s speed at the end of mode 15 is +98.00 mm/s along the direction from the left jaw into the plate. Positive gap rate means separation is increasing. We reconstruct the reported world point using the end pose, exactly reversing the host’s local-coordinate conversion to printed precision. We use the rigid point velocity, centre velocity plus angular velocity crossed with the lever arm from the centre of mass, and project onto the reversed reported normal. These are endpoint estimates at the recorded world points. The solver uses its own fixed contact arms within the call.

## What is being switched?

At 100 µs and 64 position visits the initial uncapped request is 160,000 times the overlap in metres. The cap of 3 m/s takes effect at 18.75 µm. In both starts the same two deep points exceed it, while the other two stay under it. The shallower requests rise from 1.14 and 1.22 m/s to 2.77 and 2.85 m/s. The decisive comparison within the step is between each point's current separation rate and its current target after contributions from earlier rows.

The original 0.043 N·s estimate for an arriving jaw is close to the measured total, but the replay begins with opening motion and no drive. The joint speed limit specifies a speed, not a 100 N limit on impulses transmitted by a fixed support. The two jaws and plate do not form an isolated system. This is an overlap-recovery test. Any claim about the actual impact that might precede an overlapping state would require a specified collision history.

## Check against original C1

The next ten runs used the original C1 library and the counted-half control on the identical one-call executable at five of the angles. All five original C1 endpoints agreed exactly with their counted-half partners in the body words, state lines and contact reports. Delaying the release by one visit changed the endpoints slightly while preserving the sampled transition. Both recovery timings show the sensitivity. Only the deliberately later timing has internal traces in this study.

| Mode | Original C1 | Counted halfway | One pass later |
|---|---:|---:|---:|
| 13 | 1.71 nJ | 1.71 nJ | 1.71 nJ |
| 106 | 0.28 nJ | 0.28 nJ | 0.27 nJ |
| 107 | 0.33764 mJ | 0.33764 mJ | 0.33794 mJ |
| 108 | 2.16252 mJ | 2.16252 mJ | 2.16487 mJ |
| 15 | 2.16195 mJ | 2.16195 mJ | 2.16397 mJ |

The [measured comparison](originals.csv) contains plate and total kinetic energies in joules, as well as final normal impulses, speeds and the loaded library identities for each run.

## Evidence and original replay

RTX 3090 experiment, 30 December 2026. The later-release build uses V5 plus the first candidate and COUNT +1. The trace adds diagnostic output only. We checked that the observed GPU modules matched the expected hashes, the same one-call executable and scene were used throughout, and all 17 starting states had the same plate and jaw velocities and the same jaw positions. The maximum difference in reconstructed plate centre was 5.39 nm. Position is adjusted for the plate’s local centre-of-mass offset when rotating it.

The five instrumented runs each matched the corresponding uninstrumented start, final body words, printed states and contacts. Host output interrupted a few GPU output lines. The original verifier checked that the recovered text streams account for the entire original log after newline normalization. Each trace supplies 260 normal-row visits, including two give-back rows. The verifier recomputes the requests, impulse bounds, returns, joint speed clamp, friction limit and terminal normal impulses against the captured records.

## Included tables

[originals.csv](originals.csv) · [pads.csv](pads.csv) · [passes.csv](passes.csv) · [points.csv](points.csv) · [runs.csv](runs.csv) · [states.csv](states.csv)

Assisted by Codex
