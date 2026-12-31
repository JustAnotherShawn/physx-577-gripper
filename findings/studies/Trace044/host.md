# TRACE044 measurements

Assisted by Codex


The observational host uses the checked LOCALSTEP577 build with its intervention switches off. The GPU is the retained ROT V5 module. The reference measurements come from the earlier stock pulse experiment. Use endpoint-check.csv to check them separately. CPU observations are confined to the second simulation call. Silent and light have identical physical inputs, the latter collecting the contact packets in memory. Fine repeats the observation with the stronger brake. The force is applied to the plate, with no jaw motor or gravity. The timestep, solver counts and binary32 inputs are checked for every record.

packet-visits.csv stores individual face visits and packet-calls.csv collects timings, loads and remaining-time moments. Visit numbers begin at 0. Visits 0–63 precede travel. Visits 64–79 have no subsequent travel within this call. Impulses use µN·s. For a discrete history of signed changes in accumulated impulse, the weighted sum of changes ∑ΔJᵢ max(0,1−i/64) also equals the mean of the 64 post-update position-stage accumulators. The reduced forecast was fixed before this observation. It cannot establish behavior inside a GPU kernel.

The included files describe the original experiment and its measured tables. [Offline checks](../../stock/EVIDENCE.md) cover selected rows and analytical bounds. Native build files and full solver traces are outside this release.
