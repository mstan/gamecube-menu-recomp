cmake_minimum_required(VERSION 3.20)
project(GameCubeMenuRecomp VERSION 0.1.0 LANGUAGES CXX)

if(NOT WIN32 OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
  message(FATAL_ERROR "The GameCube Menu launcher requires Windows x64")
endif()

add_executable(gamecube-menu WIN32 src/launcher.cpp)
set_target_properties(gamecube-menu PROPERTIES OUTPUT_NAME "GameCube Menu")
target_compile_features(gamecube-menu PRIVATE cxx_std_17)
target_compile_definitions(gamecube-menu PRIVATE UNICODE _UNICODE WIN32_LEAN_AND_MEAN NOMINMAX)
target_link_libraries(gamecube-menu PRIVATE comdlg32 shell32 ole32)
