# Monsoon status

## Author's wish (active plan)

Clear Monsoon and rebuild from a new concept, keeping Git history to recover committed work. Keep and trim `doc/`, `AGENTS.md` and `CREDITS.md`. Stop running benchmarks before deleting anything. No agent prompt until the author asks.

| Owner | Stages |
|---|---|
| Astra | concept image → Blender → materials |
| Gemini Helium | optimization → Godot → Android testing |

Target layout: `concept/`, `blender/`, `assets/<name>/` (self-contained model, material, textures, scene), `world/`, `scripts/`, `tests/`, `doc/`.

The previous world was cleared in `96537c3`. Animal World: Jungle City has seven approved concept sheets. [Batch 1](batch1.md) passed visual review at `0878dad`. [Batch 2](batch2_env.md) passed visual review at `8228553`. [Batch 3](batch3_species.md) passed visual review at `12c7406`. [Batch 4](batch4_vehicles.md) passed visual review at `90e0e01`. The [material and fit pass](polish_pass.md) passed visual review at `6a767f9` and `2241570`. [Batch 5 UI art](batch5_ui.md) awaits author review. Godot integration remains pending. All performance results below belong to the previous world.

## Previous world snapshot (pre-clear)

Phase 2 through Step D and the isolated waterwheel import (`ddb9cf2`) are committed on local `main`. The live world was left unchanged; Phase 3 was not started.

The local debug build is `build/Monsoon.apk` (135,847,069 bytes / 129.55 MiB at `ddb9cf2`, ARMv7 and ARM64 kept; includes ~0.94 MiB from untracked reverted files in `Kit/Canopy/far/` and +3.98 MiB from uncompressed `Assets/Waterwheel/parts.res`).

### Waterwheel test findings (`ddb9cf2`, partial — stopped for rebuild plan)

- **Mac isolated test (`Sources/test_waterwheel.gd`)**: PASS (`gl_compatibility`, `1280×720`). Atlas SHA-256 matched; LOD triangles `8,012 / 2,972 / 848`; main draws `4`, with shadows `15 / 12 / 8`.
- **Headless QA (`0`, `6`, `-6` rpm)**: scale, pivot (`Rotor` origin pinned at `(0, 1.35, 0)`), stationary `Bearing_A/B` and `Guard`, and player capsule collisions all passed (including landing on `PaddleSweep` at `y = 3.16 m`).
- **Mac `68°` FOV LOD hysteresis**: out `[[10, 0], [31, 1], [57, 2]]`, back `[[65, 2], [46, 1], [24, 0]]` (zero chatter).
- **Mac M2 before → after** (instanced in temporary world at `(2.8, 1.35, 11.5)`, `6 rpm`): Low `v0` `59.99 → 60.01 FPS`, `dc 287 → 296`, `prim 790,726 → 810,126`; Low `v3` `60.17 → 60.02 FPS`, `dc 269 → 281`, `prim 548,132 → 594,838`; High `v0` `59.64 → 59.52 FPS`, `dc 1123 → 1141`, `prim 6,870,537 → 6,913,709`; High `v3` `60.33 → 59.12 FPS`, `dc 1030 → 1072`, `prim 6,055,342 → 6,230,074`; texture memory **`+5.34 MiB`** (`176.66 → 182.00 MiB` Low).
- **Issues found (if carried over)**: `Assets/Waterwheel/parts.res` embeds an uncompressed `1024×1024` RGBA8 `ImageTexture` (`3.97 MiB` file / `5.33 MiB` raw data); `LOD2` `Bearing_A/B` grows `+9.9 cm` taller (`max_y = 0.293 m` vs `0.194 m`); `gd_night.png` is darker than `bl_night.png`; upward-facing paddles blow out slightly white in morning sun (`teak.gdshader` leaves default `SPECULAR = 0.5`).
- **Android emulator (`Pixel_8_Pro`)**: APK size `135,847,069 B` (`129.55 MiB`, `+3.98 MiB` vs `125.57 MiB`); cold launch 3 runs `[35.47, 36.39, 37.70]` avg **`36.52 s`** (unchanged from `36.48 s`); 6-route before/after benchmark was stopped for the rebuild plan (**unverified**).
- **Realme C21Y**: **unverified**.

