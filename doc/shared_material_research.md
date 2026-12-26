# Shared material research

25 December 2026. These are engine documentation findings; phone performance remains unverified.

| Method | Decision for this game |
|---|---|
| Trim sheets | Good for repeated house edges, but existing paintings must stay until an approved sheet exists. |
| Master and layered materials | A single substance table supplies roughness, metal, grain strength and wet darkening. Masks choose entries. Unreal documents the same parameter and mask pattern. |
| Channel packing | Tiger's existing grain packs three signals. The new trial uses a texture array because it needs a different tile per substance. Compare its visible gain against its 700 KB ETC2 cost before adopting it. |
| Texture arrays | Godot 4.7 imports a horizontal strip as `CompressedTexture2DArray`. Four 512² paintings and four 256² masks imported successfully. All layers in an array have one size and format. Godot produced ETC2 files for Compatibility/Android. |
| Mesh joining | Original UV and each object's array-layer index survive joining. Four house Body meshes imported as one GLB mesh with one surface. GPU draw-call count still needs a device measurement. |
| MultiMesh | Repeats the same mesh; different house shapes need a joined mesh. Custom data exists, with 16-bit components in Compatibility. |
| Per-instance uniforms | Scalars and vectors can vary per node, but textures cannot. An array layer number can vary; the array itself is a material binding. |
| Wetness and dust | Read the existing global rain value and existing body values. No new weather state. |
| Compression | Compatibility uses ETC2 on Android for VRAM-compressed imports. High-quality ASTC import is not available in Compatibility. Mipmaps cost about a third more payload but reduce distant shimmer. |

The exact texture-unit limit of the weakest target phone was not verified. The proposed shader uses three samplers and one read from each. A real phone must verify render cost, first-use shader freeze, GPU memory, and culling behavior. No named shipped game's exact material layout was verified; the references describe engine workflows.

Sources: [Godot ResourceImporterLayeredTexture](https://docs.godotengine.org/en/stable/classes/class_resourceimporterlayeredtexture.html), [Godot Texture2DArray](https://docs.godotengine.org/en/stable/classes/class_texture2darray.html), [Godot Shading language](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/shading_language.html), [Godot MultiMesh](https://docs.godotengine.org/en/stable/classes/class_multimesh.html), [Godot Importing images](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_images.html), [Unreal Material Instances](https://dev.epicgames.com/documentation/unreal-engine/instanced-materials-in-unreal-engine), [Unreal Layering Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/layering-materials-in-unreal-engine).
