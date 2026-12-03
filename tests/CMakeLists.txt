# SPDX-License-Identifier: MIT
# Component contracts use the engine's pinned CPU/runtime as their oracle.
# No original IPL, compiled title, launcher or private build pipeline is used.
set(GCN_MENU_CORE_SOURCE_DIR "${GCNLLR_ENGINE_SOURCE_DIR}/third_party/lle/runtime" CACHE PATH "Pinned shared machine core")
set(GC_WII_POWERPC_CORE_DIR "${GCNLLR_ENGINE_SOURCE_DIR}/third_party/lle/recompiler" CACHE PATH "Pinned shared PowerPC core")
set(GCN_USE_CCACHE OFF CACHE BOOL "Use ccache")
set(GCN_VULKAN OFF CACHE BOOL "Build reference Vulkan renderer")
add_subdirectory("${GCN_MENU_CORE_SOURCE_DIR}" shared-machine EXCLUDE_FROM_ALL)

add_library(gcn_menu_ipl_contract_providers STATIC EXCLUDE_FROM_ALL
  ../src/cpu/ipl_wait.c ../src/cpu/ipl_math.c ../src/cpu/ipl_gx.c ../src/cpu/ipl_font.c
  "${GCNLLR_ENGINE_SOURCE_DIR}/src/cpu/fifo_submit.c")
target_link_libraries(gcn_menu_ipl_contract_providers PUBLIC gcn_runtime_core)
target_include_directories(gcn_menu_ipl_contract_providers PRIVATE "${GCNLLR_ENGINE_SOURCE_DIR}/include")
target_compile_features(gcn_menu_ipl_contract_providers PRIVATE c_std_11)
if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(gcn_menu_ipl_contract_providers PRIVATE -ffp-contract=off)
endif()
foreach(provider IN ITEMS wait math gx font)
  add_executable(test_ipl_${provider} EXCLUDE_FROM_ALL test_ipl_${provider}.c)
  target_link_libraries(test_ipl_${provider} PRIVATE gcn_menu_ipl_contract_providers)
  if(provider STREQUAL "math")
    set(contract matrix)
  else()
    set(contract "${provider}")
  endif()
  add_test(NAME native_ipl_${contract}_contract COMMAND test_ipl_${provider})
endforeach()
add_executable(test_native_gx_staged EXCLUDE_FROM_ALL test_native_gx_staged.c)
target_compile_features(test_native_gx_staged PRIVATE c_std_11)
add_test(NAME native_ipl_staged_gx_contract COMMAND test_native_gx_staged)
add_custom_target(menu-contracts DEPENDS test_ipl_wait test_ipl_math test_ipl_gx test_ipl_font test_native_gx_staged)
