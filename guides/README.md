# PhysX contact guides and interactive replays

Follow a contact from the GPU distance query through face selection, prediction, force, motion and recovery. Everything here can be read offline. The pages use recorded data. Editing a row explores the calculation at the recorded inputs. Repeating the simulation is a separate test.

**Getting started** — [Download the repository](https://github.com/JustAnotherShawn/physx-577-gripper/archive/refs/heads/main.zip), extract it and open `guides/PhysX-577-Trace-Guide.html` in a current desktop browser. Keep the seven HTML files together so their cross-links work. The Markdown editions below can be read directly on GitHub.

| Question | Offline page | Read online |
|---|---|---|
| Which path in the engine produced a contact? | [Solver trace guide](PhysX-577-Trace-Guide.html) | [Solver field guide](../handbook/guides/PhysX-577-Field-Guide.md) |
| How did separation turn into penetration? | [Contact replay](PhysX-577-Contact-Replay.html) | [Frame 135](../handbook/labs/support/launch.md) |
| What did each solver visit do? | [Solver replay](PhysX-577-Solver-Replay.html) | [Impulse and motion](../handbook/docs/reactions.md) |
| When does the solver predict a hit? | [Prediction guide](PhysX-577-Prediction-Guide.html) | [Prediction field guide](../handbook/guides/PhysX-577-Prediction-Field-Guide.md) |
| How does the duration of a call change contact? | [Prediction replay](PhysX-577-Prediction-Replay.html) | [Timing experiments](../handbook/labs/support/timing.md) |
| Which terms fed a GPU contact row? | [Device replay](PhysX-577-Device-Replay.html) | [Trace data and controls](EVIDENCE.md) |
| How can displacement remain after an impulse is withdrawn? | [Recovery and reactions](PhysX-577-Recovery-and-Reactions.html) | [Worked calculations](../handbook/guides/PhysX-577-Recovery-and-Reactions.md) · [Follow-up](../handbook/guides/Recovery-follow-up.md) |

## A route through the evidence

1. Find the 10 mm case at frame 135 in the contact replay. Check the witness separation before reading the clipped minimum. Use [the selector map](PhysX-577-Trace-Guide.html#map/np-selector) to follow the candidate planes.
2. Open [the device rows](PhysX-577-Prediction-Guide.html#device). Separate the original 4 ms closure from the later short restart experiments. Their clocks and saved contact histories differ.
3. In the recovery guide, compare the [motion at each pass](PhysX-577-Recovery-and-Reactions.html#motion/0/20/65/link7) with the [first normal row](PhysX-577-Recovery-and-Reactions.html#row/0/20/1/L0). Follow the [plate energy](PhysX-577-Recovery-and-Reactions.html#plate/0/20), [jaw reaction](PhysX-577-Recovery-and-Reactions.html#jaws/0/20/1/left) and [matched controls](PhysX-577-Recovery-and-Reactions.html#controls).
4. For the later candidate, open [the frame viewer](../geometry/index.html), choose the straight loaded grasp and jump to 250. The [entry-pose reconstruction](../geometry/onset/README.md) shows why the final pose alone can be misleading.

The guides cover earlier measurements and diagnostic builds. The [main report](../README.md) gives the later comparison and current limitations. The [source indexes](indexes/) and [blank worksheet](trace-worksheet.csv) can help trace a new case. See [the companion evidence](EVIDENCE.md) for the solver and prediction index mapping, captured rows and independent calculations.

## Source browser and optional lab inputs

The three source browsers include engine listings checked against [PhysX commit 6dc53585](https://github.com/NVIDIA-Omniverse/PhysX/tree/6dc53585d7db07346f53d0598a5fd3bfdce47d8d). Upstream notices are retained in the pages and [licenses](licenses/). Trace has 2,314 engine files. Prediction and recovery have 2,315 each. Numbering differs between editions.

All seven pages open without the reporter's files. The public source panes reserve the original line positions for lab scenes and drivers derived from the attachment. They retain identifiers and the input digests. To restore the actual text in those panes, obtain the original `physx-10mm-repro.zip` attached to [issue #577](https://github.com/NVIDIA-Omniverse/PhysX/issues/577) and run the following from the repository root with Python 3.11 or later.

```sh
python3 -B guides/restore.py /path/to/physx-10mm-repro.zip ../restored-guides
```

The script checks the input digest and reconstructs 36 lab paths using the recorded edits. Open the seven HTML pages in the new directory. The restored panes show source text and function locations. The derived branch, call and write overlays for those lab files are omitted. Existing pages and the original ZIP are left intact. To create inputs for the native experiments, use [the separate fixture procedure](../geometry/REPRODUCE.md).

Assisted by Codex
