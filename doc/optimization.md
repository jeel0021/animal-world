# Optimization

Measure first. Compare the same device, resolution, quality, weather and view. Record frame time, average FPS, 1% low, draw calls and memory. The budget is 33 ms a frame on a low-end phone and 16.7 ms on a mid-range one.

- Fewer materials beat fewer triangles. Share one atlas per district.
- Batch repeated props with MultiMesh, grouped by area so hidden groups are skipped.
- Use LODs and visibility ranges. Check for popping.
- Import 3D textures as VRAM compressed with mipmaps. Embedded GLB images are discarded, and materials point to the WebP masters.
- Cull back faces on closed meshes.
- Low quality has no sun shadow, three night lights and short grass range. Keep those limits.
- `host/frame_pacing.gd` lowers 3D resolution when FPS drops. Fix the scene before lowering its limits.
