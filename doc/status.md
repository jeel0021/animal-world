# Monsoon status

## Done

Phase 2 through Step D is complete. The open valley has streamed terrain, a castle, flight, touch controls, quality presets and WorldState weather with CC0 audio. Android Low has three fixed moods. Mac retains the day/night cycle.

The local debug build is `build/Monsoon.apk` (130,688,577 bytes / 124.63 MiB, ARMv7 and ARM64 kept). Its SHA-256 is beside it.

### Commits on `main`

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

*\*Morning Flight overlapped with a concurrent Mac Godot test run.*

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

## Known issues

- Cold launch remains ~36.5 s on the emulator due to the OpenGL ES Translator program-binary warning and ~33 s Frame 1 cost (Mac M2 launches in 3.99 s).
- Mac prints `Image format ETC2_RGB8/RGBA8 not supported by hardware, converting to RGBA8` at load for `Kit/Scans/*.res` (desktop compatibility fallback; Android uploads ETC2 directly).
- Headless checks reported 8–12 leaked ObjectDB instances and 4–6 resources still in use on exit. No missing resources were reported.
- Physical phone (**Realme C21Y**) performance, memory and cold launch remain **unverified**.

## Pending and next step

Test `build/Monsoon.apk` (124.63 MiB) on **Realme C21Y** (target ≥30 FPS) to measure real-device shader caching, cold launch and frame stability. Check the station pack licence before redistribution. Phase 3 machinery awaits approval.
