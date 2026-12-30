# Tools for this game

Checked 2026-12-30 against upstream releases and this tree. The app exports a PCK into React Native with Godot 4.7.2 AAR, Compatibility renderer and arm64-v8a. Costs below are directional; APK bytes, RAM and frame time require a measured build on the budget phone. A native GDExtension needs an Android arm64 library packaged and loaded by this app; a Godot module needs a custom engine/AAR.

| Tool (latest release) | What it does; licence | Already in 4.7 / used here | Android Compatibility and cost | This game; verdict |
|---|---|---|---|---|
| [Godot](https://github.com/godotengine/godot/releases/tag/4.8-stable) 4.8 | Engine; MIT | 4.7.2 AAR used. Built-in MultiMesh, LOD, CPU particles, navigation and Jolt available. | Existing path proven by configuration, phone performance unmeasured here. No new library bytes. | **Use now:** profile and tune current systems first; 4.8 upgrade later, with regression checks. |
| [Effekseer for Godot 4](https://github.com/effekseer/EffekseerForGodot4/releases/tag/1.80.5.1) 1.80.5.1 | Effect authoring/runtime; MIT | No; rain, splashes and vehicle dust use CPUParticles3D. | Android build instructions exist; 4.7 Compatibility through this AAR unconfirmed. Adds native binary, effect assets, particle draw/overdraw and RAM. | **Later:** only if authored effects materially beat simple dust/fire/splash and survive phone profiling. |
| [Voxel Tools](https://github.com/Zylann/godot_voxel/releases/tag/v1.7) v1.7 | Streamed editable voxel terrain; MIT | No; island uses custom ArrayMesh terrain and tile streaming. | GDExtension offers Android arm64; GPU features require compute/Forward+, so unavailable here. Module requires custom engine. CPU mesh/voxel storage and binary add cost. | **No:** replacing a working height/mesh island for editable voxels brings little gain and large migration risk. |
| [Recast Navigation](https://github.com/recastnavigation/recastnavigation/releases/tag/v1.6.0) v1.6.0 | Navmesh baking, Detour path/crowd; zlib | Recast baking is inside Godot; project uses hand-authored footpaths and custom crowd/traffic movement, not NavigationRegion3D. | Built-in baking is renderer independent; no extra binary. Full Detour would need native integration and measured CPU/RAM. | **Later:** trial built-in navmesh on one crowded block, compare with footpath routing; do not add standalone Recast. |
| [meshoptimizer](https://github.com/zeux/meshoptimizer/releases/tag/v1.3) v1.3 | Offline mesh simplification, cache/fetch optimization and gltfpack; MIT | Godot vendors meshoptimizer; our generated GLBs, row meshes and LODs do not explicitly use gltfpack. | Offline preprocessing needs no Android library; may shrink mesh data and vertex work, but atlas/material count still dominates. Test importer support before using compressed glTF extensions. | **Use now:** trial plain optimized GLB/LODs on one repeated prop, check silhouette, size and import. |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics/releases/tag/v5.7.0) v5.7.0 | 3D rigid body/collision engine; MIT | Built into Godot since 4.4; current project has no explicit physics-engine setting, so verify effective default in 4.7. Extension not present. | Built-in works independent of renderer, no extension bytes; simulation RAM/CPU depend on bodies/shapes. | **Use now:** inspect effective backend and profile throwing, vehicles and collision shapes before changing settings. |
| [Terrain3D](https://github.com/TokisanGames/Terrain3D/releases/tag/v1.1.0-stable) v1.1.0 | Sculptable heightmap terrain, texture layers and foliage; MIT | No; custom streamed island terrain, shaders and scatter. | GDExtension; upstream calls mobile experimental and renderer-specific support needs validation on 4.7 Compatibility/AAR. Adds binary, terrain maps, texture RAM and draw work. | **No:** replacing custom streaming/paint is high risk on weak phones. Borrow editor workflow ideas only. |
| [Material Maker](https://github.com/RodZill4/material-maker/releases/tag/1.8) 1.8 | Offline procedural texture authoring and painting; MIT except noted files | No; textures generated/painted by existing scripts and shared district materials. | Offline only: zero APK/runtime cost for the tool; exported images cost storage/VRAM, especially added maps. | **Later:** prototype one rock or wall texture, export into current atlas and 1024/512 limits; keep picture-first workflow. |
| [ozz-animation](https://github.com/guillaumeblanc/ozz-animation/releases/tag/0.17.0) 0.17.0 | Runtime skeletal sampling/blending and offline converters; MIT | No; Godot Skeleton3D/AnimationPlayer and project hero clips are used. | ARM-portable C++ but Godot 4.7 Android binding unconfirmed; custom GDExtension/module and duplicate animation data add size/RAM. | **No:** conversion and rig/socket migration outweigh likely gains until measured animation CPU is a bottleneck. |
| [FastNoiseLite](https://github.com/Auburn/FastNoiseLite/releases/tag/v1.1.1) v1.1.1 | Procedural noise; MIT | Built-in FastNoiseLite is used for cloud NoiseTexture2D in `scripts/weather_manager.gd`. | Built-in works here with no added binary; texture generation costs CPU once and texture RAM, shader sampling costs GPU time. | **Use now:** keep built-in; cache/bake cloud texture if startup shows a cost. |

Sources for integration: [Godot Jolt](https://docs.godotengine.org/en/4.7/tutorials/physics/using_jolt_physics.html), [navigation meshes](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_using_navigationmeshes.html), [Voxel Tools builds](https://github.com/Zylann/godot_voxel/blob/master/doc/source/getting_the_module.md), [Terrain3D release notes](https://github.com/TokisanGames/Terrain3D/releases/tag/v1.1.0-stable), [gltfpack caveats](https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md). Release tags above were checked via upstream GitHub release metadata. No external runtime has been tested in this app.

## Game areas

| Area | Current weakness visible in code/docs | Improvement to try | Effort |
|---|---|---|---|
| Land and textures | Custom terrain shader and streamed tiles; atlas/material pressure | Profile tile/material counts; test one offline optimized terrain mesh and shared paint | Medium |
| Rocks and trees | Generated/placed meshes and far copies need consistent LOD | Simplify source meshes offline, preserve outline and existing handover | Medium |
| Water | Custom `world/water.gd` and shader | Profile fill/transparent overdraw; simplify distant water | Medium |
| Sky and weather | Runtime FastNoiseLite cloud texture, CPU rain/splashes | Cache cloud noise; cap particles by quality and visible area | Low |
| Dust, splash, fire | Several CPUParticles3D emitters | Pool/limit emitters; consider authored effects only after measured need | Low |
| Character and animal animation | Godot hero rigs/clips; many playable animals | Share clips and skeleton resources where compatible; profile skinning | Medium |
| Physics and throwing | Project physics backend not pinned; custom actions | Verify Jolt and measure collision/throw costs and shape complexity | Low |
| Crowds and traffic paths | Custom footpaths and movement | Compare one block with built-in navmesh and bounded agent updates | Medium |
| Frame rate and memory | 22 FPS real-phone report; 60 FPS target; streamed picture memory | Capture per-view CPU/GPU, draw calls, memory and 1% low before replacing systems | Low |
| APK size | Godot AAR plus PCK and assets | Compare GLB/texture size before/after offline optimization; avoid native binaries | Low |
| Missions and tools | Missions and asset generation are custom | Keep deterministic scripts; add lightweight asset-budget checks where gaps are measured | Low |

## Ranked actions

1. Profile the same weak phone/view for CPU, GPU, draw calls, memory, startup and 1% low; fix the largest measured cost using Godot's existing features.
2. Optimize one repeated prop/row GLB offline with meshoptimizer or gltfpack without unsupported extensions; compare import, silhouette, PCK size and frame time.
3. Verify the effective Jolt backend, then trim expensive collision shapes and throwing/vehicle contacts if profiling shows physics time.
4. Cache or bake cloud noise and limit CPU rain, splashes, dust and fire emitters by visibility and quality.
5. Compare one crowded Old City block using built-in NavigationRegion3D against current footpath routing, including agent CPU/RAM and behavior.
6. Audit terrain, rocks, trees and water for material count, transparency, LOD and existing far-copy transitions.
7. Trial Material Maker offline on one atlas-compatible surface; keep only a result that meets texture quality and memory budgets.
