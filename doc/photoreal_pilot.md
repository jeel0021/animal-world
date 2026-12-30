# Budget-phone realism pilot

## Decision

Aim for a convincing photographic *impression* at normal gameplay distance on a budget Android phone. A desktop Unreal showcase across the open world is not a credible target for the present Compatibility renderer or the existing phone budget. Unreal's own Lumen-on-mobile path is experimental and limited to high-end Android devices using its desktop renderer [1]. Godot Compatibility supports conventional materials, reflection probes, baked lightmaps and SSAO, but not screen-space reflections or real-time GI [2]. None of those missing features fixes a wrong silhouette or stretched paint.

The author-approved visual benchmark is [Old City visual target](../concept/quality_target_old_city.webp). It is a generated target image, not an in-app result. Compare the same camera composition and judge the building recesses, paving variation, material clarity and Tiger's readability separately; do not infer frame rate from the picture.

This is a feasibility decision, not a claim that the pilot already looks realistic or meets frame time on a physical phone.

## Live baseline, 2026-12-28

The installed app was opened on the Android 11 **Budget_Phone emulator** at 1600 × 720. From the Old City spawn, the front, side and back of Tiger and the surrounding square were inspected in daylight. The concept reference has recessed shops, varied paving and strong depth cues. The in-app view instead shows visibly repeated paving, facades that read as broad painted planes, and softness across nearby assets. Tiger's shape and face read at this distance, but his coat and face detail are reduced by the displayed size and image softness. Correcting tiny fur detail first would have little effect on this gameplay view. The first art trial should address one shop front's depth and UVs, paving variation and contact, then the Tiger silhouette/paint at a closer camera position.

The FPS label varied between 15 and 39 while the emulator was loading and the camera was turned. This is **not** a stable benchmark and does not predict performance on a physical budget phone. No rain or night comparison, frame-time capture or real-phone result was taken. The temporary front-facing screenshot was cleared with build scratch.

**First material trial:** A temporary Old City paving shader rotated each 4 m tile and varied its large-scale brightness while retaining wetness response. The app built successfully and the installed APK was viewed in the same spawn direction on the directly started Budget_Phone AVD. The paving still read as one repeated flat picture and the scene remained soft. The trial was rejected and removed; there is no justification yet for its extra shader and startup cost. Its temporary screenshot was cleared with build scratch. The first accepted change should instead correct one close shop-front mesh and its UVs against measured guide views, then revisit paving with multiple authored variants or geometry only if a matched in-app comparison shows a gain.

The [Infinigen Old City cobble trial](infinigen_material_trial.md) also failed its visual gate on the Budget_Phone emulator. Its source map and in-app candidate image are retained in that report; the game material change was reverted.

**ShopHouse source check:** `scripts/tools/repaint.py guide` produced a five-view, 65-pixel-per-metre guide from the current `ShopHouse.glb` and paint at `tmp/realism/shop_house/`. The source is already detailed when viewed flat, including shutters, balcony wood and chipped plaster. This strengthens the case that simply generating a sharper colour sheet is unlikely to solve the in-game view. First compare a close in-app shot with this guide, then measure actual facade relief and UV distortion. The guide was run with Blender's bundled Python, which already includes NumPy; system `python3` lacks NumPy. No new Python package was installed.

**Uncommitted native experiment:** `sh scripts/tools/native_asset_audit.sh assets/shop_house/ShopHouse.glb` imports the asset through Godot, exports its triangles in GDScript and measures 3D area and UV area in a small C++ executable. The native report is checked against Godot's triangle count. ShopHouse has 676 textured triangles, none with zero UV area. At a 1024-square atlas, 93.8% of its triangle surface area measures below 64 texture pixels per metre; that includes less-visible faces and is an audit signal, not a visual pass/fail. Tiger has 5,034 imported triangles, with 308 zero-UV triangles covering about 0.21 m² of 4.10 m² total surface. The location and purpose of those triangles still need inspection before treating them as faults. Reports are written only to `tmp/` and the C++ tool is build-time only. This does not yet replace Blender's Python asset builders or change the APK.

## Trial scene

