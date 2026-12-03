# Source attribution

The IPL service bodies and their development checks were moved from
[gcnllr](https://github.com/mstan/gcnllr). Their existing file headers and
licenses remain in force. Original MIT providers remain MIT; adapters marked
GPL-3.0-or-later retain that license. The engine and its imported dependencies
retain their own notices and source requirements. The root MIT license does
not relicense those components.

No IPL bytes, original assets, generated guest code or native saves are stored
in this repository. Runtime and release mechanisms are supplied by the pinned
engine rather than copied here.

## Moved provider provenance

`hooks/firmware_native_gx.py` (GPL-3.0-or-later) adapts BlueWake revision
`99ac007bd73477aa617f237c695cc27759135d9f` and its
`native_gx_gen.py`, `native_gx_run.h`, `native_replay.h` and `inline_fp.h`.
Its build-time `native-gx` firmware provider uses verified BIOS function
ranges and the BIOS chunk layout, without importing Wind Waker addresses.
It compiles whole functions onto local registers and batches their FIFO
bytes, retaining observed RAM access, undo on conservative rejection and
the original AOT implementation. Private generated files preserve GPL
provenance and stay outside the checkout. Input and output identities are
included in the build receipt. This candidate requires native contract and
real BIOS validation; generation alone establishes no correctness or speed.

`src/cpu/ipl_math.c` adapts the portable 3x4 matrix operations in
`GXRuntime/graphics/aurora/lib/dolphin/mtx/mtx.c` at RecompCore revision
`338a3dbcdd384142f0fe40db44e0cd1d1b0c61e4`.
Aurora is MIT, Copyright (c) 2022 Luke Street; its retained LICENSE
applies to this arithmetic adaptation. Firmware binding hashes, guest ABI
guards and service integration are new code. No firmware body is embedded.

`src/cpu/ipl_gx.c` adapts the TEV order field packing in the same Aurora
revision's `lib/dolphin/gx/GXTev.cpp` (`GXSetTevOrder`), under the same MIT
license and Luke Street copyright. It adds original guest ABI validation,
live firmware binding and actual memory/gather-pipe effects.

`src/firmware_services/texture_sampler.c` adapts sampler field computation from
pinned Aurora `GXTexture.cpp` (`GXInitTexObjLOD`), copyright (c)2022 Luke Street,
MIT. It retains that attribution; Aurora's MIT license is preserved with the
dependency. The surrounding firmware code-identity, guest ABI, ownership and
timing adapters are original gcnllr code. It does not import a title's addresses
or data. Original native instruction bodies remain a build-time alternative.
