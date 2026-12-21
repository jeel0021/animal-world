# Batch 3 · Sloth Bear and Chital

Four Blender characters are ready for author review against [Sheet 01](../concept/images/01_characters_hero.png). The assembled GLBs contain the shared rig, clothing, species parts, eyes and animations. All four crowns measure 1.800 m in the rest pose.

| Character | Folder | Triangles | Shirt width | Muzzle width | GLB bytes |
|---|---|---:|---:|---:|---:|
| Bear | species_bear | 7,546 | 633.6 mm | 262 mm | 2,951,932 |
| SheBear | species_bear | 7,846 | 517.8 mm | 226 mm | 2,996,968 |
| Stag | species_deer | 6,638 | 463.5 mm | 180 mm | 2,886,532 |
| Doe | species_deer | 6,490 | 362.0 mm | 160 mm | 2,902,320 |

Each row maps to `blender/<folder>/<character>.blend`, `assets/<folder>/<character>.glb` and `assets/<folder>/materials/<character>.json`. Shirt width excludes sleeves. Triangles include the stag's removable antlers where applicable.

## Design and fitting

- Bear has charcoal fur, broad cheek tufts and a heavy muzzle. SheBear has chocolate fur, a narrower jaw, lighter inner ears, finer brows, lashes and brass studs. Both have round ears reaching 1.814 m, a cream chest V, claws and a stub tail. The shirt extends to 0.811 m above ground, 54 mm lower than the deer shirt. The visual waist moves down while the seat, knees, ankles and grips stay fixed.
- Stag has a cinnamon coat, ivory spots and branching antlers. The separate `Antlers` object is parented directly to `Head`. Hide or remove that object alone. Its tips reach 2.0145 m at rest. Doe has a lighter honey coat, softer spots, a narrower face, more outward ears, lashes and brass studs. Both use short white-tipped tails. Each split hoof uses only its matching Foot and Toes joints.
- The defaults pair amber eyes and mustard over slate with the male variants, jade eyes and teal over mustard with the female variants. Both use plaid gamchas and the existing mechanic workwear design. These are visual defaults. Keep both palettes selectable with equal abilities when integrating. No selection logic is included.
- Each folder carries the same original 1024 × 1024 Fauna atlas and 512 × 512 Amber and Jade eye masters. All six files in `textures/` have lossless WebP VP8L headers. Each GLB embeds **two PNGs**, Fauna and its selected eyes. The four columns of Fauna run left to right, starting at the top with charcoal, chocolate, tan and ivory. Row two holds plain and spotted stag and doe coats. Row three holds nose, hoof, antler and ear materials. Row four holds the workwear and plaid. The JSON files describe defaults for editing.

## Checks

Blender 5.3.1 on macOS reopened the packed sources and reimported all four GLBs with importer bone display meshes disabled. Source and reimport triangle counts agreed. The ordered 49 joints and inverse bind matrix bytes matched [JungleRig](../assets/char_rig/JungleRig.glb). Parent names, translations and rotations matched [rest.json](../assets/char_rig/rest.json). Rest scales matched the master and were within 0.00001 of unity. Skin weights summed to one within 0.0001.

Blender uses metres, +Z up and −Y forward. glTF uses +Y up and +Z forward. Reimported rest socket positions agreed within 0.01 mm after axis conversion.

| Socket | glTF X, Y, Z in metres |
|---|---|
| Socket_HandR | −0.590, 0.724, 0.050 |
| Socket_Head | 0, 1.800, 0 |
| Socket_Back | 0, 1.230, −0.144 |
| Socket_Hip | 0.200, 0.884, 0 |

All 12 clips matched JungleMotion by clip, bone, target property, interpolation, sample times and values. Follow the [Batch 1 clip and loop table](batch1.md#motion). Blender evaluated the start, midpoint and end of each reimported clip. All mesh bounds were finite and within 4 m of the origin on each axis across 144 sampled poses.

## Review limits

Local Cycles previews are in ignored `build/<character>_{front,side,back,seated,face}.png`. Open [bear faces](../build/Bear_comparison.png) or [deer faces](../build/Deer_comparison.png). The seated views use drive_auto frame 12 without a vehicle. Sheet 01 is an illustrated guide. Low-poly contours, layered cheek tufts and clothing overlaps remain visible up close. The scarf partly covers SheBear’s V. Sampled bounds do not establish clearance during transitions, grip alignment or hoof contact. Godot import, runtime animation, equipment and vehicle fit, Android, Realme C21Y and performance remain unverified. Await author review.
