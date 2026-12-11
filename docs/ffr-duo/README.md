# FINAL FANTASY RESONANCE on the iPhone Duo inner screen (1.43:1, no black bars)

**Status: experiment.** It works on the Mac in headless test runs. It has **not** been run on an iPhone yet.

This branch (`ffr-duo`) changes nxnative so that FINAL FANTASY RESONANCE renders a picture shaped like the iPhone Duo's unfolded inner screen: 1920x1344 (1.43:1) when docked. It replaces the 16:9 picture that had black bars above and below.

- **The 3D view** keeps the 16:9 horizontal framing and shows more above and below.
- **The HUD and menus** sit at the real screen edges.
- **Movies** stay 16:9 in a centred band with black strips above and below.

Everything is gated. Without `DM_SCREEN_ASPECT` the game runs its own code at every patched site.

Who this is for: someone who already builds nxnative games for their iPhone, owns the game, and has an iPhone Duo (or wants to read how the patch works).

- How it works (for reverse engineers): [HOW_IT_WORKS.md](HOW_IT_WORKS.md)
- How it was found, round by round: [JOURNEY.md](JOURNEY.md)
- Every check, with its evidence and the unverified list: [VERIFICATION.md](VERIFICATION.md)
- The scripts used for testing: [tools/README.md](tools/README.md)

Evidence tags used in these docs:
- **VERIFIED** means seen in a run log, a screenshot or a disassembly. The file is named.
- **GUESS** means inferred and not checked.

The run logs and full-size screenshots named in these docs (`t143_*.png`, `u143.log`, …) are in the author's experiment folder. They are not in this repository; only the small JPEGs under [screens/](screens/) are.

## What you see

| 16:9 (before) | 1.43, this branch |
|---|---|
| ![title 16:9](screens/title_16x9.jpg) | ![title 1.43](screens/title_143.jpg) |

| Opening movie at 1.43: 16:9 band, black strips | Tutorial at 1.43 |
|---|---|
| ![movie](screens/movie_band_143.jpg) | ![tutorial](screens/tutorial_143.jpg) |

| Battle HUD at 1.43 | Portrait dialogue at 1.43 |
|---|---|
| ![battle](screens/battle_hud_143.jpg) | ![dialogue](screens/dialogue_portrait_143.jpg) |

All six are Mac headless screenshots (`DM_NVN_SHOT`), downscaled to 1000 px wide. They come from runs `g16x9` (frame 1400), `u143` (frames 1400, 2300, 9800 and 12480) and `pd143` (frame 3400). VERIFIED.

## Requirements

- **Your own legitimate copy of the game:** FINAL FANTASY RESONANCE (`0100606026F12000`), the base game plus **update 1.0.1 (v65536)**. The patch keys on that exact `main` build (`84e182f72ee1da4f477804bd05b54c15`). Any other version gets no screen-shape stubs and stays 16:9.
  - `STUBS` are keyed by build ID (`dm/tools/patch_nso.py`, its table header), so another build gets none. VERIFIED in code.
