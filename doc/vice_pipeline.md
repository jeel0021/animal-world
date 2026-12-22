# Shared character shells · Loop 0

The Tiger pair now uses its own atlas layout and builder. See [vice_comparison](vice_comparison.md). The map below applies to BaseM and BaseF only.

Review [the Tiger pair](../concept/images/stylized_tiger_pair.webp) against the latest riding and formalwear references. The 1536 × 1024 concept keeps Bengal faces, bare paws and tails. Both wear ivory tailoring with gold embroidery. Tiger has broader shoulders and a crimson pocket square. Tigress has a narrower waist, jade scarf and green piping. The referenced warrior sheet was unavailable. Sheet 01 and the author's written notes informed the design.

## Source and exports

Open `blender/char_vice_base/char_vice_base.blend`. BaseM is visible. Hide it and show BaseF in the Outliner, switching render visibility too. Both occupy the same origin on one JungleRig. Blender uses Z up and −Y forward. Exports use metres, +Y up and +Z forward.

| In assets/char_vice_base/ | Triangles | Skinned meshes | Primitives | Material slots | Embedded image |
|---|---:|---:|---:|---:|---|
| BaseM.glb | 2,460 | 1 | 1 | 1 | UV_Check PNG 1024 × 1024 |
| BaseF.glb | 2,460 | 1 | 1 | 1 | UV_Check PNG 1024 × 1024 |

These are body and clothing shells through the neck, including hands and feet. The jacket flares over the hips. The sleeves join at the elbows. Fitted parts share one mesh with multiple closed islands. Species heads, tails, final painted outfits and gameplay integration await approval.

## Shared pixel map

[vice_uv_template.webp](../concept/images/vice_uv_template.webp) and [stylized_uv_template.webp](../concept/images/stylized_uv_template.webp) are byte-identical guides. All three concept masters use lossless VP8L. The image-generated swatches illustrate paint subjects. Replace the entire cell interior including its label when painting. Use the mesh wireframe for seams. For the suit, paint the lapels and coat over the shirt regions and extend cuff fabric across the forearm region.

Every cell below is 240 × 240 px. Column and row headers give the top-left pixel in the 1024 × 1024 guide. X increases right and Y down. Gutters are 16 px between cells and 8 px around the outside.

| Y / X | 8 | 264 | 520 | 776 |
|---:|---|---|---|---|
| 8 | Mirrored half face | Muzzle | Outer / inner ear | Iris and catchlight |
| 264 | Shirt front | Shirt back | Upper sleeve | Forearm / watch |
| 520 | Pants front | Pants back | Palm | Hand back |
| 776 | Body fur / neck | Tail | Foot upper / sole | Scarf / trim |

Subregions use local pixel offsets with exclusive ends. The upper and lower sleeves each split front/back at x=120. Pants use y=0–56 for hips and y=56–240 for legs, split at x=120 with character right first. Paw charts use y=0–162 for hands and y=162–240 for thumbs. Feet split upper and sole at x=120. Neck uses the first 120 × 180 of body fur. Opposite arms, hands and feet intentionally share paint, so a watch repeats on both wrists. Leave room for dilation at island boundaries. Leg and foot checks show nonuniform texel density. Test fine embroidery against the actual UVs before final painting.

Optional future 256 × 256 linear mask uses R roughness, G metallic and B ambient occlusion. Proposed roughness values are fur 0.91, cloth 0.87, leather 0.58, metal 0.32 and eyes 0.09. Metallic is 0.84 on metal and zero elsewhere. No mask shipped.

## Verification

Blender 5.3.1 reopened the source and reimported both exports. All 4,740 face-corner UVs match between shells. Faces stay inside their regions, mesh edges are manifold and source weights sum to one within 0.00001. Both skins match rest.json in order, names, parents, translations and rotations for all 49 joints. Scale deviation is below 0.00001. Inverse bind matrices match JungleRig.glb byte for byte. Socket_HandR, Socket_Head, Socket_Back and Socket_Hip retain their rest transforms.

All channel targets in the 12 JungleMotion clips resolve by joint name. Neither export duplicates clips. Cycles previews in ignored build/ show the UV overlay, A-pose and drive_bike frame 12 in vice_loop0_uv.png, plus drive_auto frame 12 in vice_loop0_auto.png. The hem follows the thighs with some compression at the seated hip. Other frames, vehicle contact and clipping throughout motion remain unchecked.

One primitive is a single submission candidate per pass. Actual draw calls, Godot playback, Android emulator performance and Realme C21Y remain unverified. No runtime files changed.
