# How to make each thing

Style is locked by [hero_style](../concept/style/hero_style.webp): grown-up, stylized-realistic, rich painted cloth and fur, real proportions. Not cartoon, not toy-like. Vehicles, buildings and nature must look like they belong beside those two heroes.

Low-end phones are the target, so detail lives in the painted texture and the mesh stays light. One object uses one material and one atlas whenever possible.

## Every asset, in this order

| Step | Do | Finished when |
|---|---|---|
| 1. Concept | Author approves one picture of the look | Approved image is in `concept/` |
| 2. Source views | Image agent paints flat, evenly lit views that match each other | All views share scale, colours and details |
| 3. Mesh and UV | Build to the measured outline in metres, origin on the ground, facing −Y in Blender | Silhouette matches the views, budget met |
| 4. Material | Paint from the source views into one atlas plus one mask | No seams, smears or stray colours up close |
| 5. Movement | Rig, pivots and sockets | Every moving part tested at its limits |
| 6. Look | Render front, side, back, close-up and in motion, then fix | You have looked at every image yourself |
| 7. Game | Import, set up collision, build the app | Emulator test passes, screenshots checked |
| 8. Clean up | Remove what it replaced, update status, clear `tmp/`, commit | `git status` is clean |

Do not skip ahead. A problem in step 2 costs one new picture. The same problem in step 7 costs the whole asset.

## Budgets

Targets, not measurements. Adjust them after testing on a real phone.

| Asset | Triangles | Atlas | Materials |
|---|---:|---|---:|
| Playable hero | 5,500 | 1024 colour, 512 mask | 1 |
| Street NPC | 2,500 | shared 1024 | 1 |
| Car, auto or bike | 6,000 including wheels | 1024 colour, 512 mask | 1, plus glass |
| Building | 1,500 | shared per district | 1 |
| Street prop or plant | 400 | shared per district | 1 |
| Everything on screen | 150,000 | | 150 draw calls |

Anything seen beyond 40 m needs a lighter LOD. Repeated props use MultiMesh.

## Source pictures

Save as lossless WebP. Plain light grey background, soft even light, no shadows on the ground, no text, no perspective.

- **Hero, 3 pictures** in `concept/heroes/`: `<name>_body` (front and back, arms slightly out, no tail), `<name>_head` (front, side, back, mouth closed), `<name>_parts` (hand back and palm, foot top, tail, ear, eye, cloth swatch).
- **Vehicle, 2 pictures** in `concept/vehicles/`: `<name>_body` (side, front, back, top at one scale) and `<name>_parts` (wheel, handlebar or steering wheel, seat, lights, inside).
- **Building, 1 picture** in `concept/buildings/`: front, side and roof at one scale, with a door for size.
- **Small prop, 1 sheet for 4 props** in `concept/props/`: front view above, side view below, real size written in the prompt.
- **Outfit, 2 pictures** in `concept/heroes/`: `<name>_<outfit>_body` and `<name>_<outfit>_side`. The body must match the hero's first pictures exactly.
- **Map district, 1 picture** in `concept/map/`: mood image, plus a list of the buildings and props it needs.

## Material values

| Surface | Roughness | Metallic |
|---|---:|---:|
| Fur, plaster, dirt | .85 to .95 | 0 |
| Cloth, rubber | .82 to .92 | 0 |
| Leather, varnished wood | .45 to .65 | 0 |
| Car paint | .30 to .45 | 0 to .3 |
| Bare steel, chrome, gold | .25 to .40 | .75 to .90 |
| Eyes, glass, wet road | .05 to .12 | 0 |

The mask master is R roughness, G metallic, B occlusion.

## Hero

See [hero](hero.md). The rig and the clip library are finished, so a new hero is mostly pictures and measurements.

1. Get the three source pictures.
2. Add a spec in `scripts/hero/specs.py` by measuring the pictures in pixels. Copy the closest existing hero.
3. Run `sh scripts/hero/build.sh <name> <size>`. Hooves, antlers or other new parts need a new function in `build_hero.py`.
4. Look at it with `scripts/hero/preview.py`, standing, moving and riding.
5. Add one line in `scripts/heroes.gd`, a material `assets/heroes/<Name>.tres`, and a portrait in `app/assets/` listed in `app/src/ui/creator.js`.

## Vehicle

Body is one mesh. Wheels and steering are separate nodes so they can turn. Keep these names, because game code finds them: `Socket_Seat_Driver`, `Socket_Rear`, `Steering`, `Spin_F`, `Spin_R` for bikes, `Spin_RL` and `Spin_RR` for a rear axle. The driver seat, handlebar and footrests must match the positions in `scripts/hero/animate.py`, or the clip must be rebaked for that vehicle. Run `check_motion.py` to prove hands reach and the tail clears.

## Building and map tile

Build on a 1 m grid. Doors are 2.2 m high and 1 m wide, storeys 3.2 m. Collision is simple boxes, never the visible mesh. Tiles are 250 × 250 m and meet edge to edge, so roads and ground heights must match at the borders. See [map](../concept/map.md).

## Animation and reaction

See the reaction plan in [hero](hero.md). Add clips in `scripts/hero/animate.py`, never by hand in the .blend, because a rebuild replaces it. Bake both sizes, run `check_motion.py`, then look at the frames.

## Interface

Screens, buttons and icons belong to the app only. See [interface](interface.md).