### Commits on `main` (prior world)

| Commit | Change |
|---|---|
| `beda1d0` | `World/canopy_batch.gd`: skip out-of-range canopy tiles before frustum checks and replace per-frame `state` arrays with stored fields |
| `a36df7b` | `World/world_state.gd`: fix river audio falloff to use horizontal `pos.z` instead of `pos.y` |
| `60f117e` | `World/frontier.gd`: replace `create_trimesh_shape()` with `HeightMapShape3D`, preallocate height/vertex/normal arrays and cache `@onready eye` |
| `009162c` | `Kit/Fort/*.jpg.import` and `Kit/Canopy/*.png.import`: enable VRAM compression (`compress/mode=2`, ETC2 on Android) |
| `f2dfc15` | `Kit/Canopy/lod/`, `World/frontier.gd`, `World/canopy_batch.gd`, `World/finish.gd`: add 3-tier decimated canopy LODs (near ~15.4–15.8k, mid ~4.3–4.5k, far ~770–791 tris) for Low/Medium; keep High on original 96–99k meshes |
| `c0416a7` | `Kit/Scans/rock2_low.res`, `World/finish.gd`: add decimated `rock2_low.res` (899 tris vs 5,000) and halve Low moss-rock instance count; keep High unchanged |
| `733831c` | `Kit/Scans/*.res`: compress 15 raw `ImageTexture` resources to ETC2 `PortableCompressedTexture2D` (40.00 MiB → 7.54 MiB) |
| `5929d68` | `Kit/PSX/*.png.import`: enable VRAM compression on 50 textures ≥16 KiB (`compress/mode=2`) |
| `a77dc12` | `World/canopy_batch.gd`: add 1.5 m LOD hysteresis deadband and preserve full-tree `custom_aabb` |

## Recorded results

### Pixel 8 Pro emulator (`emulator-5554`, Low, 1602×720, `gl_compatibility`)

Three runs per route, 12 warmup and 140 measured intervals (1% low uses the slowest five pooled intervals), HUD excluded.

| Route | Baseline (`38ef58e`) Avg FPS / 1% low / Worst ms | Final (`5929d68`) Avg FPS / 1% low / Worst ms | Frames >33.33 ms |
|---|---|---|---:|
| Morning Walk | 59.75 / 35.15 / 36.95 | 59.99 / 43.69 / 25.25 | 1 → 0 |
| Morning Flight | 59.21 / 23.93 / 51.48 | 59.75 / 31.13 / 55.37* | 4 → 2 |
| Rainy Walk | 56.66 / 10.87 / 187.25 | 60.01 / 45.52 / 22.23 | 5 → 0 |
| Rainy Flight | 58.86 / 21.98 / 54.46 | 60.00 / 53.63 / 19.00 | 6 → 0 |
| Night Walk | 59.02 / 23.48 / 52.73 | 60.01 / 45.24 / 25.97 | 4 → 0 |
| Night Flight | 59.74 / 33.15 / 46.06 | 60.01 / 51.48 / 19.95 | 2 → 0 |

*\*Overlapped with a concurrent Mac Godot test run. Rerun alone (3 runs, `5929d68`): `59.73` avg FPS (`16.74 ms`), `37.01` 1% low, `54.89 ms` worst (`>33 ms: 1`; Run 0 `59.20/54.89`, Run 1 `60.01/18.94`, Run 2 `60.00/20.74`).*

