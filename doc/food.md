# Highway food stops

Place the origin at ground level in the middle of the street edge of the footprint. The front faces local +Z in game and −Y in the source. Measure the setback to the origin from the outer edge of the paved road. Keep the footpath clear. Directions below are as seen from the road.

| Kind | Width × depth × height, m | Setback, m | District and neighbours |
|---|---|---|---|
| pan_shop | 2.4 × 1.75 × 2.95 | 2 | Old City or village junction, beside a bus stop or kirana |
| juice_stall | 3 × 2.2 × 2.9 | 2 | Lake or beach road, beside a produce market or promenade |
| cafe | 9 × 6 × 4.73 | 2 | Suryanagar corner, beside flats or offices, keep the windows exposed |
| pizza_shop | 8 × 4.5 × 3.95 | 2 | City fringe near flats or a cinema, keep the right-hand rail accessible to scooters |
| burger_shop | 11 × 7.3 × 5.55 | 5 | Airport approach or industrial bypass, beside a forecourt with a clear 4 m lane on the right |
| dhaba | 14 × 8 × 5 | 5 | Farmland or port highway, near a fuel stop and a separate truck lay-by |

The two standing positions are Socket_Keeper and Socket_Customer. Use the shop's own material file. The juice stall shares the pan shop textures, the cafe shares the dhaba textures and the burger shop shares the pizza shop textures. Rebuild both members of a pair when changing its pictures or material samples.

Run from the project root with one kind per invocation.

```
blender -b --factory-startup --python-exit-code 1 -P scripts/models/food.py -- pan_shop
sh scripts/models/inspect.sh pan_shop/PanShop
sh scripts/models/exam.sh pan_shop
```

The build prints the reference front density and the minimum and maximum pixels per metre for each triangle at its centre in metres. LOW marks a direction below half the front density. Keep projections of the signs intact and use tiled crops for long returns.

## Adding more distant shop models

In the skyline builder, append one crop dictionary per shop to the list passed to the single call to `add_cells`. Keep the food dictionaries first. Use a different key per view and a tuple of picture path, left, top, right, bottom and detail weight. The allocator packs each set within a 96 × 96 allowance and puts the individual crops into unused shelf ends. It retains the old crops, their padding, UVs, mask and texture size. Build each mesh with the same lowercase name as the island kind, with the existing material and root, before the final save. Keep each at 120 triangles or less. Rebuild and inspect the whole pack.

## Reusing a shop shell

The lettering is isolated in `SIGN_PAINT`. For a different sign, obtain its pixel dimensions from `sign_panel(atlas, kind).shape` and supply the approved painted RGB array in the 0–1 range as `build(kind, signs={kind: paint})`. Run both builds in the pair with the same dictionary, each in a fresh process. This replaces the lettering in the shared texture without moving vertices or adding a material. To change the overall colour in a scene, tint the existing material. The original drawings stay untouched.
