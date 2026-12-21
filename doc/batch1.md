# Jungle City · Batch 1 review

Open [Tiger](../blender/species_tiger/Tiger.blend) or [Tigress](../blender/species_tiger/Tigress.blend). Both start in the A-pose. Select JungleRig and choose a clip in the Action Editor. The editable files contain packed images. The ten local Cycles views are in `build/{Tiger,Tigress}_{front,side,back,roar,seated}.png`.

The [face comparison](../build/face_comparison.png) shows Tiger on the left and Tigress on the right. The previews are local and ignored by Git.

## Visual revision

Both characters stand 1.80 m tall. In the A-pose the shirt mesh spans 548.5 mm on Tiger and 438.8 mm on Tigress, excluding the sleeves. Muzzle widths are 284 and 248.5 mm respectively. Tigress has a tapered waist, slimmer upper arms, smaller paws, a slimmer curled tail, a narrower jaw, finer brows and short lashes. Her plaid is tied at the neck. Tiger keeps the long drape.

Both variants use rounded sleeves and ears, fuller cheek ruffs, graded elbow weights, softer toe and ankle profiles and a tail opening below the belt. The rear shirt UVs run across the spine and the skull UVs avoid the pinched stripe tips. Curved thigh panels replace the deep box pockets. The hip influence now increases up the thigh.

## Shared skeleton

[JungleRig](../blender/char_rig/JungleRig.blend) is the master. All twelve GLBs carry an identical 49-joint snapshot, including the four sockets. Files are self-contained. Editing the master does not automatically update the copies. For future modules reuse this armature and bind by bone name. Compare the ordered joint names, parents, rest transforms in [rest.json](../assets/char_rig/rest.json) and inverse bind matrices against JungleRig.glb before accepting an export. Keep one skeleton per character when combining modules.

Blender uses metres, +Z up and −Y forward. glTF uses +Y up and +Z forward. In Godot a controller using −Z forward may need a 180° visual yaw. Root is at the ground origin. The right paw is on the character's anatomical right. Rest socket positions are in glTF metres.

| Bone | Parent | X, Y, Z |
|---|---|---|
| Socket_HandR | HandR | −0.590, 0.724, 0.050 |
| Socket_Head | Head | 0, 1.800, 0 |
| Socket_Back | Chest | 0, 1.230, −0.144 |
| Socket_Hip | Hips | 0.200, 0.884, 0 |

Use unit bone scales at rest across species. The existing hip, knee, ankle and shoulder heights are 0.840, 0.469, 0.116 and 1.275 m. For Sloth Bear widen the torso, lower the visual waist and extend the coat over the thighs for a shorter-legged silhouette. For Chital narrow the torso, bind hooves to Foot and Toes and parent antlers to Head. Keep the wrist and ankle rings, seat pivot, head attachment and hand reach fixed. Actual limb shortening would require pose compensation and new fit tests. Neither species was modelled.

## Assets

Each row maps `blender/<folder>/<name>.blend` to `assets/<folder>/<name>.glb`. Use one assembled tiger for inspection. The reference bodies in the master and motion library are for skin binding and should not be added to a dressed character.

| Folder | Names | Triangles per GLB |
|---|---|---:|
| char_rig | JungleRig | 1,328 |
| char_anims | JungleMotion | 1,424 |
| char_bodies | TigerBody, TigressBody | 1,424 |
| char_clothing | TigerWorkwear, TigressWorkwear | 1,832 |
| char_accessories | MechanicAccessories / JadeAccessories | 384 / 500 |
| char_eyes | AmberEyes, AmberEyesF | 32 |
| species_tiger | Tiger / Tigress | 7,316 / 7,496 |

