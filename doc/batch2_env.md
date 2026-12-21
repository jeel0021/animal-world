# Batch 2 environment and nature

Ready for author review. Batch 1 passed visual review at `0878dad`. Only the Blender and materials stages are complete for Batch 2.

## Export checks

Blender 5.3.1 on macOS reopened each packed source and reimported all 12 GLBs into empty files. All 98 mesh names, triangle counts, pivots and axis-aligned bounds matched the source manifests within 0.15 mm for distances. Counts include all alternatives and LODs in each library. The 35,641 triangles and 16,860,232 GLB bytes are library totals. Runtime scene counts and APK size remain unknown.

| Kit | Meshes | Triangles | Atlas side in px |
|---|---:|---:|---:|
| env_garage_jugaad | 11 | 4,991 | 1024 |
| env_village_kit | 11 | 3,150 | 1024 |
| env_market_kit | 10 | 3,602 | 1024 |
| env_chai_tapri | 7 | 1,203 | 1024 |
| env_road_kit | 12 | 1,162 | 1024 |
| env_stunt_kit | 7 | 3,336 | 512 |
| env_street_props | 9 | 1,935 | 512 |
| nat_terrain | 1 | 7,200 | 1024 |
| nat_trees_palm | 9 | 2,640 | 512 |
| nat_trees_banyan | 6 | 4,500 | 1024 |
| nat_foliage_ground | 6 | 1,082 | 512 |
| nat_rocks | 9 | 840 | 512 |

Each kit has `blender/<kit>/<kit>.blend`, `assets/<kit>/<kit>.glb`, `materials.json` and one lossless WebP master in `textures/`. Checked WebP VP8L headers and dimensions. Every GLB embeds one **PNG**. Town and Grove each use a 4 × 4 colour atlas. Materials use constant roughness 0.84 and zero metallic. The road has a separate `RoadSurface` slot for wetness. The lamp has a warm `LampGlass` slot with emissive strength 3. No planar reflection. Shared images repeat across independent kits, so check resource reuse at import.

## Placement in metres

Blender uses +Z up, +Y north and fronts towards −Y. glTF coordinates are (X, Z, −Y), with +Y up. The manifests list Blender coordinates. Retain relative transforms for the garage and kiosk assemblies. Other kits display parts side by side. Extract a named mesh at its local origin before placement. Most props pivot at ground centre. Roof, awning, cable, gate and stove pivots use their mounting height. The water tank pipe extends 0.45 m below its base.

- Garage plot 18 × 16 centred at zero. Bay opening 6 × 3.60. Lift extremes leave 3.40 clear including feet. Open gate spans X −4 to 0. Pad 4 × 6 centred at (−2, −3.45). The slab extends 0.12 below ground.
- Chai kiosk 2.40 wide × 1.80 deep × 2.50 high excluding separate furniture. Utility pole 7 high. Wire spans 20 along +Y from attachment height.
- Straight road pieces begin at their centreline and extend 20 along +Y. Right curves end at (20, 20) facing +X. Junctions pivot at centre and the T opens to +X. Both corridors span 9. Market widths are 1.5 / 6 / 1.5 with a 0.13 raised walk. Highway widths are 1 / 7 / 1 with two 3.5 lanes. Set shop bases on the walk and speed bumps at asphalt height. Culvert length 8, dirt track width 4.
- Ramp origins are bottom centre at the approach. Mega wedge 6 × 12 rises 3. Edge trim brings overall depth to 12.0063 and height to 3.02861. Dirt jump 4 × 6 rises 1.10. Crate and barrel are separate intact props. Breakage requires gameplay work.

[Layout data](../assets/nat_terrain/layout.json) contains a 61 × 61 height grid at 5 m intervals, zone rectangles, anchors and 40 ordered road placements. Sheet 06 guided zones only. The 300 × 300 ground is centred on zero, with heights 0–7.4853. Place it 0.04 below the road datum. The central 240 × 240 is flat. The clockwise loop uses 36 straights and four curves of radius 20. All 40 joins matched at both shoulder and asphalt edges. The east stunt route runs north along X 110 from START at Y −70. The jumps begin at −50 and 14, leaving 70 m of flat runoff after the dirt jump. Driving and landing distances are untested.

| Variants | LOD0 | LOD1 | LOD2 | LOD0 heights in m |
|---|---:|---:|---:|---|
| Palm 0–2 | 552 | 212 | 116 | 5.80, 5.95, 6.10 |
| Banyan 0–1 | 1,460 | 612 | 178 | 8.02 each |
| Rock 0–2 | 192 | 68 | 20 | 1.02, 1.70, 3.30 |

Use one tier at a time at the same root. Fronds use opaque folded strips. Lowest banyan foliage across all tiers measured 4.24 m. Keep trunks, roots and lower branch forks outside the driving envelope.

## Review limits

Seven local Cycles previews in ignored `build/b2_*.png` show garage front and plan, market, chai, stunt, road and layout. These are staged source previews. The aerial image is a blockout with visible turf repetition. Scattered plants and buildings illustrate scale and need final placement. House interiors, gameplay and transitions between LODs are outside this batch. Godot import, collisions, wet-road shading, lighting at runtime, Android and Realme C21Y remain unverified. Await author review before integration.
