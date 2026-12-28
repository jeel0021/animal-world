# Island rendering on Low

Current near-pass scan, 2026-12-28: 119,233 triangles, 155 groups and 16 visible models against limits of 120,000, 160 and 16. The Old City reduction uses a 0.6 Low house distance share, 50 m for city houses, 38 m for joined rows and 28 m for small things. A focused emulator freeze tour of Old City, Lake and Fishing Village passed at 59–60 FPS; a weak real phone still needs a transition and speed check. The historical measurements below describe an earlier build.

Snapshot of the 3,402-building, 47,817-thing island. Run `python3 scripts/world/budget.py --audit` with NumPy to regenerate the counts after a map change. Exit 1 means a budget was exceeded.

## Findings

The near pass fell from 687,763 to 668,465 triangles at (220, 60). Three tiled houses still account for 422,228 triangles there. One BeachCafe group can add 30,472 triangles in one step. The independent peaks are 173 groups at (260, −110), 23 visible building models at (380, −290) and 36 loaded at (500, 250). The limits are 120,000 triangles, 160 groups and 14 models.

The scan samples above-sea terrain every 10 m, including possible obstructions. It counts all directions, full source geometry and whole groups before camera culling, occlusion and imported LOD. Low uses 62.5 m cells, 117.5 m for tree groups (55 m in the shader), 60 m for other plants, 167.5 m for short buildings, 265 m from 15 m tall and 700 m for procedural fort walls. Horizontal distances ignore elevation. Loaded counts cover the current 3 × 3 tiles. The retained 5 × 5 envelope can contain 49 models depending on travel history. These counts exclude scripted Old City placements, actors, cover, roads and ground.

The separate always-enabled geometry totals 1,019,012 rock triangles, 52,368 tree card triangles and 63,444 skyline triangles across 311 groups before camera culling. These are whole-island totals. Actual frame costs and phone memory remain unmeasured.

## Twenty highest near-pass samples

| X | Z | Triangles | Groups | Visible | Loaded | Leading triangle costs |
|---:|---:|---:|---:|---:|---:|---|
| 220 | 60 | 668465 | 164 | 15 | 25 | B=204444, A=116600, C=101184 |
| 250 | 90 | 666400 | 172 | 20 | 30 | B=187407, A=107272, C=103292 |
| 240 | 80 | 663614 | 169 | 18 | 25 | B=187407, A=107272, C=105400 |
| 230 | 70 | 663090 | 167 | 18 | 25 | B=189300, A=109604, C=105400 |
| 250 | 80 | 660460 | 169 | 19 | 30 | B=191193, A=104940, C=103292 |
| 240 | 90 | 656270 | 166 | 18 | 25 | B=187407, A=107272, C=103292 |
| 230 | 80 | 654577 | 165 | 18 | 25 | B=187407, A=107272, C=105400 |
| 230 | 60 | 654300 | 168 | 17 | 25 | B=187407, A=113102, C=101184 |
| 250 | 100 | 653273 | 171 | 20 | 30 | B=181728, A=104940, C=99076 |
| 240 | 70 | 650496 | 166 | 18 | 25 | B=191193, A=103774, C=99076 |
| 210 | 120 | 647867 | 156 | 18 | 25 | B=187407, A=106106, C=105400 |
| 220 | 70 | 647561 | 160 | 16 | 25 | B=189300, A=108438, C=103292 |
| 220 | -10 | 645782 | 157 | 14 | 26 | B=194979, A=120098, C=105400 |
| 250 | 60 | 645376 | 168 | 19 | 30 | B=183621, A=104940, C=103292 |
| 230 | 120 | 643753 | 163 | 17 | 25 | B=179835, A=113102, C=94860 |
| -160 | -10 | 643321 | 141 | 12 | 19 | B=200658, C=122264, A=100276 |
| -160 | -70 | 642699 | 146 | 11 | 19 | B=204444, C=124372, A=99110 |
| 240 | 100 | 642470 | 168 | 18 | 25 | B=176049, C=105400, A=102608 |
| -150 | -10 | 642279 | 138 | 12 | 19 | B=212016, C=115940, A=96778 |
| 220 | 50 | 642088 | 163 | 15 | 25 | B=191193, C=111724, A=103774 |

A, B and C are the three TileHouse models.

## Source changes

The eight busiest GLBs by triangle count times island placements were trimmed in Blender. Buildings lost only faces enclosed by convex pieces or facing into them. Tiny rings at the ends of palm fruit were welded. All eight passed inspection. Five Blender views per file were compared before and after. Only six pixels in one overhead Nature view differed by more than 10 of 255 intensity levels. The building exam montage requires building artwork, so Wild and Nature were reviewed using their inspection sheets and separate renders.

| GLB | Visible triangles before | After |
|---|---:|---:|
| Wild | 1,556 | 1,508 |
| Nature | 1,899 | 1,863 |
| TileHouseB | 1,986 | 1,893 |
| TileHouseC | 2,122 | 2,108 |
| TileHouseA | 1,202 | 1,166 |
| Haveli | 2,024 | 2,000 |
| VillageHouse | 1,034 | 1,030 |
| TileHouseLow | 1,256 | 1,158 |

Coconut fell from 368 to 320 triangles and Palm from 314 to 278. Other meshes in those sets are unchanged.

## Low settings to test

