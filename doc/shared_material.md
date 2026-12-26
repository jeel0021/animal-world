# One material for every building

Every building uses [Houses.gdshader](../assets/shared/Houses.gdshader). A building brings only its own small paint and a small sheet of shine (red) and metal (green). Everything else is shared.

| Shared | What it does |
|---|---|
| Fine grain | `WallGrain.webp`: red plaster, green wood and sheet metal, blue stone. Seen from closer than 24 m. Made by [wall_grain.py](../scripts/tools/wall_grain.py) |
| Soil at the foot | Uneven warm band, not on towers, ships and planes (`NO_WALL_BAND`) |
| Shade from below | Undersides of window frames, eaves and balconies are dark. Painted as bright as the wall they drew thin light lines on far walls |
| Rain | Walls turn dark, metal only shines |
| Night | Lit windows on the apartment and the village house |
| Slow focus | [focus.gdshaderinc](../world/focus.gdshaderinc), see [far copies](optimization.md#far-copies) |

`house_paint()` in [island.gd](../world/island.gd) makes the material from the building's own `.tres`. `OF_STONE` and `OF_WOOD` say which grain it gets, everything else is plaster.

## Size of the sheets

[house_sheets.py](../scripts/models/house_sheets.py) sets it in the `.import` files. The `.webp` in the repository keeps its full size, so a sheet can become sharp again at any time.

- Paint is loaded at 512. It is loaded at 1024 when 512 would leave fewer than 8 dots for a metre of wall: big halls, towers, ships.
- Shine and metal are loaded at 256.
- Run it after adding a building, then import.

The empty parts of a sheet must hold the colour of the nearest paint. Grey background creeps into the edges at a distance. [fill_sheets.py](../scripts/models/fill_sheets.py) does that without changing a single dot that is in use. Run it with the name of the new building, then `quality.py --fix`.

## What we learned

- **glTF counts V from the top**, like the picture. A mask of the used parts that turns V over covers real windows. Compare the flat sheet before and after every automatic change.
- **Look at a grain sheet before using it.** The first one was flat grey for plaster and brick, so the first try looked softer than it had to.
- **No compressed layered sheets** (`2d_array_texture` with VRAM compression). They load without an error and show black on the emulator.
- The game does not export `.png`. Shared sheets are `.webp`.
- Count the packed sheets in `.godot/imported`, not the `.webp` files. Only the packed ones are in the app.
- Buildings of different kinds still need one draw each. The gain is memory and app size, not speed.

Heroes and costumes have their own way, see [skins](skins.md). The first tests and the reading behind this are in [research](shared_material_research.md).
