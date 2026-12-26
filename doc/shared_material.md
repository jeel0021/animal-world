# Shared paint and detail trial

Tiger's proven small paint and mask still use `Shared.gdshader`. Other objects have a separate trial in `Paint.gdshader`, which stays in scratch. One street of houses uses the shared material in the game.


## In the game: one street

The houses in a row north of the Old City (`SHARED_STREET` in [island.gd](../world/island.gd)) use one material, [Houses.gdshader](../assets/shared/Houses.gdshader). Everything else still has its own paint.

- `RowHouses.webp` holds the half-size paint of both kinds side by side, `RowHouses_MASK.webp` names the material of each spot, `Detail.webp` holds one tile of grain for each of the sixteen materials. Each house says which part of the sheet is its own through its MultiMesh custom data, so the models did not change.
- **Never use a compressed layered sheet** (`2d_array_texture` with VRAM compression). It loads without an error and shows black on the emulator, so it may on cheap phones too. Put the kinds side by side in an ordinary sheet. The grain sheet is layered but not compressed, and that works.
- The game does not export `.png`. Shared sheets are `.webp`.
- To compare, a test launch understands the stops `shared_off`, `shared_on` and `at_x_z_yaw` ([app_probe.gd](../host/app_probe.gd)).

Measured on the emulator, quality Low, 26 December 2026: 57 to 60 FPS with both, at four spots. Paint in memory for one house: 874 KB before, about 370 KB now, or 225 KB with the mask at half its size. The grain is loaded once for everything, at most 786 KB. In the app one house takes about 1.2 MB before and 0.1 MB now. The paints of all 81 kinds of buildings are 88 MB of the app, so that is where the gain is. During the trial both paints are in the app.

Seen side by side: the same from 5 m. At 2 m the wall is a little softer. In rain the shared wall gets dark and wet, the old one does not.

## How the trial works

- Each object keeps its original UV and a smaller copy of its own painting. The script halves and quarters each source side (1024/512 for CityGate, 512/256 for the others); it does not invent a new painting.
- A 256 pixel mask names the substance at each pixel. It is guessed from the full painting and old RMA, so inspect its classifications before any release. Roughness and metal come from the shared substance table in `Substances.gdshaderinc`.
- Sixteen seamless 128 pixel brightness tiles, made from our existing pictures, share one ETC2 texture array. They repeat every 18 cm in world metres. Their effect is only 5%; the original painting supplies the bricks, planks, signs and colour.
- A paint array puts equal-size paintings into layers. UV2.x holds the layer number. Four different houses can join into one mesh and one surface, using the same shader and original UVs. UV2.y holds height for dust.
- The shader samples paint, mask and detail once each. It reads `monsoon_wetness` and accepts the existing `soaked` and `dust` values. Detail fades between 5 and 9 m.
- Glass remains a separate material. A different painting outside the same array requires another material binding and draw group.

## Rebuild and inspect

From the project root:

```sh
sh scripts/tools/mac_check.sh run python3 scripts/tools/shared_build.py assets/tile_house_a/TileHouseA.glb
sh scripts/tools/mac_check.sh run blender -b --factory-startup --python-exit-code 1 -P scripts/tools/shared_merge.py
sh scripts/tools/mac_check.sh run blender -b --factory-startup --python-exit-code 1 -P scripts/tools/shared_preview.py -- Houses
```

The preview command also accepts `CityGate`, `Jeep`, and `TileHouseA`. The four-house joined GLB is `tmp/shared_system/trial_assets/FourHouses_Shared.glb`. It is a copy, never a replacement for game meshes. The check pictures and colour and gradient numbers are under `tmp/shared_system/`; `compare.png` puts the comparisons together. Blender previews copy the paint and detail colour response, but use a simplified roughness and metal response, so they are not a verified Godot frame.

## Decision

Use the half or quarter painting only where the check meets the required sharpness and colour targets at 3 m. Some half-size trials meet the numerical colour and gradient targets, but the visual and memory decisions are in the measured comparison below. No converted object is approved for the game yet. Preserve the full painting where needed. Joining four houses is structurally verified as one mesh surface; draw calls and phone speed are still unmeasured.

The detail array is shared once. Its imported ETC2 payload is about 175 KB. Four houses at 512 pixels use about 699 KB of paint and 175 KB of masks, or 1.05 MB including detail, versus about 3.50 MB for four original paints and RMAs. These are imported file sizes, not a phone GPU memory reading. One isolated 512 pixel object uses about 394 KB including detail, versus 874 KB for its current paint and RMA.