- **Your own `prod.keys`**, dumped from your own console.
- **A Mac with Apple silicon and Xcode 27.2,** with the iOS platform and the Metal toolchain. See the upstream [README](../../README.md#build-from-the-command-line) for the tools (Homebrew packages, Python 3.12+ with `capstone`, `lz4` and the rest).
- **An iOS developer setup:**
  - an Apple developer account in Xcode;
  - Developer Mode on the phone;
  - a team that can provision the Increased Memory Limit entitlement;
  - `afcclient` (libimobiledevice) for the RomFS push. Optional, but much faster.
- **Disk:** about 9 GB for the RomFS image, 6.6 GB for the iOS shader library, plus the usual build space. The first iOS shader build compiles 73,496 shaders; it took about 1 h 50 min on a busy M-series Mac (VERIFIED, round 7B).

## Quickstart

All commands run from this worktree (the `ffr-duo` branch), not from an upstream checkout, so the branch's `patches.py`, `game.tsv` and host change are used.

### 1. Build the Xcode project for iOS

```sh
cd nxnative                      # this repository, branch ffr-duo
git checkout ffr-duo
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer   # or: sudo xcode-select -s /Applications/Xcode.app
python3 scripts/build_ipa_from_nsp.py "path/to/FFR folder" -k path/to/prod.keys \
    --romfs separate --prepare-xcode --bundle-id com.<you>.ffr
open "path/to/NxNative.xcworkspace"      # the workspace the script prints, beside the game folder
```

- `path/to/FFR folder` holds the base game and the v65536 update (`.nsp` / `.xci` / `.nsz` / `.xcz`).
- `--romfs separate` keeps the 9 GB of game files out of the app. They are pushed once (step 2).
- `--prepare-xcode` stops after generating the Xcode project. In Xcode:
  1. Select your team under **Signing & Capabilities** of the **DmIOS** target.
  2. Select the scheme **FINAL FANTASY RESONANCE (0100606026F12000)** and your iPhone.
  3. Press **Run** (Release).
  - Details: [Build and run on a device with Xcode](../development.md#build-and-run-on-a-device-with-xcode).
- To build an unsigned IPA instead, drop `--prepare-xcode`.
- Status: the Xcode / IPA stage of this command has not been run for this branch yet (GUESS that it works as for other games). The iOS shader stage ran on its own and finished: 73,496 / 73,496 shaders, 0 failed. Edits to `patches.py` do not invalidate that library. VERIFIED, round 7B.

### 2. Push the game files (RomFS) once

```sh
scripts/push_romfs.sh <device UDID> com.<you>.ffr \
    "path/to/FFR folder/0100606026F12000_build/xcode/Gen/resources.env"
```

The build script prints the exact command at its end. It is needed again only for a new game version or extraction. The push is about 9 GB; GUESS about 4-5 min over USB with `afcclient`.

### 3. Turn on the Duo picture shape

Recommended: put this line in the app's **`Documents/env.txt`**. You can add the file with the Files app or Finder file sharing, or bake it into the build with `--env-file`.

```
DM_SCREEN_ASPECT=1.43
```

**Why env.txt and not only the launcher's *Picture shape* row?** The branch declares the `SCREEN_ASPECT` capability, so the launcher shows the **Picture shape** row for FFR (VERIFIED, `main.fixups.tsv`: `# SCREEN_ASPECT 1`). But this game's tall picture depends on the host adding `-ResX=1920 -ResY=1344` to the game's command line. On iOS the host prepares the game's arguments at app start, in a background thread (`dm_host_preload_start`, `dm/ios/Sources/main.m`). The launcher applies its choices only when you tap **Play**, which is later.
- So a choice made only in the launcher row (including `auto` → "Match screen") probably arrives too late. You would then get the normal 16:9 picture. This is a GUESS from reading the code; it has not been tried on a phone.
- `Documents/env.txt` is read before that background start (`boot_switches`), so the value is in place in time.
- If the launcher row alone turns out to work on the phone, use it instead. Either way, check the result (step 4).

### 4. Check it worked

- The picture fills the unfolded inner screen with no bars on the title screen.
- The opening movie (New Game) shows as a 16:9 band with black strips.
- On the Mac the log shows these lines (VERIFIED, `t143.log`); on the phone they go to `Documents/log.txt` (GUESS that they appear the same):
  ```
  game arguments for the screen shape 1.430: -ResX=1920 -ResY=1344
  WindowInitialize ... first 1920x1344
  picture shape 1920x1344
  ```

To go back to 16:9, remove the line from `env.txt` or set `DM_SCREEN_ASPECT=0`.

### Mac (development)

On the Mac the host reads the environment at launch, so `DM_SCREEN_ASPECT=1.43` in the Mac app's `env.txt`, or in the environment of a `dmhost` run, works directly (VERIFIED, all the test runs). The headless test scripts are in [tools/](tools/README.md).

## What changed in this branch

| Commit | What |
|---|---|
| `a16a626`, `0d72ae8`, `99be5f3` | first (ungated) versions of the size, projection and movie cuts |
| `39418af` | host: `dm/host/loader.c` reports the screen shape for builds without a frame-step state page |
| `aaf2503` | host: `dm/host/main.c` adds the profile's `screen_aspect_args` under `DM_SCREEN_ASPECT` |
| `675d794`, `c646fcf` | all stubs gated on the window-size globals; movie world rendering off and on; sink arithmetic fix |
| `bfa48f0` | `CAPABILITIES` so the launcher shows *Picture shape* |
| `a2ea8bf` | safety net: world rendering back on at every `UWorld::BeginPlay` (tall only) |
| `4b9878e` | notes |

The files that matter:
- [`dm/games/0100606026F12000/patches.py`](../../dm/games/0100606026F12000/patches.py): the six stubs;
- [`game.tsv`](../../dm/games/0100606026F12000/game.tsv): `screen_aspect on`, `screen_aspect_args`;
- [`SCREEN_SHAPE_NOTES.md`](../../dm/games/0100606026F12000/SCREEN_SHAPE_NOTES.md);
- `dm/host/loader.c` and `dm/host/main.c`.

## Verified vs not

Full table: [VERIFICATION.md](VERIFICATION.md). In short:

- **VERIFIED on the Mac (headless, 1920x1344):**
  - title, opening movie (16:9 band, black strips), movie skip (hold Minus) and load during a movie;
  - in-engine cutscenes, tutorial, field HUD, live battle HUD, victory back to the field;
  - System Menu, Load, Help, Return-to-title confirm, portrait dialogue;
  - a 55-minute soak (0 errors, flat memory);
  - 16:9 behaviour unchanged within run-to-run noise;
  - BOTW host regression: CHANGED by timing only.
- **NOT verified:**
  - **anything on an iPhone** (performance, heat, memory, touch controls, the launcher-row timing above, the outer screen);
  - equipment / items / map / shops (not reachable in the first chapter);
  - later movies;
  - handheld;
  - a TOTK regression.

## Known limits and honest caveats

- **Docked only.** The Duo uses the docked size, 1920x1344. Handheld (1280x896) was out of scope and never tested; GUESS that the same stubs would produce it.
- **Gated, not unconditional.** Every stub runs the game's original instruction first. It changes behaviour only when the window-size globals hold a picture taller than 16:9, which only the host's `-ResX/-ResY` puts there. A 16:9 run takes the original paths. It is not *byte-identical* to the old build's frames, but neither are two runs of the old build: animated effects differ by the same amount (VERIFIED, round 6).
- **About a quarter more pixels** (1920x1344 vs 1920x1080 = +24.4%). Expect more GPU time and heat on the phone (GUESS). `DM_FPS_TARGET=30` in `env.txt` is the fallback if it runs hot.
- **Cinematic cameras** that letterbox on purpose (`bConstrainAspectRatio`) now render full frame at 1.43 with the horizontal angle kept. None was seen in the first chapter.
- **Movies other than the opening one** were not reachable (no late-game save). The stub covers every movie made through the game's `CreateMovieScreen`; GUESS that all movies go that way.
- **The outer (folded) screen:** with `DM_SCREEN_ASPECT=1.43` fixed in `env.txt`, the picture stays 1.43 whatever the window. On a 16:9-ish outer screen that would mean bars at the sides (GUESS, not tried).
- **Shared host change.** `dm/host/loader.c` is used by every game. Code reading shows it runs only for builds without a state page, under `DM_SCREEN_ASPECT`. A BOTW Mac regression from a fresh save showed no regression. TOTK was not checked.
- Nothing here is upstream. It is an experiment branch, and the docs say so.
