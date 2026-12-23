# Optimization

Measure first. Compare the same device, resolution, quality, weather and view. Record frame time, average FPS, 1% low, draw calls and memory. The budget is 33 ms a frame on a low-end phone and 16.7 ms on a mid-range one.

- Draw only what the camera can see. Four steps do it, from cheap to dear:
  1. Behind the camera or beside the picture: skipped by the engine. Keep groups small (62.5 m cells) so whole groups drop out.
  2. Behind a hill or a building: skipped by one hidden shape, `world/cover.gd`. It is always smaller than the real thing. After a change of the map run `scripts/world/island.py`, after a change of a building `scripts/world/cover.py`.
  3. Far away: simple copies, see `world/island.gd`.
  4. Behind something nearer inside the picture: the graphics chip drops these points itself, because solid things are drawn first and from near to far. So use see-through materials and cut-out pictures only where needed.
- The phone renderer (Compatibility) has no deferred or Forward+ lighting, G-buffer, visibility buffer, mesh shaders, TAA or FSR 2. Do not plan with them. A depth pre-pass is off on phones on purpose, their chips do that job themselves.
- Fewer materials beat fewer triangles. Share one atlas per district.
- Batch repeated props with MultiMesh, grouped by area so hidden groups are skipped.
- Use LODs and visibility ranges. Check for popping. In the first block things lower than a person end at 65 m, poles at 150 m, people at 90 m, vehicles at 170 m.
- Never `load()` a model while somebody plays. `world/island.gd` reads buildings on another thread and forgets the ones no tile near the player needs. The test state `pictures` shows the picture memory in MB, it must fall again after a trip.
- Import 3D textures as VRAM compressed with mipmaps. Embedded GLB images are discarded, and materials point to the WebP masters.
- Cull back faces on closed meshes.
- Low quality has no sun shadow, three night lights and short grass range. Keep those limits.
- `host/frame_pacing.gd` lowers 3D resolution when FPS drops. Fix the scene before lowering its limits.
