# PhysX GPU update for max depenetration velocity

[Standalone patch](PhysX-GPU-depenetration-update.patch) for NVIDIA PhysX commit `6dc53585d7db07346f53d0598a5fd3bfdce47d8d` (ovphysx 0.6.4). Apply from the directory containing `physx/` with `git apply /path/to/PhysX-GPU-depenetration-update.patch`. The patch is independent of all contact geometry and trace modifications.

The old inline setter stored the negative speed limit in the CPU body. When a simulated body already exists, the new setter also requests the same GPU update as the adjacent maximum contact impulse setter. It keeps the existing sign, validation, and handling of detached bodies. CPU builds retain the value store. The new internal method is out of line. Rebuild the host PhysX library and the two callers that previously inlined the setter. Replacing the GPU library alone leaves the original CPU call sites in use.

## Verify from this directory

With Python 3, Git and Clang installed, run the following against an unmodified source checkout.

```sh
python3 -B verify.py /path/to/PhysX-0.6.4
```

The script uses a temporary copy of the header and source trees, with LF normalization of the two patch targets. It checks the patch and the original and patched file hashes. It then compiles the affected source and the dynamic body and articulation link callers, inspects the generated LLVM IR, and reverses the patch. It selects both CPU and GPU notification branches explicitly with a temporary preprocessing header. The expected four PASS lines are in [the host check log](check.log). Apple Clang 21 on ARM64 produced these results. The checks cover host object compilation and the call path. They do not execute CUDA or link a Windows SDK.

Assisted by Codex
