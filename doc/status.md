# Monsoon status

## Done

Phase 2 through Step D is complete. The open valley has streamed terrain, a castle, flight, touch controls, quality presets and WorldState weather with CC0 audio. Android Low has three fixed moods. Mac retains the day/night cycle.

The local debug build is `build/Monsoon.apk` (164,067,793 bytes / 156.47 MiB, ARMv7 and ARM64 kept). Its SHA-256 is beside it.

### Performance commits (Pixel 8 Pro emulator, Low, 1602×720)

| Commit | Change |
|---|---|
| `beda1d0` | `World/canopy_batch.gd`: skip out-of-range canopy tiles before frustum checks and replace per-frame `state` arrays with stored fields |
| `a36df7b` | `World/world_state.gd`: fix river audio falloff to use horizontal `pos.z` instead of `pos.y` |
| `60f117e` | `World/frontier.gd`: replace `create_trimesh_shape()` with `HeightMapShape3D`, preallocate height/vertex/normal arrays and cache `@onready eye` |
| `009162c` | `Kit/Fort/*.jpg.import` and `Kit/Canopy/*.png.import`: enable VRAM compression (`compress/mode=2`, ETC2 on Android) |

## Recorded results

Pixel 8 Pro emulator (`emulator-5554`), Low, 1602×720, `gl_compatibility` (OpenGL ES 3.0 Translator on Apple M2), HUD excluded for motion probes. Three runs per route, each with 12 warmup and 140 measured intervals (1% low uses the slowest five pooled intervals).

### Before vs after (reproduced baseline `38ef58e` vs `009162c`)

| Route | Avg FPS (before → after) | 1% low FPS (before → after) | Worst ms (before → after) | Frames >33.33 ms |
|---|---|---|---|---|
| Morning Walk | 59.75 → 59.94* / 60.02 | 35.15 → 42.04* / 47.26 | 36.95 → 25.00* / 21.79 | 1 → 0 |
| Morning Flight | 59.21 → 60.02 | 23.93 → 47.05 | 51.48 → 21.56 | 4 → 0 |
| Rainy Walk | 56.66 → 60.01 | 10.87 → 39.32 | 187.25 → 27.34 | 5 → 0 |
| Rainy Flight | 58.86 → 60.12 | 21.98 → 42.10 | 54.46 → 25.21 | 6 → 0 |
| Night Walk | 59.02 → 60.01 | 23.48 → 40.32 | 52.73 → 25.80 | 4 → 0 |
| Night Flight | 59.74 → 60.04 | 33.15 → 41.56 | 46.06 → 26.42 | 2 → 0 |

*\*Measured at `60f117e` before VRAM compression; final column is `009162c`.*

| Metric | Earlier `status.md` | Reproduced baseline (`38ef58e`) | Final (`009162c`) |
|---|---|---|---|
| APK size (ARMv7 + ARM64 debug) | 187.94 MiB (197,065,127 B) | 187.94 MiB (197,069,284 B) | 156.47 MiB (164,067,793 B) |
| Benchmark PSS (`dumpsys meminfo`) | 357,329 KiB | 354,348 KiB | 291,000 KiB |
| Playable PSS (`dumpsys meminfo`) | — | — | 284,930 KiB |
| `MEMORY_STATIC` (Station view) | — | 136.35 MiB | 79.35 MiB |
| Cold launch (`am start` → `MON playable`) | ~48 s (reported) | 32.91 s to first draw (profiler) | 34.87 s (playable) |
| Draw calls (Station, Banyan, Falls, Jetty, Castle) | 306, 221, 192, 283, 251 | 306, 220/221, 192, 283, 251 | 306, 220, 192, 283, 251 |
| Synthetic touch to `frame_post_draw` | — | 15.33 ms (profiler) | unverified on final |

### Subsystem profiling findings (`38ef58e`, emulator)

- Startup `_ready()` calls totaled ~245 ms (`frontier` 90.05 ms, `castle` 51.45 ms, `finish` 50.96 ms, `world_state` pre-warm 24.29 ms, `atmosphere` 15.58 ms, `quality` 13.15 ms). The remaining ~32.6 s before `first_draw` occurs in asset loading/GLES3 shader compilation (`Failed to load cached shader, recompiling.`).
- `world_state.gd` CPU cost was 0.01–0.04 ms typical (0.44 ms max). Lightning `FLASH` frames ran at 17.16–18.70 ms and `thunder.play()` took 0.09 ms.
- `canopy_batch.gd` ran across 77 loaded tiles when moving (116–149 ms per 140 frames, spikes up to 21.24 ms).
- `frontier.gd:build()` averaged 4.56 ms on Mac headless (`elev` 2.00 ms, `trimesh` 1.21 ms, `scatter` 1.11 ms, `mesh` 0.24 ms) and 6.1–8.2 ms on emulator (up to 40 builds = 242.8 ms during walk). With `HeightMapShape3D` and preallocated arrays, Mac headless `build()` dropped to 2.71 ms (-40.6%).
- Headless triangle audit (Low, initial loaded view): 2,390,840 MultiMesh triangles (`rock2.res` 5,000 × 80 = 400k; single canopy trees 96,342–98,917 tris each; `far_tree` 28,226 tris each).

The older Phase 1 Mac M2 fixed views averaged 63.89, 62.84, 87.66, 65.81 and 88.83 FPS respectively at 1280×720. These predate weather.

## Known issues

- Cold launch is still 34.87 s on emulator, with `WARNING: Failed to load cached shader, recompiling.` (`drivers/gles3/shader_gles3.cpp:615`).
- `Kit/Scans/*.res` holds 40.12 MiB of uncompressed raw `ImageTexture` resources (unchanged to avoid deleting files without approval).
- `Kit/Canopy/*.glb` ships 17.33 MiB of `.scn` geometry (`96–99k` tris/tree) plus `2.80 MiB` of `far_tree` `.scn` geometry (`28k` tris/tree).
- Headless checks reported 8–12 leaked ObjectDB instances and 4–6 resources still in use on exit. No missing resources were reported.
- Physical phone (`Realme C21Y`) performance and post-change Mac M2 frame times remain unverified.
- No C++ GDExtension was added; GDScript CPU bottlenecks were fixed directly.

## Pending and next step

Test `build/Monsoon.apk` on Realme C21Y (target ≥30 FPS) and re-measure current Mac M2 frame times. With approval, next biggest wins are converting `Kit/Scans/*.res` (currently 40.12 MiB raw) to VRAM-compressed imports, decimating `Kit/Canopy/*.glb` tree meshes (currently 17.33 MiB `.scn`, 96–99k tris/tree), and compressing `Kit/PSX/*.png.import`. Check the station pack licence before redistribution. Phase 3 machinery awaits approval.
