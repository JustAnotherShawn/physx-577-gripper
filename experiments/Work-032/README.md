# 032 · Removing an inherited overlap under load

[Experiment index](../README.md) · Historical simulation notes · Work-032

**A boundary correction and a contact force over time have different energy accounts.** The projection arithmetic in 032 checks out. The reaction estimates use the initial motor force throughout. With the stated continuous drive, even an arbitrarily shaped compressive reaction cannot reach the same positions and velocities as the projected solution.

## Boundary correction

Set B = m + M, α = M/B and μ = mM/B. Holding the mass-weighted centre fixed gives Δq = αδ = +1.596553 nm and Δx = −0.266092 nm. The projection leaves velocities and momentum unchanged. The spring energy jumps by k(q₀ + Δq/2)Δq = 3.193110 nJ. This restores the correct spring energy only if the assumed position split is true. An error entirely in the plate requires zero spring correction. An error entirely in the jaw requires 3.725295 nJ. A closing impact needs its own impulse and loss.

For the seated reference retaining q₀, the load declines from 1.796573 to 1.772545 N. Its integral is 111.533309 µN·s. Multiplying the initial value by H gives 112.285843 µN·s, an overestimate. The projection adds 0.000000547 N to the initial load. The damping loss falls slightly from 5.296589694 to 5.296589176 nJ. Projection plus subsequent motion must carry the spring jump explicitly in the preceding error budget.

## Continuous recovery

With N ≥ 0, m q″ = F + N and M x″ = −N. For the relative coordinate g = q − R − x, N = −αF + μg″. At the sustained load −αF, zero relative speed preserves the overlap. To open monotonically under this closing drive, returning to zero relative speed, the contact must supply positive work ∫N dg = −α∫F dg. A perfectly rigid contact has no spring reserve for this work.

| Route | End gap nm | Relative exit µm/s | Normal impulse µN·s | Contact work nJ | Damping nJ |
|---|---:|---:|---:|---:|---:|
| Mass-weighted projection then seated motion | 0 | 0 | 111.533343 | 0 | 5.296589 |
| Hold initial load ±0.086648 N in the two halves | +0.265343 | +13.828898 | 112.285843 | 3.805366 | 5.595616 |
| Triangular relative speed | 0 | 0 | 111.642069 | 3.328268 | 5.560880 |
| Fit two constant loads for zero gap and relative speed | 0 | 0 | 111.642067 | 3.328395 | 5.561078 |

For the triangle, g″ = ±4δ/H² and B q″ = F + M g″. The 59.605 µm/s peak and ±0.086648 N correction about the instantaneous load agree with 032. The fitted loads are 1.880952 and 1.691594 N. In contrast, the fixed initial force estimate gives N₀δ = 3.346379 nJ. The triangular path ends 0.010714 nm behind the projection and 0.341906 µm/s slower. Its extra damping is 0.264291 nJ. The exact work also accounts for lower terminal spring and kinetic energy.

## Why no compressive profile can match the projected endpoint

Let p denote the projected jaw trajectory. Equal terminal momenta require equal integrated drive. If the jaw positions also finish equal, integrating the spring and damper forces requires mean(p − q) = CΔq/(kH) = **5108.97 nm**. Yet p rises only to q₀ + 65.612 nm. A free jaw starting from q₀ first rises and then falls to q₀ + 0.132 nm. Every positive normal impulse increases jaw position relative to that trajectory because the displacement response of the overdamped jaw is positive at every positive lag. Thus p − q is at most **65.612 nm**, even without assuming monotone gap repair.

## Force limits for these mathematical paths

The frozen-force estimates 38.62 and 77.24 nm change to 38.0937 nm for the prescribed triangular speed and 78.6184 nm for an initial impulse followed by free motion. The first limit sets the last load to zero. The second is an upper bound for nonnegative reactions returning to zero relative speed. A unit impulse with time t remaining contributes A(t) = h(t)/m + t/M to final gap and A′(t) to final relative speed, where h solves the free jaw equation from zero displacement and unit speed. On this interval h′ stays positive and decreases, so A/A′ increases. For a fixed terminal speed correction the largest travel comes from placing the entire 116.114 µN·s impulse at the start. These force limits do not make either path a lawful rigid-contact energy source.

## Included tables

[cases.csv](cases.csv)

Assisted by Codex
