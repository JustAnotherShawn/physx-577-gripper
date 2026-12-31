# Link the supplied standalone host against the checked static CPU SDK targets only.
add_executable(limit_probe "${CMAKE_CURRENT_LIST_DIR}/in/limit_probe.cpp")
target_compile_features(limit_probe PRIVATE cxx_std_17)
target_compile_definitions(limit_probe PRIVATE PX_PHYSX_STATIC_LIB PX_CHECKED=1 PX_SUPPORT_PVD=1 PX_SUPPORT_OMNI_PVD=1 NDEBUG _CRT_SECURE_NO_WARNINGS)
target_include_directories(limit_probe PRIVATE "${PHYSX_ROOT_DIR}/include")
target_link_libraries(limit_probe PRIVATE PhysX PhysXExtensions PhysXCommon PhysXFoundation PhysXPvdSDK PhysXCooking)
set_target_properties(limit_probe PROPERTIES RUNTIME_OUTPUT_DIRECTORY "${CMAKE_CURRENT_LIST_DIR}/out")
