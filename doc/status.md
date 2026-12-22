# Monsoon status — Animal World: Jungle City

## Summary (Phase 1 Godot integration complete — 3-wheel Monster Auto integrated)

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

- **Hardware GPU / Realme C21Y:** Performance, memory, thermal stability, touch ergonomics, adaptive launcher icon mask, and cold launch on physical Android hardware (**Realme C21Y**) remain **unverified**. Rebuilt `71.11 MiB` APK has not yet been re-installed on the emulator.
- **Gameplay depth:** Breakable crates use physics impulses rather than shattering into debris; NPCs, traffic, and missions belong to Phase 2+.
- **Night draw calls (Med/High):** `515 DC` on Mac M2 Medium due to multiple `OmniLight3D` passes; keep Night lights capped on Low (`4` max).

## Next step

1. Install and test `build/JungleCity.apk` (`71.11 MiB`) on physical Android hardware (including **Realme C21Y**) to measure real GPU FPS, touch ergonomics, and cold launch.
2. Begin Phase 2 planning (more species, traffic/NPCs, Jugaad parts, and expanded map) once hardware verification completes.
