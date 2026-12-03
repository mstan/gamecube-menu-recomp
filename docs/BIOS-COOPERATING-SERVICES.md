# IPL provider observations

The earlier near60-Hz BIOS path used the maintained `src/cpu/ipl_math.c`,
`ipl_gx.c` and `ipl_font.c` providers. The current firmware-native route does
not call them; enabling the title module's SDK providers does not cover BIOS
code. Several recovered entries lie in the sampled firmware hot areas.
This is a source finding; its throughput contribution still needs measurement.

`tools/firmware_services.py` prepares those algorithms against the current CPU
ABI, with sized resident-memory observations, owner write callbacks and FIFO
byte submission. The bridge admits a whole operation only when it fits the
remaining CPU/device window. Font layout has a read-only variable-cost planner.
Live code identities and original input guards remain, with native-body
fallback for rejected calls. Only uncharged translated block entries receive
hooks, avoiding duplicate instruction charges. All17 eligible entries are
present in the current firmware generation.

The maintained ROM-free math/GX/font caller checks now execute the adapted
providers against the current CPU ABI. These and hook-position checks pass.
Private candidate307 compiles six changed chunks against the original native
archive, retaining the current graphics/audio composition. It is isolated from
the healthy305 build's source closure. It has not yet passed a real BIOS route
or established performance/audio improvement. Normal build selection and
provider comparisons remain required before promotion.

A quick dispatch-only subset308 uses the existing original firmware archive,
so it does not wait for the six hooked chunks. Actual route309 executes9.44M
SDK-provider calls and reaches the menu at600 and Memory Card at1100, with
zero CPU/DSP interpreter execution or native misses and an unchanged source
card. Its6.032-second paced interval still fails at27.02 VI Hz and258 underrun
requests. This does not qualify a gain. Profile310 of that subset still shows
broad native firmware cost and11.5% wait samples. Source inspection also finds
the principal BIOS idle loop already fast-forwards stable-RAM polling within
its native window; an additional blind polling bypass is not justified.
Full source-hook coverage and normal integration are still pending. Keep the
negative subset evidence separate from the unmeasured full-group candidate.

Follow-up312/315 completes source hooks and measures38.65/37.90 VI Hz versus
original control314 at30.42. All still underrun; normal-speed qualification is
open. Build-selected SDK wiring, source-manifest integrity and adapted native
caller checks pass in the isolated source checkout. Private317 then shares the
existing fixed CPU/MEM1 module with six optimized firmware chunks, reaching
44.05 VI Hz with240 underrun requests in6 seconds. It passes actual reset/BS1,
menu/card control and clean native counters. Complete318 is building the same
pipeline across firmware and adding its native owner-boundary loop. Code/data
initialization remains the real boot sequence, with physical24-MiB memory and
retail apploader precedence; no donor title startup runs during BIOS checks.
The original native bodies and caller rejection path remain available. This
is a substantial native CPU adoption, not a polling bypass or a speed pass.