| Metric | Baseline (`38ef58e`) | Mid (`009162c`) | Final (`5929d68`) |
|---|---|---|---|
| APK size (ARMv7 + ARM64 debug) | 187.94 MiB (197,069,284 B) | 156.47 MiB (164,067,793 B) | 124.63 MiB (130,688,577 B) |
| Benchmark PSS (`dumpsys meminfo`) | 354,348 KiB | 291,000 KiB | 302,484 KiB |
| Playable PSS (`dumpsys meminfo`) | — | 284,930 KiB | 298,604 KiB |
| `MEMORY_STATIC` (Station view) | 136.35 MiB | 79.35 MiB | 80.24 MiB |
| Cold launch (`am start` → `MON playable`, 3 runs) | — | 36.89 s `[36.90, 37.05, 36.70]` | 36.48 s `[35.98, 36.49, 36.96]` |
| Draw calls (Station, Banyan, Falls, Jetty, Castle) | 306, 221, 192, 283, 251 | 306, 220, 192, 283, 251 | 306, 223, 195, 287, 252 |

*(PSS rose ~11–14 MiB from `009162c` to `5929d68` because both original High canopy GLBs and the new Low/Medium LOD GLBs stay loaded for live preset switching; it remains ~52–56 MiB below the `38ef58e` baseline.)*

### Mac M2 (`1280×720`, `gl_compatibility`, 5 fixed views: Station, Banyan, Falls, Jetty, Castle)

| Preset | Metric | Before (`09f7982`) | After (`5929d68`) |
|---|---|---|---|
| **High** (`level=2`) | FPS | `[44.51, 48.50, 57.25, 49.37, 59.94]` | `[51.30, 56.94, 61.78, 59.94, 60.12]` |
| **High** (`level=2`) | Draw calls | `[1120, 981, 621, 1034, 887]` | `[1120, 981, 621, 1034, 887]` |
| **High** (`level=2`) | Triangles | `[6,793,145; 6,853,349; 4,831,910; 6,054,246; 2,798,516]` | `[6,793,145; 6,853,349; 4,831,910; 6,054,246; 2,798,516]` |
| **Low** (`level=0`) | FPS | `[59.93, 59.92, 60.01, 60.01, 60.06]` | `[60.31, 59.96, 60.40, 60.20, 60.57]` |
| **Low** (`level=0`) | Draw calls | `[300, 196, 180, 270, 240]` | `[300, 198, 183, 273, 241]` |
| **Low** (`level=0`) | Triangles | `[2,348,215; 2,101,263; 1,859,768; 2,275,902; 1,003,779]` | `[826,020; 743,970; 600,956; 566,328; 442,341]` (-55.9% to -75.1%) |

Mac M2 first-draw launch time: `3,985 ms` (`load+add 1,910 ms`, `first_draw 2,075 ms`). Matching before/after screenshots for all five views (High and Low) are saved in `build/mac_before_l{0,2}_v{0..4}.png` and `build/mac_after_l{0,2}_v{0..4}.png` (emulator Low views: `build/Monsoon-{5..9}.png`).

### Terrain collision audit (headless, `build/test_terrain.gd`, `test_diag.gd`, `test_walk_seams.gd`)

- 534 raycast samples across tile edges, trails, banks, riverbanks and moat: `0` misses.
- `HeightMapShape3D` vs rendered `ArrayMesh` quad diagonal across 1,024 cell centers: `0.0001 m` max diff (`0` cells >5 cm).
- 11 flight drops (station roof, jetty, east/west seams, slope, bank, bridge, moat, courtyard, far tile edge): `0` fall-throughs, solid ground gap `-0.0052 m` to `+0.0214 m`; moat/far river float at `y = -1.0`.
- Continuous walking across `x=±32`, `x=64`, bridge→courtyard and courtyard→trail: `max_air_frames = 0`, `max_dy ≤ 0.0318 m`. No terrain collision fix needed.

### Shader cache and cold launch investigation

