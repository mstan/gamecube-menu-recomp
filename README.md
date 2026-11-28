# GameCube Menu Recomp

GameCube Menu Recomp runs the original GameCube system menu with host-native HLE. This repository owns the Windows launcher, product configuration and releases. The pinned [gcnllr](https://github.com/mstan/gcnllr) submodule provides the shared GameCube runtime.

Preparation utilities are pinned separately in `gcnllr-tools`; initialize them
with `git submodule update --init gcnllr-tools`. They share disc, artifact,
request and dependency guards while the `gcnllr` runtime pin stays independent.

## Windows x64 preview

The runtime requires the x64 Microsoft Visual C++ Redistributable.

1. Extract the ZIP from [Releases](https://github.com/mstan/gamecube-menu-recomp/releases).
2. Open **GameCube Menu.exe** and select your original 2 MiB IPL image and the matching BIOS CPU module built locally with the instructions below.
3. Select **Open GameCube Menu**. Use a controller to navigate the stock menu.

The launcher keeps paths, SRAM, runtime logs and the graphics cache under `%LOCALAPPDATA%\GameCube Menu Recomp`. To use an existing raw memory card, place a copy of it in that folder as `MemoryCardA.raw` or `MemoryCardB.raw` before launching.

The preview accepts the IPL with SHA-256 `d32721f136943f8d8a5e6e38de6e9cc216492d4e21dee111176b8f13c9d85866`. Firmware provisioning currently requires a verified complete generation as described in the [gcnllr firmware pipeline](gcnllr/docs/BIOS-NATIVE-PIPELINE.md). The launcher takes the module built from that private generation. Releases contain the launcher, host runtime and libraries. Keep the original IPL, generated code and BIOS module in your local work directory.

## Build and package

Use Windows x64 with Python 3.10 or later, Visual Studio C++ with Clang, CMake, Ninja, and access to the pinned Git submodules. Build with the original complete `native/generated` directory, before any caller-service or block preparation.

```powershell
git submodule update --init --recursive
python -B tools/build.py --work-root G:/Temp/GameCubeMenuBuild --firmware-native G:/PrivateIPLBuild/native/generated
python -B tools/package.py --work-root G:/Temp/GameCubeMenuBuild --out G:/Temp/GameCube-Menu-Windows-x64-HLE.zip
```

The BIOS module is `bios-module/gcnllr-bios-cpu.dll` under the work root. The build wrapper also accepts `--target firmware` to build the module for an existing release. The firmware builder requires fresh module output directories for each build.

The launcher source is MIT licensed. Runtime components retain their respective licenses and notices, including GPL-covered components. The runtime source is the pinned engine and its dependencies. Release archives include their notices and exact revisions in `build.json`.
