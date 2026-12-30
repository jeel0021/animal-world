# How to make each thing

Style is locked by [hero_style](../concept/style/hero_style.webp): grown-up, stylized-realistic, rich painted cloth and fur, real proportions. Not cartoon, not toy-like. Vehicles, buildings and nature must look like they belong beside those two heroes.

Low-end phones are the target, so detail lives in the painted texture and the mesh stays light. One object uses one material and one atlas whenever possible.

## Every asset, in this order

| Step | Do | Finished when |
|---|---|---|
| 1. Concept | Author approves one picture of the look | Approved image is in `concept/` |
| 2. All views | Image agent draws front, right, back, left and top, and bottom when it can be seen, see [source pictures](#source-pictures) | Lead has checked every view against the others. **No view missing, otherwise stop here** |
| 3. Mesh and UV | By the [drawing rules](#drawing-rules), build to the measured outline in metres, origin on the ground, facing −Y in Blender | Silhouette matches the views, budget met |
| 4. Material | Paint from the source views into one atlas plus one mask | No seams, smears or stray colours up close |
| 5. Movement | Rig, pivots and sockets | Every moving part tested at its limits |
| 6. Look | Run the [quality check](#quality-check-for-every-object-in-the-game), then render it in motion | Stamped, and you have looked at every image yourself |
| 7. Game | Import, set up collision, build the app | Emulator test passes, screenshots checked |
| 8. Clean up | Remove what it replaced, update status, clear `tmp/`, commit | `git status` is clean |

Do not skip ahead. A problem in step 2 costs one new picture. The same problem in step 7 costs the whole asset.

## Drawing rules

Every object in the game is made like an engineer's drawing, not by eye. These rules hold for vehicles, buildings, props, nature, heroes, townspeople and outfits.

1. **Views first.** Work from front, right, back, left and top views that line up, and bottom when it can be seen. The same point has the same height in every view. If two views disagree, check the datum and guide, then repaint the offending view before measuring. Do not silently stretch a painting to make it pass.
2. **One datum.** Origin on the ground, on the centre line, in metres. Measure everything from there, in picture pixels times one scale. Never nudge a part until it looks right.
3. **Centre lines.** Wheels, pots, lamps and seats are placed by their centre and radius. The left side is the mirror of the right.
4. **Shared edges.** Two pieces that meet use the very same points. Never butt two loose plates together and hope. Look at each corner where three pieces meet: roof, side and back.
5. **Real thickness.** Sheets, doors, tops and rims have an edge. A single sheet is allowed only where its back cannot be seen.
6. **Nothing sticks out.** A piece ends inside its neighbour's outline in all views. No plate covers a lamp, wheel or corner.
7. **Sections.** For a rounded body, cut it at several places along its length, measure width and height at each cut, and skin over the cuts.
8. **Fits and clearances.** Leave room for what moves: 2 cm round a wheel at full lock, 5 cm above the tallest hero's head, a door 1 m by 2.2 m.
9. **The mesh follows the drawing, not only the paint.** Laid over the front, side, back and top drawing, its outline differs by at most 2 cm, or 3 cm on a truck or bus. A round thing is round: a wheel has 14 sides or more near the player and 8 or more far away, its own width, and sits in a real arch. Never a flat plate with a wheel painted on it. This counts for far versions too.
10. **Mask.** Paint comes only from the object, never from the studio background. `kit.py` moves a stray point to the nearest paint and keeps the mask in the .blend.
11. **UV.** A face takes its paint from the picture it faces, at an even scale. A thin edge gets the neighbouring paint folded round it. A wide face with no picture of its own gets a clean plain patch or a real view, never one line of pixels pulled long.

## Quality check, for every object in the game

This is automatic. Each model needs a stamp in `scripts/models/quality.json`. The stamp is lost as soon as the model or its texture changes, and `build_app.py` refuses to build the app while a stamp is missing.

A green check alone never means done. For buildings run `sh scripts/models/exam.sh <name>` and open `tmp/ex/<name>.jpg` at full size: front, side, top and two corners beside the pictures. Go through the list in [tasks](tasks.md), one building at a time. Every building needs a top picture before its roof is modelled, and stairs, rails, ladders and pipes are built, never only painted.

1. `python3 scripts/models/quality.py --fix` inspects everything new or changed. For one model use `sh scripts/models/inspect.sh <folder>/<Name>`.
2. It measures background paint (under 0.4% of the surface), stretched paint (under 4%), open edges and faces that point inwards (under 1%). It also measures plain colour: of what can be seen of each object, less than 20% may be without anything of the drawing. A box or rail in one flat colour is unfinished, also when it is small. Each side takes its paint from its own side of the drawing. The game does not draw the back of a face, so a wall built inside out is a hole on the phone even when it looks fine in Blender.
3. Open every `tmp/check_<Name>.png` yourself. It shows four corners in paint, the same corners with faults marked, and the UV map on the atlas. Red is background, orange is stretched, blue is an open edge, green is a face pointing inwards, pink is a visible face in one plain colour. Every part must stand in its place in that picture, otherwise the check measured the wrong thing. The numbers cannot see a wrong picture on a roof, so a pass without looking does not count.
4. Go round it corner by corner: do three pieces meet, does anything stick out, does each face wear the right picture?
5. Fix it in the build script, never by hand in the .blend, and run the check again. When a fault could happen to other objects, fix it in `kit.py` so all of them gain.
6. Look at it once more in the app, close up, on the emulator.

Never raise a limit or edit `quality.json` to get past the check.

For every hero, townsperson and outfit, run `blender -b --factory-startup --python-exit-code 1 -P scripts/hero/silhouette.py -- Name`. In rest pose both shoulder joints must lie inside the painted shoulders, and the front and side body outlines (excluding hands) must stay within 2% of the height on every row.

## Contact, for everything a body uses or stands on

Nothing floats and nothing only looks close. This holds for every hero, townsperson, vehicle and thing, without being asked.

1. Fingers close round the bar, soles stand on the peg or floor, hips sit on the seat, and the tail goes through nothing. `check_motion.py` measures this for all six body sizes. The app does not build while a clip library or a vehicle has changed since that check.
2. In the game `scripts/contact.gd` keeps hands and feet there while the bar turns, and for people with other arm lengths. Keep the turn of a bar within the shortest arms: `steer` in `vehicles.gd`.
3. Wheels stand on the ground on slopes, after a drop and in a lean. A called vehicle never lands on another one.
4. Whatever stands on the ground has a soft dark patch under it at every quality level (`scripts/ground_shadows.gd`). Things that move join the group `grounded` and hold a `patch` size.
5. A new thing that people use, such as a chair, door or tool, gets named touch places first and its clip second.
6. The app test reads `gap` (wheel to ground) and `miss` (hand or foot to its place) in centimetres. Look at a picture from the side as well.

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

**Every object needs all its views before it is modelled.** This is the author's rule and has no exceptions for small, simple or symmetrical things. The image agent makes them with its image tool, drawn like an engineer's plan.

| View | What it shows | Which way it points |
|---|---|---|
| Front | the face with the door, lamp or eyes | as you stand before it |
| Right | the side on your right hand when you look at the front | front points left |
| Back | the far side | as you stand behind it |
| Left | the other side | front points right |
| Top | from straight above, no walls visible | front points down |
| Bottom | from straight below, front points up | only when it can be seen from below: planes, boats, bridges, cranes, balconies, canopies, open roofs, things on legs, things that can tip over |

### Five views from one prompt

For buildings, stalls and other things made of flat sides. An image model does not measure, so it gets the size as a picture.

1. Write the object as plain blocks in metres, example: [beach_cafe_sheet.json](../concept/buildings/beach_cafe_sheet.json). Door, window, post, step, roof, and one block for **everything that sits on one side only** (flowers, sign, tank). What has no block lands on the wrong side.
2. `python -B scripts/tools/view_sheet.py make spec.json tmp/sheet/name` draws `guide.png` with all five views at one scale and writes `prompt.txt` with the exact boxes. Needs numpy, Blender's Python has it.
3. The image agent edits `guide.png` with that prompt. Keep the guide and prompt with the output so the result can be checked against the same geometry. Never use the prompt alone.
4. `view_sheet.py check tmp/sheet/name picture.ppm` measures the outline of every view. Over 10 cm on a house: paint again. It does not see doors and windows inside the outline, so lay the picture beside the guide and look.

Measured on the beach cafe, 9 m wide: the prompt alone was off by 34 cm or more and moved the door, with the guide 8 cm at a flower, 4 cm elsewhere. One dot is 1.3 cm. Big buildings need two pictures to stay sharp. Characters, vehicles and trees still need the twelve angles.

Before a set of views is accepted, the lead checks:

1. One scale. Front and back are equally wide, right and left equally deep, and top is as wide as the front and as deep as the side, within 2 percent.
2. Every part has the same height, place, size and colour in every view that shows it. A stair in the front view is also in the side and top views.
3. Flat and straight: no perspective, no shadow on the ground, no text. Flat #808080 background, no paint of exactly that grey on the object.
4. Every opening shows real background through it when you can look through.
5. Things that stand out (stairs, rails, ladders, pipes, balconies) can be measured: how far, how thick, how many steps.

One wrong or missing view means the set goes back. Do not start the mesh.

Files, all lossless WebP, 1536 x 1024. The first name holds front and right, `_back` holds back and left, `_top` holds top and bottom.

- **Building, 3 pictures** in `concept/buildings/`: `<name>`, `<name>_back`, `<name>_top`. The tops of the first 42 buildings are together in `top_1` to `top_11`.
- **Small props, 3 sheets for 4 props** in `concept/props/`: `<sheet>`, `<sheet>_back`, `<sheet>_top`, the same four columns in each, two rows. Real size written in the prompt.
- **Vehicle, 4 pictures** in `concept/vehicles/`: `<name>_body` (front, right), `<name>_back`, `<name>_top` (top and bottom), `<name>_parts` (wheel, handlebar or steering wheel, seat, lights, inside).
- **Hero and townsperson** in `concept/heroes/`: `<name>_body` (front and back, arms slightly out, no tail), `<name>_side` (right and left), `<name>_head` (front, right, back, left, top, mouth closed), `<name>_parts` (hand back and palm, foot top and sole, tail, ear, eye, cloth swatch).
- **Outfit** in `concept/heroes/`: `<name>_<outfit>_body` and `<name>_<outfit>_side`, the same views. The body must match the hero's first pictures exactly.
- **Tree, plant, rock**: like small props.
- **Ground surface**: only seen from above, so one top view that tiles with itself.
- **Map district** in `concept/map/`: mood image, plus a list of the buildings and props it needs.

**Procedural ground materials.** Keep an Infinigen or Blender procedural scene as the source and bake game maps from it, then inspect the flat maps before import. Record the seed, physical coverage in metres, colour space and map channels. Check opposite edges for continuity and test several repetitions at the intended world scale; a single attractive render is insufficient. Place the candidate on one existing ground or road mesh in its actual region, with the approved material retained for a same-camera comparison. Inspect seams, repetition, colour and form in the Android app at gameplay distance, and measure texture, memory and frame cost on the target device before extending it. Generated tree masters are source assets: reduce geometry and bake materials before any mobile-scene import. Reject a sample that fails the visual or device gate, and generate a new seed or revise the bake rather than applying it across the map.

Things made before this rule keep their place in the game. Their missing views are ordered when they are next worked on.

### Repaint on measured guides, then bake

Use this for a new asset and whenever an existing asset is rebuilt or its texture is replaced. Preserve an untouched copy of the approved concept and record the asset's dimensions, datum, camera directions, guide version and target texture density. A generated image is a proposed painting, not measured geometry or a ready material. A guide constrains composition and usually reduces drift; it cannot guarantee orthographic projection, identical features between views, true dimensions, physically correct depth, clean masks, or separate material properties. Verify each of those before baking. If a required view is absent or contradictory, order its repaint; do not infer the unseen side by mirroring or stretching another view.

1. **Choose coverage from shape.** For a planar building or prop, draw the front, right, back, left and top from one measured block guide, plus the bottom when visible. Record each wall, opening, protrusion and roof edge in the guide. This gives straight faces their own source paint. For a curved or occluded asset, retain those orthographic views for dimensions and render a rough mesh as a guide from the [12 mixed-height angles](textures.md#twelve-angles). Each angle needs a matching depth or height image with documented near/far convention and the same framing. Use 20 angles if the measured unseen surface exceeds 1% or hollows and overlaps prevent reliable coverage; count unseen area on the actual rough mesh. The extra views add coverage, not correctness by themselves.
2. **Repaint, align, measure.** Repaint each rendered guide with the approved concept as the style reference. Use fixed camera, crop, scale and lighting. Overlay painting, silhouette and landmarks on the guide. Compare front/back width, side depth, top footprint, shared heights, openings and protrusions in physical units using the recorded pixel-to-metre scale. Apply the five-view 2% agreement check above; use the 10 cm house outline threshold only for the specific `view_sheet.py` check described above. Check interior landmarks by eye and measurement because its outline check cannot verify them. For multi-angle work, follow the overlap and landmark limits in [Twelve angles](textures.md#twelve-angles). Repaint inconsistent angles before shape or texture projection.
3. **Separate the information.** Save albedo (base colour without directional light or cast shadows), roughness, metallic, occlusion and normal **or** height as distinct working maps, all aligned to the same view and mask. Do not treat a colour image or generated grey image as a verified material map. Set roughness and metallic from the surface type and inspect their ranges; metallic is not a brightness copy of albedo. Keep occlusion local to creases and contacts, without baking the studio floor or a directional shadow. Derive and inspect normals from a verified height field or mesh, with a recorded tangent convention; a plausible generated depth map alone is insufficient. Use the [material values](#material-values) as starting ranges. The current game packs roughness, metallic and occlusion into the mask channels below; separate working maps can be packed at export. A normal or height map is optional for the game until its memory, import and visual benefit are tested on the target phone, as [textures](textures.md#what-it-costs-on-the-phone) notes.
4. **Bake onto the final UVs.** Finalize mesh topology, outward normals and UV islands before projection. Assign each visible surface to a view that sees it clearly; give unique signs, windows, faces and other landmarks one source view so they cannot double. Project albedo and each approved scalar map to the same UVs, resolving occluded texels from another approved view or a deliberately authored patch. Do not fill a hidden surface by stretching edge pixels. Check seam placement, comparable texel density, island padding and mip levels; inspect the flat atlas and a lit turntable. If geometry or UVs change, rebake and invalidate the prior quality stamp. Use shared trims or repeating pieces for large walls rather than shrinking one whole-building picture into an atlas.
5. **Gate the result.** Keep a per-asset record of source views, measured scale, mismatches, unseen fraction, map provenance, UV coverage, texture density and unresolved areas. Run the existing [quality check](#quality-check-for-every-object-in-the-game) and inspect its image at all four corners. Also compare guide and render silhouettes, landmarks, seams, colour and material response under neutral light, night and rain when those views are available. The automated stamp checks geometry and atlas faults; it does not prove a generated map's physical meaning or that a door, sign or window is on the correct face. A failure returns to the earliest faulty guide, map or UV step. Mark any check that was not run as untested.

**Rollout.** First validate the complete guide → repaint → separate maps → UV bake sequence on one representative planar prop and one curved or occluded asset, with measured before/after images and resource cost. Then apply it to new assets. Rework existing assets when they are next edited, prioritizing close, visibly blurred or inconsistent surfaces; record their missing views before replacement. Expand in batches only after the lead reviews quality and target-phone cost. The 12/20-view and map workflow is a specification for future work, not a claim that every current asset or tool path has passed it.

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

Built by a script in `scripts/models/`, from the three pictures of the vehicle. `kit.py` holds the shape and atlas tools, `car.py` the parts the car and jeep share. Copy the closest script, measure the new pictures in pixels, and run it. It writes the model, both textures, the material and the .blend.

1. Look at it with `scripts/models/preview.py` from the side, front, rear and a corner.
2. Keep these names, because game code finds them: `Socket_Seat_Driver`, `Socket_Rear`, `Steering` (`Steering_L` and `Steering_R` on four wheels), `Handlebar` or `Wheel_Turn`, `Socket_Wheel_*`, `Spin_*`, and `Glass` for windows.
3. Name where the driver touches it with `touch()` from `kit.py`: `Socket_Grip_L/R` in the middle of the bar on the part that turns, `Socket_Peg_L/R` under the ball of the foot, on something solid you can see. The riding clips read these places, so rebake all six sizes with `animate.py` after moving one. See Contact.
4. Add one line in `scripts/vehicles.gd` and one button in `app/src/ui/phone.js`.

## Building and map tile

Build on a 1 m grid. Doors are 2.2 m high and 1 m wide, storeys 3.2 m. Collision is simple boxes, never the visible mesh. Tiles are 250 × 250 m and meet edge to edge, so roads and ground heights must match at the borders. See [map](../concept/map.md).

## Animation and reaction

See the reaction plan in [hero](hero.md). Add clips in `scripts/hero/animate.py`, never by hand in the .blend, because a rebuild replaces it. Bake both sizes, run `check_motion.py`, then look at the frames.

## Interface

Screens, buttons and icons belong to the app only. See [interface](interface.md).