Timestamped emulator logcat (`5929d68`, PID 13141):
- `0.43 s`: process start, `libgodot_android.so` load and EGL context creation.
- `2.21 s`: `WARNING: Failed to load cached shader, recompiling.` (`drivers/gles3/shader_gles3.cpp:615`). Files in `files/shader_cache/*GLES3/` are only 36–324 bytes (e.g. `SceneShaderGLES3` has 22 tiny 128–188 B `.cache` files), indicating the emulator's OpenGL ES Translator fails to persist/reload usable program binaries.
- `0.21 s`: `OnGodotSetupCompleted` → `OnGodotMainLoopStarted`.
- `33.07 s`: Frame 1 (`OnGodotMainLoopStarted` → `MON playable`), dominated by synchronous shader/scene setup over gfxstream.

Shader caching was left enabled so real Android GPUs keep hardware program-binary caching.

### Far-tree comparison (`Pixel_8_Pro` emulator, Low, `1602×720`) — reverted

Tested custom trimmed crossed cards (`Tools/bake_far_trees.gd`, 6 non-empty strips/side = `24` tris, `26 KiB` ETC2 + `2 KiB` mesh) and hemi-octahedral impostors (`Kit/Canopy/impostor.gdshader`, `8×8` atlas = `2` tris, `217–249 KiB` ETC2 + `545 B` mesh) against current `far_lod` (`770–791` tris).

1-species (`tree_12_oak_green`, same prebuilt tiles, `tex_mib = 56.85–57.01` across all 3 options):

| Option | `v3` / `v4` `dc` & `prim` | `morning_walk` | `morning_flight` | `rainy_walk` | `rainy_flight` |
|---|---|---|---|---|---|
| `far_lod` (791 tris) | `308/643,998` · `263/444,369` | 59.90 / 41.87 / 34.53 | 57.92 / 17.26 / 110.70 | 60.01 / 44.08 / 26.52 | 59.59 / 33.13 / 37.17 |
| `card` (24 tris) | `309/640,056` · `264/442,947` | 59.56 / 30.06 / 58.35 | 59.86 / 39.03 / 30.06 | 59.86 / 41.13 / 31.00 | 59.30 / 27.58 / 76.83 |
| `impostor` (2 tris, cold shader) | `309/639,506` · `264/442,749` | 52.87 / 7.14 / 354.58 | 58.54 / 18.84 / 68.29 | 58.88 / 22.57 / 68.72 | 59.47 / 25.40 / 57.33 |
| `impostor` (warmed shader) | `311/639,608` · `266/442,851` | 57.30 / 16.88 / 84.99 | 59.83 / 36.47 / 48.92 | 59.88 / 41.53 / 44.88 | 59.28 / 28.39 / 50.80 |

*Each route shows Avg FPS / 1% low FPS / Worst ms. Visual grid: `build/compare_tree12.png`.* Trimmed cards collapsed flat at 75° flight with a sharp vertical seam; impostors matched `near` silhouettes cleanly at ground and flight angles.

All-4-species impostor trial (`125.58 MiB` APK, `302,762 KiB` PSS vs `124.63 MiB` / `302,484 KiB` baseline; `dc=[306, 221, 194, 285, 252]`):

| Route | `far_lod` (`5929d68`) | Impostors (all 4 species) |
|---|---|---|
| Morning Walk | 59.99 / 43.69 / 25.25 (`>33=0`) | 58.76 / 20.64 / 73.93 (`>33=4`) |
| Morning Flight | 59.73 / 37.01 / 54.89 (`>33=1`) | 58.80 / 19.36 / 69.02 (`>33=5`) |
| Rainy Walk | 60.01 / 45.52 / 22.23 (`>33=0`) | 59.04 / 24.28 / 63.40 (`>33=3`) |
| Rainy Flight | 60.00 / 53.63 / 19.00 (`>33=0`) | 59.46 / 28.98 / 51.01 (`>33=2`) |
| Night Walk | 60.01 / 45.24 / 25.97 (`>33=0`) | 58.45 / 17.67 / 79.27 (`>33=6`) |
| Night Flight | 60.01 / 51.48 / 19.95 (`>33=0`) | 59.61 / 28.27 / 60.23 (`>33=2`) |

