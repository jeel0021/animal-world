# Monsoon status — Animal World: Jungle City

## Rendering optimization & smooth-edge pass · 2026-12-22

- **Optimizations applied** (zero asset geometry changes, zero visual regressions):
  1. **`MultiMeshInstance3D` static batching** (`world/main.gd`): batched 36 `HighwayStraight`, 4 `HighwayCurve`, 14 `Guardrail`, 12 `StreetLamp`, 5 `UtilityPole`, 4 `WireSpan`, 2 `TyreBarrier`, and 2 `Bollard` instances (keeping static colliders intact).
  2. **Back-face culling (`CULL_BACK`)** (`assets/baked_shared/*.tres` & `scripts/tools/bake_assets.gd`): switched closed solid meshes to `CULL_BACK` (`32/44` materials), keeping thin/single-sided cards, canopy, fenders, brackets, and gunmetal double-sided (`Tint`, `Grove*`, `Town*_Enamel`, `LampGlass`, `Paint_Canopy`, `Paint_Fender`, `Paint_Bracket`, `Gunmetal`).
  3. **Shader fast-paths:** `wet_road.gdshader` uses `cull_back` and skips puddle/ripple noise on dry roads (`monsoon_wetness < 0.01`); `terrain_detail.gdshader` skips fine `vnoise` beyond `38 m` and wetness darkening when dry.
  4. **Shadows & lights:** `directional_shadow/size=1024` (`size.mobile=1024`, filter quality `1`), High 2-split shadow distance `75 m`, rain cap `100/200`, Night `OmniLight3D` cap `3/5/6`.
  5. **Smooth-edge fix** (`host/frame_pacing.gd`, `project.godot`): raised `PIXELS` from `[265k, 520k, 700k]` (which caused stair-stepped edges at `scaling_3d_scale ~0.54` / lower on phones) to **`[520k, 760k, 921.6k]` px** with **`MIN_SCALE [0.64, 0.72, 0.80]`** and **`MSAA_2X`** (`gl_compatibility` does not support `SCREEN_SPACE_AA_FXAA`).
- **Mac M2 `gl_compatibility` before → after (`tests/test_perf.gd`):**
  - `Low/Sunny/Garage`: `298 → 206 DC` (`-31%`), `avg 16.24 → 16.58 ms`
  - `Low/Sunny/Stunt`: `199 → 124 DC` (`-38%`)
  - `Low/Sunny/Market`: `85 → 73 DC` (`-14%`)
  - `Low/Monsoon/Garage`: `299 → 207 DC` (`-31%`), `p95 20.63 → 17.69 ms`
  - `High/Sunny/Garage`: `502 → 366 DC` (`-27%`)
  - `High/Monsoon/Garage`: `508 → 369 DC` (`-27%`)
  - `High/Night/Garage`: `495 → 381 DC` (`-23%`)
  - `High/Sunny/Stunt`: `231 → 146 DC` (`-37%`)
  *(Note: `tests/test_perf.gd` before/after ran before enabling `MSAA_2X` and raising `PIXELS`; Mac M2 captures after enabling both confirmed `208 DC` Garage Low, `327 DC` Monsoon Med, solid auto canopy, smooth edges, and zero renderer warnings.)*
- **Rebuilt hybrid APK (`build/JungleCity.apk`):** `86,154,032` bytes (`82.10 MiB` zip, `531` entries, `0` leaked GLBs, `arm64-v8a` + `armeabi-v7a`), SHA-256 `d00fa8c7c23039c638304680a8391cc76b0622d63a878e461e0c6263899ff8dc`.
- **Unverified:** Real phone FPS (`<= 20 ms` Low goal), `MSAA_2X` cost on low-end GPUs, and **Realme C21Y** remain unverified until measured on device.

## Hybrid Android handoff · 2026-12-22

Run `cd app && npm run android:apk` with Node 24, JDK 17, Android SDK 37, NDK 28.2.13676358 and Godot 4.7.2. The script stages dependencies and the Gradle project in ignored `build/hybrid/` and invokes `:app:exportJungleCityApk`. It uses the React Native Gradle plugin's wrapper. Run the npm script directly so dependencies stay out of `app/`. First use requires dependency resolution.

