# PLANAR046 loaded grasps

Assisted by Codex

These five 10 mm grasps start level or tilted by ±0.25° about world Y or Z. The plate receives +0.10 N along world Z for 50 steps of 4 ms while held, then the same pulse again after the jaws open. The two pulses probe support and free response separately.

## Run offline

Use Python 3.10 or newer and the standard library. Run from this folder. No GPU or PhysX installation is required.

```sh
python3 -B test.py
python3 -B check.py
python3 -B check.py PATH_TO_NEW_LOGS --csv review.csv
python3 -B check.py PATH_TO_NEW_LOGS --gpu-sha256 HASH --csv verified.csv
```

Use the regression folder only. Supply a new CSV filename. Omitting `--csv` prints the summary without writing results. Each case appears once per arm as `CASE-1.log` or `CASE.log`. The search includes subfolders and treats `stock/` as the optional paired control. A separate folder can be selected with `--stock PATH`. For a time-limited return, `--partial` permits a subset of complete 500-step cases. If included, stock must cover the same cases. Failed or missing cases need separate reporting.

For a checked comparison, supply the independently verified candidate GPU module SHA-256 as HASH. Each log then needs an adjacent `loaded-modules.csv` with the exact scene, permitted executable, observed module, GPU settings and successful process. The alternate host requires paired stock with the same executable and pristine module. Without a hash, available records undergo internal checks and show `record_only`. Bare numerical logs show `unverified`. Independently verify the source, build, command, loaded-module evidence and return manifests before drawing a causal conclusion.

Each run replays ten archived controls and checks 38 archived analysis fields per record. `controls.csv` holds their extended measurements. `fixtures/` contains their original filtered logs, selected metadata, five input rows, target hashes and expected values. It contains no new PLANAR046 results. The three archived Python helpers are unchanged. The fixture manifest and helper digests are pinned in `check.py`. Both archived hosts have the same recorded regression source, SHA-256 `44054da631224a4697be323f37c36eb15fb45f0dccf10b8cedad90179020c12d`. Executable hashes differ. New comparisons must preserve the matched-host rule above.

## What the controls show

| Start | Stock first deep frame | Stock reported µm | Stock entry gap µm | V5 pre-load ° | V5 loaded ° | V5 peak COM travel µm | V5 support % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Level | 135 | −10991.43 | +991.418 | 0.00001 | 0.00001 | 0.17 | 99.977 |
| Y −0.25° | 140 | −11023.26 | −2.249 | 0.01308 | 0.00053 | 50.27 | 99.972 |
| Y +0.25° | 140 | −11022.41 | −1.846 | 0.01262 | 0.00051 | 46.66 | 99.978 |
| Z −0.25° | 137 | −10877.95 | +633.469 | 0.00033 | 0.00033 | 2.37 | 99.966 |
| Z +0.25° | 137 | −10877.95 | +633.469 | 0.00044 | 0.00044 | 1.50 | 99.935 |

Stock's two Y starts already have micrometre-scale overlap when the first deep report occurs. Suppressing every contact on that frame could discard actual support. The level and Z starts still have positive gaps. V5 has no report below −5 mm and both normal directions are reported throughout each held pulse. On each Y start one jaw is more than 0.05 µm clear at 22 of 50 sampled endpoints. Both jaws never clear that threshold together on V5. This is consistent with small rocking. The near-level final angle alone misses the transient.

## Reading the measurements

- `deep#` gives the first reported separation below −5 mm. It is an archive diagnostic threshold. Compare `deep_report_um` with `deep_entry_min_gap_um`, the smaller signed box gap across the two jaws at entry to that frame. The five stock examples all have binary32 entry poses. Negative values represent overlap. Positive values are clearance lower bounds from separating axes.
- `preDeg` and `loadDeg` give the shortest rotation from the level pose after steps 249 and 299. Signed X, Y and Z fields are world rotation-vector components at steps 0, 249, 299, 309 and 499. Large rotations can wrap at 180°. `peak_load_deg` and `peak_load_spin_rad_s` cover every loaded endpoint. Opening begins at 310.
- `COM um` uses the cooked mass-centre offset transformed by the sampled actor pose. It measures peak travel from 249 during steps 250–299. The original `load_peak_mm` tracks the actor origin, about 7 mm from its mass centre.
- `both` counts frames with reported normals in both X directions. Normal counts and summed impulse magnitudes cannot establish how much load either jaw carried. The gap fields use the cooked boxes, printed plate poses and joint positions. Jaw X equals negative joint coordinate, with Y, Z and rotation fixed at startup values. The script checks this reconstruction against binary32 poses at 99–141. Later gaps are estimates from rounded endpoints. The 50 nm screen separates visible clearance from rounding noise in these examples. Endpoint clearance alone cannot establish whether contact was active during a step.
- The intended impulse J is +0.020 N·s. `support_pct` is 100 × (1 − m Δv_z / J) using velocities at 249 and 299. `other_load_Jz_uNs` gives m Δv_z − J. This measures net opposition including numerical effects. Dynamic rebounds can exceed 100%. The stock +Y case reaches 154.43% while its centre moves 10.79 mm. Always inspect drift and tilt alongside this ratio.
- `free dvz` is in mm/s, comparing steps 439 and 489. Free response should be close to +16.12903 mm/s for this mass. Check `free_frames` and `free_residual_uNs` for contact reports and unaccounted momentum. All ten controls have zero post-439 reports.
- Equality columns compare the ordered STATE, LOAD and CONTACT text streams after newline normalization. CONTACT covers only the 13-step window starting at first contact. Initial BITS words and the setup must match the corresponding archived case. Partial-history matches cannot establish equivalence for other loads or hardware.

For a Python caller use `check.evaluate(root, stock=None, partial=False, gpu=None)`. The returned rows include the archived controls, any fresh paired control, candidate measurements and differences from V5. `test.py` exercises the CLI on both archived arms and checks rejection of missing records, wrong GPU hashes, unmatched or mismatched hosts, reversed tilt signs and changed initial states.