## Changes outside this trial, only after approval

After approval, move `Paint.gdshader` and chosen textures from scratch into `assets/shared/`, then add its final resource path to `SHADERS` in `world/first_look.gd`; bind the approved paint array, mask array and detail array to one cached ShaderMaterial; point the approved set in `scripts/things.gd` or its vehicle loader to the copied mesh. If a body uses the new shader, also allow its path at `scripts/body_weather.gd:22`. No such change is made here.

## Measured comparison

Numbers below use Blender 5.3 renders at 384 pixels, bright daylight, identical camera and light within each comparison. Difference is mean absolute RGB distance on visible object pixels, in 0–255 units. Sharpness is mean neighbouring-pixel gradient on those pixels: shared / today's value. At 60 m the Jeep covers only 113 pixels, so that row has little power to judge quality.

| Copy | Size | 3 m: difference; sharpness | 15 m: difference; sharpness | 60 m: difference; sharpness |
|---|---|---|---|---|
| CityGate | half | 1.10; 2.42 / 2.01 | 2.01; 6.61 / 5.54 | 1.65; 8.55 / 8.39 |
| CityGate | quarter | 1.99; 1.55 / 2.01 | 2.98; 5.53 / 5.54 | 1.48; 9.00 / 8.39 |
| TileHouseA | half | 3.51; 0.95 / 0.95 | 2.77; 10.12 / 8.43 | 1.60; 10.73 / 10.64 |
| TileHouseA | quarter | 6.90; 0.91 / 0.95 | 4.62; 8.98 / 8.43 | 2.51; 11.33 / 10.64 |
| Jeep opaque parts | half | 3.32; 9.45 / 8.60 | 2.27; 15.27 / 15.15 | 2.13; 28.21 / 28.92 |
| Jeep opaque parts | quarter | 5.81; 8.54 / 8.60 | 3.47; 16.07 / 15.15 | 2.40; 27.84 / 28.92 |
| Four joined houses | half | 2.08; 4.05 / 3.75 | 2.22; 7.81 / 7.17 | 1.45; 11.02 / 10.77 |
| Four joined houses | quarter | 3.61; 3.30 / 3.75 | 4.06; 6.49 / 7.17 | 2.17; 11.68 / 10.77 |

| Imported ETC2 payload | Today's paint + RMA | Half paint + mask + shared detail | Quarter paint + mask + shared detail |
|---|---:|---:|---:|
| One 1024 pixel object | 873,944 B | 393,852 B | 262,780 B |
| CityGate (2048 pixel source, 1024 pixel imported today) | 873,944 B | 918,140 B | 393,852 B |
| Four different houses | 3,495,776 B | 1,049,388 B | 525,100 B |

DetailArray costs 175,268 B once per loaded set; its sixteen slices share one sampler. The existing three-channel Grain import is 174,828 B. On TileHouseA half, Grain gave difference 3.51 and gradient 0.96 versus 3.51 and 0.95 with the sixteen-slice array. The array was kept because it gives a distinct fine pattern to each substance for only 440 B more imported payload; its runtime cost on a phone is not yet measured.

The four joined houses are 5,843 triangles in one imported surface, with UV2 layer values preserved. One draw call is expected for that opaque surface; a GPU counter has not confirmed it. CityGate half keeps sharpness but misses the memory goal. Its quarter size misses sharpness. TileHouseA and four houses pass the numerical half-size goals, but their arch and wall paint is visibly softer close up. Jeep half passes the numerical goal. Its glass stays separate from the opaque shared material. The Jeep copied GLB still needs its painted material binding and wheel boundary repair before any live use. The paint remains present in the comparison only. No trial copy is approved for use until these visual and renderer limits are resolved.

Source-file disk sizes for the tested alternatives are below. These count the selected painting, mask and the shared 46,944 B detail strip once; they do not count other unused trial variants kept in scratch.

| Copy | Today's WebP paint + RMA | Half PNG set | Quarter PNG set |
|---|---:|---:|---:|
| CityGate | 4,166,716 B | 1,977,674 B | 584,853 B |
| TileHouseA | 1,072,160 B | 485,813 B | 166,474 B |
| Jeep | 777,478 B | 360,475 B | 133,568 B |
| Four houses | 4,480,740 B | 1,923,850 B | 561,938 B |

The trial shader, imported textures, and copied GLBs are parked in `tmp/shared_system/trial_assets/`. Godot ignores `tmp/`, so they cannot be loaded by the running game at these paths. The ETC2 import and one-surface GLB checks above were made before the files were moved out of `assets/`.