- **Hero:** Tiger in the current suit, using the existing 77-bone rig, clips and one-material character budget. Preserve the rig names and animation contract. Inspect face, muzzle, ears, coat edges, hands and feet in motion before considering fine fur or fabric detail. Current body is 5,010 triangles with a 1024 colour atlas and 512 RMA source; phone import limits still apply.
- **Place:** the Old City square and the first stretch of bazaar visible from the spawn. One fixed walking route and fixed camera stops, with the same framing in sun, rain and night. This includes nearby shop houses, street and paving, foliage, wires, props, people and a vehicle. It is a representative *sample*, not a new quality setting for the entire island.
- **Baseline:** capture the current APK on the target budget phone at Low. Record screenshots, resolution, average FPS, 1% low, frame time, draw calls and peak memory for the same route and weather. Existing emulator results and the 2026-12-23 phone report do not establish this build's current phone headroom.

## Order of work

1. Compare the game's actual screenshots with the approved Tiger and Old City pictures at matched camera angles. Record the five most visible mismatches in shape, scale, UV placement, colour and light. A concept image is a target, not proof of an in-game result.
2. Correct Tiger's visible silhouette and UV faults on the existing rig. Use measured guides and all required views. Paint albedo without directional lighting; derive roughness and metal values from the surface type. Add normal/height detail only if it survives import and improves the phone image. Rebuild, run the hero quality checks and inspect poses and four angles.
3. Fix one near shop front, its ground contact and one representative prop before changing the whole district. Real geometry carries large edges and recesses; texture carries fine wear. Bake onto final UVs and run the existing checks. Reject a candidate if source views leave more than 1% of visible paint unseen, as in the BeachCafe trial.
4. Tune the scene as a whole: exposure, sun/sky balance, material response and atmospheric depth for day, rain and night. Keep one lighting vocabulary across hero, buildings and ground. Do not add expensive effects to conceal asset faults.
5. Compare identical in-app views against baseline on the budget phone. Accept only if shape and paint improve visibly at gameplay distance, the walking view remains stable, and the 16.7 ms frame and memory budgets hold. If not, reduce texture/material/shadow cost or revert the candidate.

## Constraints and stop conditions

- Keep Compatibility and Low-quality limits during this experiment. Do not assume Lumen, Nanite, screen-space reflections, TAA or real-time GI are available.
- Keep one material for Tiger and reuse district materials where possible. At normal camera distance, silhouette, correct UVs and contact lighting have priority over tiny texture detail.
- Keep candidates separate until verified. The BeachCafe repaint produced 8% unseen texels and visible bake artifacts, so it did not replace the approved asset.
- A single attractive still does not pass. Tiger must animate and the scene must hold up from multiple positions and in all three weather/light states on the actual phone.
- If the current phone has no performance or memory headroom, the pilot can still improve art quality by replacing weak assets within the same cost; do not raise the budget without a measured trade-off.

## Native code and repository size

The Android app already combines React Native/Hermes with an embedded Godot game and a Java host/plugin bridge. A JSI module can reduce JavaScript-to-native call overhead for frequent data exchange, but it does not change Godot's renderer or make a surface photorealistic. Use C/C++ through a narrow Godot or app-native extension only after profiling identifies a CPU or bridge bottleneck that existing Java/GDScript cannot meet. Objective-C/Objective-C++ is relevant to a future iOS host, not to Android image quality. Keep any such package isolated with a measurable before/after cost.

Repository files measured locally: 175 tracked Python scripts total about 2.5 MB; tracked Blender sources total about 394 MB; tracked assets about 213 MB; `.git` is about 3.4 GB, while ignored `build/` is about 1.3 GB on disk. Python is a *build-time* tool here, notably for Blender asset generation, not a Python runtime dependency shipped in the Android app. Replacing these scripts with C++ would not materially shrink the repository and would put the reproducible asset builders at risk. If repository transfer or disk size is the problem, measure large Git objects and generated files first, then decide on LFS, history handling or build cleanup separately. Do not rewrite history or delete source assets as part of the realism pilot.

## Sources

1. Epic, [Lumen on Mobile](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-lumen-global-illumination-on-mobile-in-unreal-engine).
2. Godot, [Overview of renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html).
3. Project [optimization](optimization.md), [asset workflow](workflow.md), [hero](hero.md), [status](status.md), and [Old City scene](../world/old_city.gd).
