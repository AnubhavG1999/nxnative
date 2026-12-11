# FFR v65536: where the picture size comes from (capstone, 2026-12-10)

Offsets are `main` image offsets of build 84e182f72ee1da4f477804bd05b54c15 (original ExeFS `main`, relocations applied).

- **Window size globals** `0x77c61a8` (width) / `0x77c61b0` (height), u64 in bss, read through GOT `0x7768de0` / `0x7768de8`.
  - Defaults in startup (nninitStartup area): `main+0x13408 mov w8,#0x500` → `str x8,[x9,#0x1a8]`; `main+0x13414 mov w8,#0x2d0` → `str x8,[x9,#0x1b0]` (1280x720).
  - Overridden from the command line: `strncmp(arg,"-ResX=",6)` / `atoi` → `main+0x13568`; `strncmp(arg,"-ResY=",6)` / `atoi` → `main+0x13594` (strings `main+0x6492794` "-ResX=", `main+0x649278d` "-ResY=").
  - Readers: the Switch application's display metrics (`main+0x51e968`, `main+0x51f040`, `main+0x523e90`, `main+0x5250f8`; they also read the docked flag byte `0x7c91614`).
- **Docked flag** `0x7c91614` = (nn::oe::GetOperationMode() == 1), written at `main+0x51dc94` and `main+0x51ee58`.
- **Game-side resolution switch** `main+0x417735c(this, bool docked)`: `GEngine->GetGameUserSettings()` (`main+0x33a7438`), then `SetScreenResolution` (`main+0x2bf5938`, stores `+0x88/+0x8c`) with 1920x1080 docked / 1280x720 handheld (`main+0x4177380..0x4177398`, `movk #0x438,lsl32` at `+0x4177390`, `movk #0x2d0,lsl32` at `+0x417738c`), then vtable `+0x2b8`. No direct caller or adrp of it (called through a vtable/delegate).
- **Engine path** `main+0x2b9b864..0x2b9b8cc`: a size from a vtable `+0x30` call, stored into a global (GOT `0x776b768`), `main+0x33c3e1c(w,h,2)` (likely FSystemResolution::RequestResolutionChange), then SetScreenResolution and vtable `+0x2d0`.
- Other 1920x1080 pair constants: `main+0x14be744`, `main+0x32622fc`, `main+0x32b2968` (object defaults), `main+0x42d30c8` (default of a resolution table lookup, tables `0x64bd858`/`0x64bd978`, used by `main+0x4279ef8` nearest-match loop).
- **No frame-step state page** for this build (no FRAME_STEP entry), so a STUBS entry gets `ctx.state == 0` and cannot read DM_SCREEN_ASPECT's +0x48 today.
- Not done: the `bConstrainAspectRatio` SetBit offset and its `ldrb/tbz` users.

## Movie edge cases at 1.43 (Mac, 2026-12-11, runs in ffr-experiment)
- Skipping a movie means holding Minus (the prompt's Minus icon has a hold ring; a tap does nothing). Holding it during the opening movie jumps to the Move/Sprint tutorial. The 3D field is back by the next shot, full height, 0 dark rows (mv9, with the safety net; mv9n without it gives identical frames). So the native RemoveMovieScreen path runs on a skip.
- Plus during a movie opens the System Menu over the playing movie. Load → a save → "Load game?" (defaults to No) → Yes reaches the field at full height, with and without the safety net (mv10c / mv10n, correlation 0.990).
- So a2ea8bf (world rendering back on at UWorld::BeginPlay) was not needed on either reachable path; it stays as insurance for paths not seen (a later movie dropped by level travel without RemoveMovieScreen).
