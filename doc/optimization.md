# Optimization

Measure first. Compare the same device, resolution, quality, weather and view. Record frame time, average FPS, 1% low, draw calls and memory. **Every gameplay and menu view on the target budget phone must sustain 60 FPS, a 16.7 ms frame budget, at Low quality.** This includes Old City, other regions, combat, driving, flight, weather and transitions after loading. Record 1% lows and stalls separately. A 60 FPS emulator result does not pass the phone gate; the reported 22 FPS on a real phone is a current failure to investigate, not a new target.

- Draw only what the camera can see. Four steps do it, from cheap to dear:
  1. Behind the camera or beside the picture: skipped by the engine. Keep groups small (62.5 m cells) so whole groups drop out.
  2. Behind a hill or a building: skipped by one hidden shape, `world/cover.gd`. It is always smaller than the real thing. After a change of the map run `scripts/world/island.py`, after a change of a building `scripts/world/cover.py`.
  3. Far away: simple copies, see `world/island.gd`.
  4. Behind something nearer inside the picture: the graphics chip drops these points itself, because solid things are drawn first and from near to far. So use see-through materials and cut-out pictures only where needed.
- The phone renderer (Compatibility) has no deferred or Forward+ lighting, G-buffer, visibility buffer, mesh shaders, TAA or FSR 2. Do not plan with them. A depth pre-pass is off on phones on purpose, their chips do that job themselves.
- Keep `limits/opengl/max_renderable_lights` and `max_lights_per_object` at 2 in `project.godot`. The game has only the sun. At the engine's 32 and 8, every new material carried empty lamp lists into each shader it prepared: a cold start on the Budget_Phone emulator took 79 s, at 2 it took 16 s (2026-12-29). Raise them only together with a real lamp, and time a cold start again. A real phone is not measured yet.
- Fewer materials beat fewer triangles. Share one atlas per district.
- Batch repeated props with MultiMesh, grouped by area so hidden groups are skipped.
- Use LODs and visibility ranges. Check for popping. In the first block things lower than a person end at 65 m, poles at 150 m, people at 90 m, vehicles at 170 m.
- Never `load()` a model while somebody plays. `world/island.gd` reads buildings on another thread and forgets the ones no tile near the player needs. The test state `pictures` shows the picture memory in MB, it must fall again after a trip.
- Import 3D textures as VRAM compressed with mipmaps. Embedded GLB images are discarded, and materials point to the WebP masters.
- Cull back faces on closed meshes.
- Low quality has no sun shadow, three night lights and short grass range. Keep those limits.
- `host/frame_pacing.gd` lowers 3D resolution when FPS drops. Fix the scene before lowering its limits.

## Far copies

Far houses, planes, ships and trees are light copies. They must look like the real model: same outline, same colours, made from the real model by script and never by hand. The far and near version fade into each other. A sudden swap is a fault.

**No sudden change.** By the author's order nothing may jump from soft to sharp in one step while the player walks towards it.

- Houses come into focus. The real house starts with its paint as soft as its light copy and sharpens with every step ([focus.gdshaderinc](../world/focus.gdshaderinc)). Every shader for a building includes that file and reads its paint with `blur`. `_copy_dots()` measures how soft each copy is, so a new building needs no setting.
- Trees are woven in pixel by pixel (`handover` and `weave` in `Canopy.gdshaderinc`). Houses do not do that, because leaving out pixels on large walls is slow on phones.
- Small things (benches, fences, lamps, pots) grow from their own origin over the last 15 % of their reach, fences and railings only rise so the row stays closed, marks on the road come in dot by dot. [fade.gd](../scripts/fade.gd) makes the fading twin of a prop paint, `Fade.gdshader` draws it. Things joined to one mesh carry the way from their own origin in `CUSTOM0`, so each one still goes by itself. The group is hidden only after the last of its things.
- To check: stops `at_x_z_yaw` in steps of 4 to 6 m towards the object, front and back, pictures side by side.
- `PROJECTION_MATRIX[1][1]` is negative in this renderer. Use `abs()`.

## Rules for every phone

These hold for all changes. The game must run on phones with little memory, not only on new ones.

- **Never set `scaling_3d_scale`, and no glow or Environment adjustments together with 3D MSAA.** With MSAA they leak a picture buffer in every frame on Android (Godot 4.7, issue 126228). It used 3.4 GB in two minutes on a Realme C21Y and closed the game. `MainActivity.renderPixels` makes the picture smaller instead, and the screen hardware stretches it for free.
- Low has no MSAA. Medium and High use MSAA at full scale only.
- Pictures are limited when they are imported (`process/size_limit`): colour 1024, `_RMA` 512, for bodies 256. The source files stay large. A new model gets the same limits.
- `scripts/world/budget.py` must pass after every change to the island.
- Below 2.5 GB of memory, or when Android says memory is short, the island keeps fewer real things (`island.keep_less`).
- A crash report names the thread that crashed (`CrashNote.java`). Ask for the report from the phone first, then look for a cause.

## Joined street houses

A `terrace_` building in the island data is only a block of ground. `_row_houses()` in [island.gd](../world/island.gd) fills it with houses of natural size, each side facing its lane. The real houses, their light copies on the skyline and the solid walls all come from that one list, so they always agree.

- Near the player they are `TileHouseA_Row` and `ShopHouse_Row`: the same UV and paint as the full houses with 291 and 345 triangles. [row_houses.py](../scripts/models/row_houses.py) makes them from the full models. Run it again after changing one of those.
- `ROW_REACH` is how far they are real. Rows deep inside a block have only the light copy.
- A light copy without a real house must have 0 in the alpha of its colour. Only copies with a real house lie 2 m deeper. A long wall without one used to hide the head of whoever stood in front of it.
- `join_near()` draws hand-placed neighbours of one kind together.
- Lanes use `Lane.gdshader`, which wears away at the rim. Roads use `Road.gdshader`. Both share `Road.gdshaderinc`.
