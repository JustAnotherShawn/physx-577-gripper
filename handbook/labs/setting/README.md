# Does changing the recovery limit reach the GPU?

This separate two-box experiment keeps the GPU library fixed. The [32 measurements](response/setter.csv) compare CPU and GPU dynamics across eight modes and two host builds. `control` uses the baseline host. `fixed` is an experimental host that requests a GPU body update after the setter stores the signed limit.

For GPU control mode 1, the getter reports 0.1 m/s but the observed recovery is 8.997712 mm, matching the 3 m/s response. In mode 5 the getter reports 3 m/s and recovery is 0.394922 mm, matching the 0.1 m/s response. Both directions follow the requested limit on CPU and with the modified host. Compare displacement here with the absolute coordinates in the [prediction guide](../../guides/PhysX-577-Prediction-Field-Guide.md).

This isolates an update path in the tested setup. It cannot explain the sign change during gripper face selection.

Assisted by Codex
