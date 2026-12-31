# Return035 · Two contacts can be real within a single call

[Experiment index](../README.md) · Historical simulation notes · Return035

The isolated driven model now explicitly continues the same call after each side change. On the previous 1,440 trajectories all 3,825 earlier calls reproduce. We extended the 780 first-deadline cases through one more call. All 195 cases with a 106 g plate strike the left face in this added interval, and 13 continue to a second strike against the right. None of the 585 heavier cases has a strike in that interval. Setting the event limit to one correctly refuses each double strike.

## Example b0

The ideal common jaw coordinate starts 95 × 2⁻³⁰ m above closure, closing at 1.04283739347 mm/s. The plate is seated on the left, moving to the right. The end of the first call is only 0.0400692 pm short of contact. The right strike occurs 22.454118 ps into the second call. During the third call, the left strike occurs at 31.33955138 µs, then the right at 62.29296513 µs. The terminal half-clearance is +13.1299 pm. Converting to ordinary binary32 world centres makes the seated surface appear 13.1299 pm inside the jaw.

The two third-call impacts together contribute 55.0997184 µN·s. Including sustained support, the left and right totals are 82.649578 and 55.128973 µN·s. The motor supplies −124.018249 µN·s to the opening coordinate. The damper removes 0.448144 nJ, and the impacts remove 26.893074 nJ. An automatic rule suppressing repeated contact would erase a physical impulse here.

## Method and limits

Each supported interval integrates the spring and damper using a two-stage Gauss method and the combined mass m + M. At closure the normal speed of the new side is twice the inward opening speed. Its plastic impulse is −2mMv/(m + M) and the new opening speed is −(M − m)v/(m + M). The outgoing side unloads. With M greater than m, opening speed is positive immediately afterward. We solve for the next strictly later root under a compressive drive. The code refuses non-progress, uncertain first deadlines, invalid load regimes, and more than eight impacts. Accumulation into static two-sided support needs a separate treatment.

The independent continuous solution uses decimal arithmetic, exponential propagation and direct quadrature. All 4,605 calls and 1,648 impacts agree in count and terminal face. The largest difference in event times is 0.001001 fs, rounded up. No load or internal geometry sign failures were observed. Prefix errors in momentum and travel equivalent impulse are below 7.1 × 10⁻¹² µN·s. Prefix energy errors are below 1.5 × 10⁻¹⁴ µJ. These are comparison errors on the specified model, not estimates of physical accuracy in a real gripper.

## Included tables

[summary.csv](summary.csv)

Assisted by Codex
