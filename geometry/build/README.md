# PLANAR046 checked GPU module

The candidate was built from the clean 0.6.4 PhysX archive at the pinned commit. The only physics change is planar046.patch in cudaGJKEPA.cu. The same SM86 CMake configuration change as the original stock build is preserved in build-config.diff. No solver or integration source was changed. All 2,171 archive members were verified before and after patching.

The original stock library is identified by its retained SDK and standalone hashes in [build.json](../build.json). Both the 622 configured compilation commands and the 145 PhysXGpu target commands were compared to the retained stock build plan. Only the build prefix and whitespace were normalized. All 61 CUDA units use the same checked settings, SM86 target, static definitions, floating point options and runtime. The source manifest contains the ordered patch check and file digests.

The configure example uses a placeholder for the local CUDA toolkit directory. The fresh narrowphase object appears byte for byte in the static library and the DLL link map references it through initNarrowphaseKernels6. All twelve exports match the retained stock module. The freshly built DLL was copied unchanged as PhysXGpu_64.dll. The loaded identity is recorded separately per host. No binaries are included here.
