# Jungle City material and fit review

Baseline `90e0e01`. This report supersedes the material and triangle figures in the first three batch reports. The only Batch 4 change is the auto canopy.

## Surface response

Values are roughness / metallic. The old tiger family and all eyes used 0.72 / 0. Bear and deer coats, clothing and hardware used 0.79 / 0. All Town and Grove slots used 0.84 / 0.

| Surface | Before | Now |
|---|---|---|
| Fur, skin and chest V | 0.72 or 0.79 / 0 | 0.91 / 0 |
| Shirt, cargo and gamcha | 0.72 or 0.79 / 0 | 0.87 / 0 |
| Leather, claws, antlers and hooves | 0.72 or 0.79 / 0 | 0.58 / 0 |
| Buckles, tools and studs | 0.72 or 0.79 / 0 | 0.32 / 0.84 |
| Amber and Jade eyes | 0.72 / 0 | 0.09 / 0 |
| Plaster, masonry and dirt | 0.84 / 0 | 0.91 / 0 |
| Turf, foliage, bark and rocks | 0.84 / 0 | 0.92 / 0 |
| Rubber | 0.84 / 0 | 0.89 / 0 |
| Wood, plastic and canvas | 0.84 / 0 | 0.56 / 0 |
| Painted metal and signs | 0.84 / 0 | 0.39 / 0.13 |
| Steel and tin | 0.84 / 0 | 0.33 / 0.82 |
| LampGlass | 0.84 / 0 | 0.10 / 0 |
| RoadSurface | 0.84 / 0 | 0.90 / 0 |

The 512 and 1024 px masters use lossless VP8L WebP. GLBs embed PNG. Slots reuse the kit atlas. Independent GLBs still embed their own copies. Shared swatches carry warm and cool shading and soft edge darkening. This approximates depth around collars, pockets and eaves. It is not a per-object occlusion bake.

Blender 5.3.1 reopened the packed sources and imported 29 GLBs into empty scenes. Triangle totals matched the GLBs. Source roughness, metallic, colour multipliers and separate alpha inputs matched exported factors within 0.00001. The auto keeps its existing tint factors and 0.24 glass alpha. Check these against its materials.json after future Blender exports. The new Batches 1–3 PNGs matched decoded masters in RGB. LampGlass retains emission strength 3 and 12 triangles. All nine asphalt pieces retain their original RoadSurface triangle counts.

## Characters

| Character | Triangles before → after | Mesh primitives before → after |
|---|---:|---:|
| Tiger | 7316 → 7316 | 29 → 31 |
| Tigress | 7496 → 7496 | 29 → 31 |
| Bear | 7546 → 7520 | 33 → 35 |
| SheBear | 7846 → 7820 | 34 → 36 |
| Stag | 6638 → 6638 | 32 → 36 |
| Doe | 6490 → 6490 | 32 → 36 |

Both bears have a contoured V inside a shortened placket. Two interfering buttons were removed and the SheBear gamcha shifted aside. Existing body shapes, fur palettes and eye colours remain distinct. At night the clothing colours read more clearly than the smaller facial differences.

All 16 skinned exports retain the 49 joints, rest.json order, hierarchy, translation, rotation, unit scales and original inverse bind bytes. Reimported Socket_HandR, Socket_Head, Socket_Back and Socket_Hip were within 0.01 mm of the Batch 1 positions. The six characters and JungleMotion share all 12 clips. Only Tail0–Tail7 channels in drive_bike and drive_auto changed. The tiger tail seam follows Tail0 instead of partly following the hips.

The bike tail rises above the saddle. The auto tail exits beside the backrest. The yellow canopy edge now runs behind the pillar on both LODs. The auto retains 6364 triangles across both tiers and shared parts. With the driver socket and 0.625 m seat offset, Blender mesh intersection checks found zero tail contacts against Chassis_LOD0 and Chassis_LOD1 across 6 characters × 2 vehicles × 49 frames. This excludes continuous interpolation, transitions, accessories, passengers and physics. The tail root intentionally overlaps clothing.

## Environment

| Library | Triangles before → after | Mesh primitives before → after |
|---|---:|---:|
| Garage | 4991 → 5247 | 11 → 21 |
| Chai | 1203 → 1491 | 7 → 11 |
| Market | 3602 → 3698 | 10 → 16 |
| Road | 1162 → 1162 | 21 → 21 |
| Street props | 1935 → 1935 | 10 → 13 |
| Stunt | 3336 → 3464 | 7 → 9 |
| Village | 3150 → 3150 | 11 → 22 |
| Five nature kits | 16262 → 16262 | 31 → 31 |
| All 12 kits | 35641 → 36409 | 108 → 136 |

These are library totals including alternatives and LODs. Primitive counts do not measure draw calls. The extra 768 triangles come from selective 9 mm bevels on lifts, signs, furniture, crates and rails. Weighted corner normals preserve creases at 45° and above.

- Lift gap 3.40 m. Road corridor 9 m. Lowest banyan crown 4.24 m. All 40 layout joins matched at the tested ±3.5 and ±4.5 m offsets. No layout or pivot edits.
- Palm 552 / 212 / 116, banyan 1460 / 612 / 178 and rock 192 / 68 / 20 triangles per variant.
- The entire tea bench ends at x = −1.26 m. The kiosk starts at −1.20 m including its roof. The staged marigolds stop at least 0.45 m short of the bench along Y. The right leg needs no relocation.
- Straight and curved asphalt now share matching edge samples within each road family. The new asphalt swatch removes the baked seam band. The 300 m base uses one continuous Field.webp in place of repeated Grove tiles. This removes the aerial grid at the cost of coarse ground detail, about 29 cm per texel. Test close range and mip transitions in engine.

## Review

Ignored `build/polish_*.png` contains 31 images including three face pairs, both tiger roars and vehicle fits, the canopy, garage, chai, market, join, trees, aerial and Sunny, Monsoon and Night near/mobile pairs. These are denoised Cycles previews with staged lighting. Monsoon represents overcast lighting only. Godot import, runtime animation, wetness, physics, draw calls, FPS, Android and Realme C21Y remain unverified. Stop for author review before UI work.
