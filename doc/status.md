# Monsoon status — Animal World: Jungle City

## Summary (Phase 1 Godot integration complete — awaiting Astra's 3-wheel monster auto update)

Phase 1 assets from Astra (`0878dad`..`943b9bb`) are imported, deduplicated, compressed, and integrated into a playable Godot 4.7.2 (`gl_compatibility`) build on local `main`. Headless smoke test passed all checks, Mac M2 visual captures were inspected, and the debug Android APK (`build/JungleCity.apk`, `71.07 MiB`, ARMv7 + ARM64) installed and launched cleanly on the `Pixel_8_Pro` emulator.

| Owner | Stages | Status |
|---|---|---|
| Astra | concept image → Blender → materials | Phase 1 complete (3-wheel Monster Auto update requested) |
| Gemini Helium | optimization → Godot → Android testing | Phase 1 playable build integrated; Mac + SwiftShader emulator smoke checked |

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
| APK size (ARMv7 + ARM64 debug) | `129.55 MiB` | **`71.07 MiB`** (`74,524,132` B zip) | `80–100 MiB` (PASS) |
| Cold launch (`monkey` → `JC playable`) | `36.48 s` (3-run avg) | **`17.08 s`** (single run) | Faster startup |
| Playable PSS (`dumpsys meminfo`) | `298,604 KiB` | **`178,464 KiB`** (`~174 MiB`) | Lean memory |
| Emulator spawn view draw calls | `223–306` | **`128 DC`** | `< 150 DC` (PASS) |
| Emulator spawn view triangles | `442k–826k` | **`29k tris`** | `< 150k tris` (PASS) |
| Emulator spawn view FPS (CPU SwiftShader) | — | `8 FPS` *(software renderer only)* | Hardware GPU unverified |

- **Note on FPS:** Emulator was started with `-gpu swiftshader_indirect` (CPU software rasterizer). Real hardware FPS (including **Realme C21Y**) remains **unverified**.
- **APK note:** `assets/assets/ui_branding/textures/app_icon.webp` (`1.01 MiB`) is bundled inside `assets/` because `config/icon` references it in addition to mipmap launcher icons; safe future trim candidate.
- **Emulator screenshot:** `build/emu_live_garage.png` (edge-to-edge landscape HUD, clean spawn view, crisp Sheet 09 icons).
- **SHA-256 (`build/JungleCity.apk`):** `0aae00b2bbd4eecb8e686bf9dec115574ad0f5e34499541825a550111881d8c2`

### Mac M2 (`1280×720`, `gl_compatibility`, `tests/test_capture.gd`)

| View | Draw calls | Triangles |
|---|---:|---:|
| `jc_splash.png` (Splash + logo) | `145` | `30,221` |
| `jc_garage_sunny_low.png` (Sunny, Low) | `300` | `48,471` |
| `jc_monsoon_monster_auto.png` (Monsoon, Med) | `381` | `82,194` |
| `jc_garage_night.png` (Night, Med) | `515` | `82,474` |
| `jc_stunt_ramp.png` (Sunny, Med) | `227` | `45,171` |
| `jc_market_chai.png` (Sunny, Med) | `133` | `36,502` |

### Headless QA (`tests/test_smoke.gd`)

- **ALL PASS** (0 script errors, 0 missing resources):
  - All 6 characters (`Tiger`, `Tigress`, `Bear`, `SheBear`, `Stag`, `Doe`) load with exact **49 bones** and **12 shared clips**.
  - Both vehicles (`motorcycle`, `auto_rickshaw`) expose `Socket_Seat_Driver`, `Socket_Rear`, `Steering`, toggle Rocket Booster & Monster Tyres cleanly, and support mount/dismount.
  - Raycasts match `HeightMapShape3D` (uniform scale `5, 5, 5` with `data/5`), road datum (`y = 0.000`), `MegaRamp` mid-slope (`y = 1.500`), `DirtJump` mid-slope (`y = 0.550`), flat runoff (`y = 0.000`), and NE hill border (`y = 2.219`).
  - Weather (`sunny`, `monsoon`, `night`) and Quality (`0`, `1`, `2`) switch cleanly.
- Minor engine exit warning: `2 ObjectDB instances were leaked at exit` / `1 resources still in use`.

## Known issues & unverified items

- **Auto-rickshaw Monster Tyres (author-requested change):** Current Batch 4 auto monster fit is **rear-only** (two `0.80 m` rear tyres + `+9.295°` rake, stock `0.51 m` front wheel). Author asked for **all three wheels** to be giant `0.80 m` monster tyres sitting **level**. Prompt handed off for Astra; re-bake and update `scripts/vehicle_controller.gd` after Astra commits.
- **Hardware GPU / Realme C21Y:** Performance, memory, thermal stability, touch ergonomics, adaptive launcher icon mask, and cold launch on physical Android hardware (**Realme C21Y**) remain **unverified**.
- **Gameplay depth:** Breakable crates use physics impulses rather than shattering into debris; NPCs, traffic, and missions belong to Phase 2+.
- **Night draw calls (Med/High):** `515 DC` on Mac M2 Medium due to multiple `OmniLight3D` passes; keep Night lights capped on Low (`4` max).
- **Capture script quirk:** `jc_phone_aerial.png` and `jc_char_creator.png` matched the previous buffer in run 2 of `tests/test_capture.gd` (run 1 rendered both cleanly).

## Next step

1. Wait for Astra to update the Monster Auto-rickshaw to **all 3 giant `0.80 m` tyres (level stance, raised front fork/guard clearance)**.
2. Re-bake the updated auto GLB, update `scripts/vehicle_controller.gd`, re-test, re-export `build/JungleCity.apk`, and verify on a real Android phone (including **Realme C21Y**).
