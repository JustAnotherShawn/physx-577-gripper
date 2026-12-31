# Equal speeds can still produce a push in PhysX

[Experiment index](../README.md) · Historical simulation notes · Glide

A jaw and a free sphere started exactly touching and moving together. No drive, gravity, friction, restitution or earlier impact was present. **In 28 of 32 moving CPU cases at the four selected speeds the solver accumulated a positive normal impulse.** Only 12 still reported one at the end. All 64 additional CPU controls at rest or moving one world-coordinate increment per position visit stayed at zero. These counts describe this test matrix.

## The first false push

In scene 25 the right jaw and the 159 g object both travel at 1.25 mm/s. In the first tick the jaw centre advances 0.931323 nm and the plate advances 1.220703 nm in the solver. The initial gap and relative velocity are still exactly zero in the row inputs. A difference of −0.289381 nm in the two travel estimates asks for a separating speed of about 0.0741 mm/s.

Counting from zero, the right impulse changes from zero at visit 0 to 1.682707 µN s at visit 1, then back to zero at visit 2. The final callback says zero. Starting one coordinate spacing away in scene 24 gives no pulse. Both outcomes were specified in the pre-launch request. The trajectories end about 11.3 nm open after one call.

The CPU first positive visit, both travel estimates at that visit and the impulse, or the absence of any pulse, matched a calculation from the initial settings in all 96 scenes. Two rounding operations matter. The calculation predicts insufficient travel at the joint itself in 16 cases. In the other 12, forming the jaw centre from the joint loses another 0.465661 nm and changes which body appears to have travelled farther. Setting just the difference in travel to zero in the first positive update gives zero impulse in every case.

## What the endpoints hide

Each row below covers the 32 selected moving cases. A call lasts 62.5 µs with 64 position and 8 velocity visits. Strict positivity counts even a last-bit impulse. World overlap uses the stored centres and binary32 diameter. The travel check allows 1 nm and 0.1 µN s. The second call inherits the first endpoint.

| Backend and call | Internal positive | Positive report | Overlaps | Worst overlap nm | Travel failures |
|---|---:|---:|---:|---:|---:|
| CPU first | 28 | 12 | 12 | 1.115 | 12 |
| CPU second | 16 | 8 | 16 | 1.540 | 16 |
| RTX first | unobserved | 8 | 16 | 9.840 | 0 |
| RTX second | unobserved | 0 | 16 | 7.883 | 8 |

The peak first-call CPU accumulator was 10.0462 µN s. The largest reported first-call impulse was only 0.009472 µN s on CPU and 0.00000130 µN s on RTX. No drive or passive-energy screen failed. Neither the small residuals nor the larger withdrawn estimates demonstrate the original gripper launch. GPU internal events cannot be inferred from these endpoints. This is a reduced axial simulation on the retained checked CPU build with interventions disabled and the unchanged ROT V5 GPU module.

## Evidence

All 74 listed return files and the build, inputs, source chain and module records were checked. The CPU replay reproduced all 27,648 updates. The follow-up LOCALSTEP577 experiment separates storage of joint position from the displacement used at contacts and includes real impacts as controls.

## Included tables

[entry.csv](entry.csv) · [first.csv](first.csv) · [pulses.csv](pulses.csv)

Assisted by Codex
