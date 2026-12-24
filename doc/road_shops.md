# Roadside shops

The origin is on the ground at the centre of the front wall. In Godot +Z faces the road and +X points right when viewed from the road. The fuel station uses the centre of the front canopy edge. Distances below are suggested clearances from the road edge to the origin. Dimensions include the shared fittings and projecting parts of the shell.

| Shop | Width × depth × height (m) | Setback (m) | District and neighbours |
|---|---|---|---|
| salon | 6.18 × 4.37 × 3.66 | 3 | Old City or City, beside flats and tailors |
| kirana | 6 × 5.05 × 3.21 | 3.5 | Farms or Old City, beside houses and tea stalls |
| mart | 18.21 × 11.63 × 5.22 | 8 | City outskirts, near flats and a bus stop. Leave the right side open for unloading |
| medical_store | 5 × 4.28 × 3.65 | 3 | City or village centre, near homes and groceries |
| mobile_shop | 5 × 3.67 × 3.64 | 3 | Old City or City, near bus stops and cafés |
| petrol_pump | 22.12 × 9.03 × 7.55 | 12 | Highway or Industry, beside a truck bay or tyre shop |
| tyre_shop | 5 × 4.36 × 3.19 | 6 | Industry or Farms, beside garages and fuel stops |
| mall | 22.80 × 9.44 × 12.98 | existing | Keep its City placement and leave the entrance and parking approach open |

Keep a through route at the fuel station, with at least 12 m of unobstructed approach and departure. The canopy extends from Z 0 to −9, with 5 m of headroom. The clear centre lane runs between X −3.325 and +3.325. Allow 9.96 m left and 12.16 m right of the origin for the mast and office.

Use the local transforms in [dressing.py](../scripts/world/dressing.py) for shared objects, including the roof tanks and dispensers. Do not snap these to the ground. Apply each building transform once. Keeper and Customer mark the service positions. The mall retains its existing closed doors. The glazing and escalator hall use opaque paint.

## Rebuilding

With the Mac check before each run, use one building per invocation of `blender -b --factory-startup --python-exit-code 1 -P scripts/models/road_shops.py -- salon`. Rebuild a whole group when changing its source art. The first folder owns both 1024 textures and the others reference those files.

- salon, mobile_shop, medical_store
- petrol_pump, mart
- kirana, tyre_shop

For another sign or colour, call `repaint_sign(atlas, key, english=..., hindi=...)` on a separate copy of the group atlas before creating its material. Supply RGB board artwork including its background. Omit either argument to keep that part. The shell geometry and UVs stay the same. Use the shared skyline build after changing any outlines.