- `build/JungleCity.apk` is a local debug-signed build with bundled Hermes JS, version 0.4 (3), application ID `org.monsoon.world`, namespace `org.monsoon.host`. Verified APK v2 signature, 86,152,048 bytes, SHA-256 `1ba10a80a2d3a28beae6bde1087247f8faf4af260e7ceec958d34eee130e7d3a`.
- The ZIP contained 531 entries, including Godot and Hermes for arm64-v8a and armeabi-v7a. Inspected all 348 entries of `assets/jungle.pck`. Zero GLBs in either directory. No source keystore or signing secrets shipped in Git.
- `app/App.js` owns the transparent full-DPI React Native overlay. All JS uses createElement. A recursive find under `app/` returned zero .ts, .tsx and .jsx files. No TypeScript or @types dependencies are declared. Third-party tooling can fetch transitive declarations in the ignored build area.
- The single activity hosts GodotFragment and the overlay. JungleCityHost exposes a FIFO for commands, cached snapshots at about 8 Hz plus immediate events, and a synchronous AtomicLong control slot polled before player and vehicle physics. Godot owns the live 3D hero preview. Desktop and headless retain GameUI.
- Godot targets 60 FPS during play and 30 in menus. Low, Medium and High cap the 3D budget at 265k, 520k and 700k pixels. The adaptive controller reduces the budget to as little as half and restores it after sustained recovery. New or invalid quality settings default to Low. High uses two shadow splits at 90 m and up to 240 rain particles. Night lights are capped at 4/6/6. Actual GPU buffer sizes remain unverified.

### Verification

Headless `tests/test_smoke.gd` reported ALL PASS across 46 checks with zero script errors. The existing two ObjectDB instances and one resource cleanup warning remain at shutdown.

On Pixel_8_Pro (Android 17 ARM64, 2992 × 1344 landscape), software SwiftShader took about 37 s from engine startup to OpenGL initialization and another 32 s to the main loop. The splash persisted through the observation window. With host graphics on Apple M2 and the same initial hybrid APK, the interval from React start to JC playable was 16.24 s. After correcting HUD placement, the final APK took 14.50 s from React start to JC playable on relaunch. These are individual log intervals, not launcher-to-interaction benchmarks. Logcat recorded a cached GLES shader recompile and Android surface sync timeouts. No fatal exceptions or script errors appeared in the captured final run.

The accelerated emulator showed 58–60 FPS in the stationary Low scene. Confirmed state events, input press and release, phone, weather, Android Back, pause/resume, Stag preview and rotation, auto spawn, Monster attachment, entry, acceleration and steering. The auto reached 36 km/h in the steering capture. Exact input latency, simultaneous physical touches, all UI combinations, sustained FPS and High performance remain unverified. Local captures are `build/hybrid-hud.png`, `hybrid-phone.png`, `hybrid-turn.png`, `hybrid-rain.png`, `hybrid-pause.png` and `hybrid-steering.png`.

The author reported approximately 45 FPS Low and 20 FPS High on the earlier standalone phone build. Device model was unspecified. No controlled comparison against standalone Godot on the same hardware was run. Hybrid real-device FPS, startup, thermal behaviour and Realme C21Y remain unverified.

## Historical standalone Godot baseline

Phase 1 assets from Astra (`0878dad`..`943b9bb` plus the 3-wheel Monster Auto update `1a70e56`) are imported, deduplicated, compressed, and integrated into a playable Godot 4.7.2 (`gl_compatibility`) build on local `main`. Headless smoke test passed all checks, Mac M2 visual captures (including the level 3-wheel Monster Auto) were inspected, and the updated debug Android APK (`build/JungleCity.apk`, `71.11 MiB`, ARMv7 + ARM64) exported cleanly with `0` leaked GLBs.

| Owner | Stages | Status |
|---|---|---|
| Astra | concept image → Blender → materials | Phase 1 complete (incl. 3-wheel Monster Auto `1a70e56`) |
| Gemini Helium | optimization → Godot → Android testing | Phase 1 integrated & APK rebuilt; real hardware GPU unverified |

## Optimization & deduplication (measured)

- **Raw source assets kept intact** (`blender/`, `concept/`, `assets/**/*.glb`, `assets/**/*.webp`). Added `.gdignore` to `build/`, `blender/`, and `concept/`.
- **`scripts/tools/bake_assets.gd`** deduplicated all 32 GLBs into external-material `.tscn`/`.res` assets referencing **1 canonical copy** of each of the 11 unique 3D atlases (VRAM/ETC2 compressed with mipmaps) and **1 shared `AnimationLibrary`** (`assets/char_anims/jungle_motion.res`, `124 KiB`, 12 clips).
  - `assets/baked_chars/`: `3.1 MiB` (6 characters, zero embedded PNGs or duplicate animations)
  - `assets/baked_env/`: `1.7 MiB` (12 kits, 98 modular meshes)
  - `assets/baked_vehicles/`: `1.3 MiB` (2 vehicles + rocket booster + monster tyres)
  - `assets/baked_shared/`: `176 KiB` (44 shared `.tres` materials)
- **Generated original procedural audio** (`scripts/tools/generate_audio.py`, mono 16 kHz WAV, Godot QOA-compressed): 20 clips across `audio_vehicles/`, `audio_ambience/`, and `audio_ui_sfx/` (`~516 KiB` raw).
- **`export_presets.cfg`** excludes raw source `.glb`s, duplicate textures/PNGs, docs, blender, concept, and tests; `build/JungleCity.apk` contains **0 leaked GLBs**.

