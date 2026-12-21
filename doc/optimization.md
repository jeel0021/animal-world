# Optimization

Measure first. Compare the same device, resolution, preset, mood and route. Record frame time, average FPS, 1% low, draw calls and memory. Budget 16.67 ms for 60 FPS and 33.33 ms for 30 FPS.

Separate main, shadow and reflection passes. Object-group counts overlap those passes. Use projected size for LOD, spatial MultiMesh batches for repeated meshes and pooling for frequent spawns when profiling shows allocation cost. Check for popping and lost shadows.

Compare Low, Medium and High separately. Low skips planar reflection and sun shadows and limits grass to 12 m. Check the visual cost before accepting a faster preset.

Gemini Helium owns optimization → Godot → Android testing under the rebuild plan in [AGENTS.md](../AGENTS.md).