Each assembled character has 29 mesh objects. The visible neck, forearms and ankles contribute 580 triangles. Omit the 844 triangles in BaseTorso, BaseUpperArm and BaseLeg under the opaque workwear. The species meshes contribute 4,488 triangles for Tiger and 4,552 for Tigress across Skull, Muzzle, ears, brows, cheek ruffs, tail, paw hands and feet. Clothing, belt, gamcha and eyes account for the rest. Wrists and ankles each use twelve-vertex mating rings. Shoes remain optional future replacements. JungleRig retains its original reference mesh. Use the revised body modules for the updated ankles.

## Materials

Sheet 01 distinguishes the two default outfits by colour. Tiger wears mustard over slate with Bengal_Workshop. Tigress wears jade teal over sunflower mustard with Bengal_Jade. Tigress has a honey coat with softer espresso stripes, a vermilion plaid and jade eyes. Tiger has a deeper orange coat, dark stripes, red plaid and amber eyes. The alternate materials share the same atlas layout. Keep both palettes available to every player. No ability or customization rules depend on the materials.

The GLBs carry the complete opaque materials. Lossless WebP is the artwork master. Each dressed GLB embeds its own coat and clothing atlas plus its eye texture as PNG. All twelve GLBs use PNG internally. No WebP extension is required. The standalone modules duplicate artwork for portability. Package only the required pieces in the game. The material JSON files record the exported settings and relative texture references for editing. They are descriptive files. Tint masks are supplied separately for future integration. Sample masks as linear data with the corresponding base UVs.

| File under assets/ | Pixels | Usage |
|---|---|---|
| species_tiger/textures/Bengal_Workshop.webp | 1024 × 1024 | sRGB fur, paw, mouth, shirt, cargo, belt and plaid trim regions |
| species_tiger/textures/Bengal_Jade.webp | 1024 × 1024 | Tigress default with jade twill, sunflower canvas and espresso leather |
| char_fur_patterns/textures/fur_masks.webp | 512 × 512 | R orange coat, G stripes, B cream fur. Restrict to fur meshes. |
| char_eyes/textures/Amber.webp | 512 × 512 | Tiger iris and highlights |
| char_eyes/textures/Jade.webp | 512 × 512 | Tigress iris and highlights |
| char_fur_patterns/textures/JadeFurMask.webp | 512 × 512 | Tigress coat, stripe and cream channels |
| char_eyes/textures/IrisMask.webp | 512 × 512 | R iris, G pupil, B catchlight |

## Motion

JungleMotion and both complete characters contain the same twelve in-place clips at 24 fps. The table gives playback policy for import. glTF does not enforce looping. Keep the world translation and jump arc in the controller.

| Clip | Duration in frames | Playback |
|---|---:|---|
| idle | 72 | Loop, includes blink |
| walk | 28 | Loop |
| run | 20 | Loop |
| sprint | 16 | Loop |
| jump_start | 10 | Once |
| jump_air | 16 | Once, hold if airborne |
| jump_land | 10 | Once |
| drive_bike | 48 | Loop |
| drive_auto | 48 | Loop |
| enter_exit | 40 | First half enters, second half exits |
| emote_roar | 48 | Once, raised bent arms, angled brows, narrowed eyes, curved tongue and articulated jaw |
| emote_wave | 48 | Once |

## Author review pending

Blender 5.3.1 reopened all twelve sources and reimported all twelve GLBs. Mesh triangle counts agreed. Every skin matches the master joint order, parent hierarchy, inverse bind matrices and the local rest transforms in rest.json. Bone scales are unity at rest within 0.00001. Blink and roar use animated eye compression. The two assembled GLBs and JungleMotion have identical animation samples. Only emote_roar changed relative to c01d868.

Reviewed front, side, back, seated and roar renders plus face close-ups. Stylized contours still show facets at close range. The pocket panels and muzzle use overlapping surfaces. Static previews cannot rule out clipping during transitions. The seated pose uses drive_auto without a seat or handlebars. Palette selection, tint masks, controller orientation, foot contact, vehicle fit, Godot, LODs, Android and performance remain unverified. No handoff yet.