**Decision**: Reverted `World/frontier.gd` back to `far_lod` because all-4-species impostors regressed every route on the emulator (+0.95 MiB APK, +278 KiB PSS) and cards failed visually in flight. Kept `a77dc12` (`1.5 m` LOD hysteresis + full-tree `custom_aabb`).

### Low phone-budget target (`< 150k` triangles, `< 150` draw calls) — not met

Measured on Mac M2 (`1280×720`, Low): totals remain `418k–813k` tris and `180–294` draw calls. Top dominating layers (toggle-off deltas):
- `atmosphere` (`World/atmosphere.gd`): `97k–254k` tris (`18–34%`), `1–26` dc (225 evergreens + 124 scanned ferns + 28 mist quads).
- `station`: `106–132` dc (`v0`/`v3`), `25k–49k` tris.
- `castle`: `123` dc (`v4`), `131k` tris (`31%`).
- `frontier_rosette`: `68k–131k` tris (`11–16%`).
- `bank_fern`: `55k–117k` tris (`10–14%`).
- `canopy_stream`: `5.6k–104k` tris (`1–15%`), `14–40` dc.
- `frontier_evergreen`: `20k–82k` tris (`5–10%`), `6–18` dc.

### Mac M2 High (`level=2`, `1280×720`) pass breakdown (no High visuals changed)

| View | Full (`FPS / ms / dc / prim`) | Without planar reflection (`-dc / -prim`) | Main pass only (`-shadow dc / -prim`) |
|---|---|---|---|
| `v0` Station | 50.8 / 19.68 / 1,093 / 6.74M | 16.09 ms (`-521 / -3.28M`, **3.58 ms**) | 15.82 ms (`-280 / -1.13M`, 0.27 ms) |
| `v1` Banyan | 59.6 / 16.78 / 981 / 6.85M | 16.68 ms (`-553 / -3.41M`, 0.11 ms) | 16.69 ms (`-236 / -1.34M`) |
| `v2` Falls | 62.6 / 15.97 / 617 / 4.82M | 16.66 ms (`-306 / -2.35M`) | 16.65 ms (`-131 / -0.61M`) |
| `v3` Jetty | 58.8 / 17.00 / 1,034 / 6.05M | 16.65 ms (`-521 / -2.98M`, 0.35 ms) | 16.69 ms (`-243 / -0.80M`) |
| `v4` Castle | 60.0 / 16.65 / 875 / 2.77M | 16.66 ms (`-428 / -1.37M`) | 16.63 ms (`-207 / -0.40M`) |

Mac High drops below 60 FPS because the planar reflection pass doubles the scene (`+306–553` draw calls, `+2.35–3.41M` triangles per frame) inside its `SubViewport`. No High visuals were modified.

## Known issues

- Cold launch remains ~36.5 s on the emulator due to the OpenGL ES Translator program-binary warning and ~33 s Frame 1 cost (Mac M2 launches in 3.99 s).
- Mac prints `Image format ETC2_RGB8/RGBA8 not supported by hardware, converting to RGBA8` at load for `Kit/Scans/*.res` (desktop compatibility fallback; Android uploads ETC2 directly).
- Headless checks reported 8–12 leaked ObjectDB instances and 4–6 resources still in use on exit. No missing resources were reported.
- Physical phone (**Realme C21Y**) performance, memory, shader caching and cold launch remain **unverified**.
- Untracked far-tree experiment files remain on disk awaiting deletion approval (`Kit/Canopy/far/`, `Kit/Canopy/impostor.gdshader`, `Tools/bake_far_trees.gd`), which adds ~0.98 MiB to `all_resources` exports until removed.

## Pending and next step

Author's wish: clear Monsoon and rebuild from a new concept (keeping Git history, trimmed `doc/`, `AGENTS.md` and `CREDITS.md`) using the modular layout in [AGENTS.md](../AGENTS.md). Waiting for the new concept and explicit deletion approval. No agent prompt until the author asks. Phase 3 awaits approval / superseded by rebuild. **Realme C21Y** remains unverified.