With 31.25 m cells and group cutoffs of 50 m for short buildings, 80 m for tall ones and 65 m for trees, the same scan peaks at 91,588 triangles, 135 groups and 13 visible models. This leaves 28,412 triangles for a transition LOD within the near-pass limit. Start the distant copy by 25 m, 55 m and 40 m respectively and check the overlap against each group's actual bounds to prevent gaps. A 100/160/90 m trial with the original cells still reached 282,891 triangles.

Keep collision streaming independent of texture loading. Limit full building materials to 14 distinct models, using the shared skyline atlas for the rest. Include the five Old City buildings in that pool. Prioritize by distance to bounds and keep a small hysteresis band to avoid churn. Split the largest groups, especially BeachCafe, and test a 24-triangle distant rock beyond 120 m. Replacing all 3,896 rocks at distance would cost 93,504 triangles before culling.

## GLB audit

Flags identify at least 100,000 placed triangles, more than 250 triangles per metre of building height, or multiple visible surfaces. Height approximates projected height at equal distance and can overstate cost for wide low objects. Placement totals use only things.bin near models and rocks. A zero means no such placements. Shared sets supply individual meshes and FarHouses is merged by chunk. Collision-only nodes are excluded.

| GLB | Placed triangles | Uses | File triangles | Mesh nodes | Surfaces | Height (m) | Flags |
|---|---:|---:|---:|---:|---:|---:|---|
| Wild.glb | 4125944 | 31322 | 1508 | 12 | 12 | - | frequent, multiple |
| Nature.glb | 1631146 | 16459 | 1863 | 20 | 20 | - | frequent, multiple |
| TileHouseB.glb | 770451 | 407 | 1893 | 1 | 1 | 9 | frequent |
| TileHouseC.glb | 480624 | 228 | 2108 | 1 | 1 | 12 | frequent |
| TileHouseA.glb | 464068 | 398 | 1166 | 1 | 1 | 8 | frequent |
| Haveli.glb | 300000 | 150 | 2000 | 1 | 1 | 12 | frequent |
| VillageHouse.glb | 293550 | 285 | 1030 | 1 | 1 | 5.2 | frequent |
| TileHouseLow.glb | 255918 | 221 | 1158 | 1 | 1 | 5 | frequent |
| Stadium.glb | 237632 | 32 | 7426 | 1 | 1 | 17 | frequent, dense |
| OfficeSmall.glb | 208436 | 107 | 1948 | 1 | 1 | 15 | frequent |
| FarmBarn.glb | 207298 | 119 | 1742 | 1 | 1 | 6.4 | frequent, dense |
| Apartment.glb | 199686 | 69 | 2894 | 1 | 1 | 14 | frequent |
| BeachCafe.glb | 186641 | 49 | 3809 | 1 | 1 | 5.5 | frequent, dense |
| CityShops.glb | 157202 | 83 | 1894 | 1 | 1 | 11 | frequent |
| LakeHouse.glb | 136152 | 62 | 2196 | 1 | 1 | 7.4 | frequent, dense |
| CityWall.glb | 123704 | 188 | 658 | 1 | 1 | 8 | frequent |
| SeaWall.glb | 94392 | 138 | 684 | 1 | 1 | 1.2 | dense |
| BeachHouse.glb | 89680 | 38 | 2360 | 1 | 1 | 8.6 | dense |
| Garage.glb | 75684 | 53 | 1428 | 1 | 1 | 5.6 | dense |
| PipeYard.glb | 37380 | 15 | 2492 | 1 | 1 | 6 | dense |
| FortRuin.glb | 19488 | 6 | 3248 | 1 | 1 | 9 | dense |
| SmallPlane.glb | 18486 | 13 | 1422 | 1 | 1 | 3.7 | dense |
| TempleProps.glb | 17144 | 36 | 2268 | 2 | 2 | - | multiple |
| HillLodge.glb | 16865 | 5 | 3373 | 1 | 1 | 8.2 | dense |
| WatchHut.glb | 11290 | 5 | 2258 | 1 | 1 | 8.5 | dense |
| Mahal.glb | 8319 | 1 | 8319 | 1 | 1 | 24 | dense |
| Hideout.glb | 4082 | 1 | 4082 | 1 | 1 | 6 | dense |
| CivicHall.glb | 2940 | 1 | 2940 | 1 | 1 | 11 | dense |
| CricketGround.glb | 2476 | 1 | 2476 | 1 | 1 | 0.8 | dense |
| KeeperHouse.glb | 1382 | 1 | 1382 | 1 | 1 | 5 | dense |
| Props.glb | 0 | 0 | 17638 | 48 | 48 | - | multiple |
| IslandRoad.glb | 0 | 0 | 12884 | 32 | 32 | - | multiple |
| PoliceCar.glb | 0 | 0 | 5333 | 10 | 10 | - | multiple |
| IslandVillage.glb | 0 | 0 | 5082 | 20 | 20 | - | multiple |
| Jeep.glb | 0 | 0 | 4959 | 8 | 8 | - | multiple |
| Motorcycle.glb | 0 | 0 | 4655 | 4 | 4 | - | multiple |
| Hatchback.glb | 0 | 0 | 4386 | 7 | 7 | - | multiple |
| AutoRickshaw.glb | 0 | 0 | 3922 | 7 | 7 | - | multiple |
| IslandWild.glb | 0 | 0 | 3538 | 8 | 8 | - | multiple |
| FarHouses.glb | 0 | 0 | 2004 | 66 | 66 | - | multiple |