## Recorded results

### Build & Android emulator (`Pixel_8_Pro`, `sdk_gphone16k_arm64`, `-gpu swiftshader_indirect`, `gl_compatibility`)

| Metric | Previous world (`ddb9cf2`) | Phase 1 Jungle City | Target |
|---|---:|---:|---:|
| APK size (ARMv7 + ARM64 debug) | `129.55 MiB` | **`71.11 MiB`** (`71.07 MiB` pre-3-wheel) | `80–100 MiB` (PASS) |
| Cold launch (`monkey` → `JC playable`) | `36.48 s` (3-run avg) | **`17.08 s`** *(prior `71.07 MiB` build, single run)* | Faster startup |
| Playable PSS (`dumpsys meminfo`) | `298,604 KiB` | **`178,464 KiB`** *(prior `71.07 MiB` build)* | Lean memory |
| Emulator spawn view draw calls | `223–306` | **`128 DC`** | `< 150 DC` (PASS) |
| Emulator spawn view triangles | `442k–826k` | **`29k tris`** | `< 150k tris` (PASS) |
| Emulator spawn view FPS (CPU SwiftShader) | — | `8 FPS` *(software renderer only)* | Hardware GPU unverified |

- **Note on FPS:** Emulator was started with `-gpu swiftshader_indirect` (CPU software rasterizer). Real hardware FPS (including **Realme C21Y**) remains **unverified**.
- **APK note:** `assets/assets/ui_branding/textures/app_icon.webp` (`1.01 MiB`) is bundled inside `assets/` because `config/icon` references it in addition to mipmap launcher icons; safe future trim candidate.
- **Emulator screenshot:** `build/emu_live_garage.png` (edge-to-edge landscape HUD, clean spawn view, crisp Sheet 09 icons).
- **SHA-256 (`build/JungleCity.apk`):** `e6344a0eed1bc2933b8ce905295381338cbbee564658b42efcb12a786192df07`

### Mac M2 (`1280×720`, `gl_compatibility`, `tests/test_capture.gd`)

| View | Draw calls | Triangles |
|---|---:|---:|
| `jc_splash.png` (Splash + logo) | `145` | `30,221` |
| `jc_garage_sunny_low.png` (Sunny, Low) | `300` | `48,471` |
| `jc_monsoon_monster_auto.png` (Monsoon, Med, 3-wheel) | `381` | `83,142` |
| `jc_garage_night.png` (Night, Med) | `515` | `83,378` |
| `jc_stunt_ramp.png` (Sunny, Med) | `226` | `45,151` |
| `jc_market_chai.png` (Sunny, Med) | `133` | `36,502` |
| `jc_phone_aerial.png` (Sunny, Med, Phone UI) | `231` | `38,099` |
| `jc_char_creator.png` (Sunny, Med, 3D Creator) | `248` | `44,431` |

### Headless QA (`tests/test_smoke.gd`)

- **ALL PASS** (0 script errors, 0 missing resources):
  - All 6 characters (`Tiger`, `Tigress`, `Bear`, `SheBear`, `Stag`, `Doe`) load with exact **49 bones** and **12 shared clips**.
  - Both vehicles (`motorcycle`, `auto_rickshaw`) expose `Socket_Seat_Driver`, `Socket_Rear`, `Steering`, toggle Rocket Booster & Monster Tyres cleanly (**2/2** bike, **3/3** level auto at `y = 0.311 m`, `pitch = 0.0000°`), and support mount/dismount (nearest radius widened to `6.8 m`).
  - Raycasts match `HeightMapShape3D` (uniform scale `5, 5, 5` with `data/5`), road datum (`y = 0.000`), `MegaRamp` mid-slope (`y = 1.500`), `DirtJump` mid-slope (`y = 0.550`), flat runoff (`y = 0.000`), and NE hill border (`y = 2.219`).
  - Weather (`sunny`, `monsoon`, `night`) and Quality (`0`, `1`, `2`) switch cleanly.
- Minor engine exit warning: `2 ObjectDB instances were leaked at exit` / `1 resources still in use`.

## Known issues & unverified items

- **Hardware GPU / Realme C21Y:** Performance, memory, thermal stability, touch ergonomics, adaptive launcher icon mask, and cold launch on physical Android hardware (**Realme C21Y**) remain **unverified**. These figures describe the earlier standalone build.
- **Gameplay depth:** Breakable crates use physics impulses rather than shattering into debris; NPCs, traffic, and missions belong to Phase 2+.
- **Night draw calls (Med/High):** `515 DC` on Mac M2 Medium due to multiple `OmniLight3D` passes; keep Night lights capped on Low (`4` max).
