# PhysX #577 · What belongs in the fix

Assisted by Codex

**The primary patch should correct face selection on separated convex surfaces.** The original contact generator selected a back face on a plate that was still clear. A separate setting update, a new solver, or a different scene thickness is unnecessary to demonstrate the correction. V5 remains an experimental comparison. It changed other contacts in ways that need to be resolved before recommending it.

| Test | What the recorded runs show | Disposition |
|---|---|---|
| Original 10 mm plate | Stock travelled 1,870.41759 mm. V5 travelled 0.00088 mm. The 9.99 and 10.01 mm controls retained identical recorded states and contacts. | Preserve the correction and both controls. |
| 9.999999 mm plate | On 0.6.4 stock the bad report appeared at frame 140, after five initially positive readings. Peak movement was 109.90439 mm against 0.00088 mm with V5. | Require the delayed case as well as the first contact. |
| Moving corner, +0.1 mm offset | Stock and V5 both respond on step 118 at 250 µs. Peak geometric overlap at 60 ms increases from 1.662 to 3.537 µm. Over 125 ms the peaks are 7.497 and 7.730 µm. | Stock exhibits drift. The additional overlap with V5 remains a regression to address. |
| Plate already intersecting the jaws at −1° yaw | Both runs start with zero motion and about 0.389 mm of overlap, without motor effort or gravity. Peak kinetic energy rises from 8.381 J on stock to 9.524 J with V5. | Keep the original recovery issue separate. Reject the extra energy caused by the candidate. Test both signs. |
| Runtime correction speed change | Stock GPU can keep the previous limit. Updating the host-side state propagation corrected both tested directions. | Separate patch and standalone test. A fixed setting cannot explain the initial wrong face. |
| Braking during a real strike | Stock CPU and RTX return a zero pulse impulse despite jaw travel. A controlled CPU trace shows positive pushes withdrawn after they changed the poses. | Separate solver report with finite-force cases and possible repair directions. |

The [twenty recovery comparisons](recovery.csv) use matched starting states and 500 steps per run. They include deliberately inconsistent poses. Lower peak energy alone cannot establish physical correctness. Check both short and long windows, loaded grasp, angular motion, overlap and release. A general fix would require repeating these comparisons against stock. Pre-existing behavior left unchanged belongs in the accompanying findings.
