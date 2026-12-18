# GameCube Menu

[**Download GameCube Menu for Windows x64**](https://github.com/mstan/gamecube-menu-recomp/releases/download/v0.1.1/GameCube-Menu-Windows-x64-HLE.zip) · [Explore gcnllr](https://github.com/mstan/gcnllr)

Extract the ZIP and open **GameCube Menu.exe**. You’ll need your own GameCube IPL.

<img src="docs/preview/main.jpg" width="49%" alt="GameCube Menu"> <img src="docs/preview/memory-card.jpg" width="49%" alt="Memory Card screen">

The original GameCube menu, using gcnllr's shared launcher and native runtime.
Choose your original 2 MiB IPL in the launcher, then Play. The supported IPL
has SHA-256 `d32721f136943f8d8a5e6e38de6e9cc216492d4e21dee111176b8f13c9d85866`.
No disc or other firmware files are needed. Native memory-card saves and
settings stay in the player's profile.

The title supplies its identity and IPL acceleration hooks. gcnllr owns the
launcher, original-firmware derivation, runtime, build and packaging. The
engine's explicit LLE alternatives remain available to developers.

`title.json` `build.selections` declares the menu's native recipe:
- the BIOS CPU module, with its local SDK/GX services and behaviour blocks;
- native memory spans and visible memory epochs;
- the native memory service stack;
- GPU-owned copies in single frame packets;
- one-copy GX and persistent geometry.

To build the module, gcnllr first captures a headless reset boot of your own
IPL on the reference machine. That capture also needs `dsp_rom.bin` and
`dsp_coef.bin` beside `ipl.bin`. gcnllr then compiles the complete firmware
generation. The build fails if any selection is not honoured. Nothing derived
from the IPL is committed.

Developers clone recursively and use the engine entry:

```sh
python gcnllr/tools/title.py --title title.json build --bios ORIGINAL_IPL --work-root BUILD --quality release
python gcnllr/tools/title.py --title title.json package --work-root BUILD --output PACKAGE
```

Windows source builds need Python 3.10+, CMake, Ninja, a supported C/C++
toolchain and network access to the pinned public source dependencies and
application-local Python runtime. Players install no development tools.
Player packaging currently supports Windows x64; other platform bundles have
not been qualified. Packaging only accepts clean default-branch source and
Release player builds.

`hooks/` and `src/` contain this IPL's provider bodies; `qa/`, `tests/` and
`docs/BIOS*.md` retain its development checks and history. They are not a
second player launcher or build pipeline. For developer checks, put
`gcnllr/tools`, `hooks` and `qa` on the process-local Python import path.

The four IPL provider contracts and the staged-GX contract have an explicit
component-only target, without an original IPL or player build:

```sh
cmake -S . -B BUILD/contracts -DGCN_MENU_CONTRACTS_ONLY=ON
cmake --build BUILD/contracts --target menu-contracts
ctest --test-dir BUILD/contracts -R '^native_ipl_.*_contract$' --output-on-failure
```

The deferred SDK attachment check is `tests/test_sdk_attachment.py`; set
`GCN_MENU_TEST_GXRUNTIME` to the pinned developer CPU source before running it.

---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
