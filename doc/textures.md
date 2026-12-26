# Sharp textures: what we know and how to do it

For every agent that makes or changes an object. Written on 25 December 2026 from engine manuals, art wikis and research papers, plus our own measurements. Facts carry a number in brackets that points to the references. What has no number is our own measurement, calculation or decision.

## The short version

1. **Sharpness is not picture size.** It is how many texture pixels land on one centimetre of surface. A 2048 sheet that is half empty, or shared by a whole street, looks worse than a full 512 sheet on one small thing.
2. **Fill the sheet.** Cut the object into parts, turn them, pack them tight. Give the face and hands more, hidden places less.
3. **Paint every part from a picture that looks straight at it.** Never stretch one view round a corner.
4. **Large surfaces repeat a small sharp piece.** A wall never gets one picture for the whole building.
5. **Paint the shadows of small shapes into the colour.** Folds, seams and gaps then read well on a cheap phone without extra maps.
6. **Give every surface fine grain.** One small repeating tile makes flat paint feel like a real thing. See [Fine grain](#fine-grain-why-a-surface-feels-alive).

## How sharp is sharp enough

The screen decides. Our camera opens 46° from top to bottom and stands 4.8 m behind the hero. On a phone 1080 pixels high, one metre at distance d metres covers about 1270 / d screen pixels. More texture than that cannot be seen and only costs memory.

| Seen from | Screen pixels per cm | Needed for |
|---|---|---|
| 1.2 m | 10.6 | a face in the hero picker or a close talk |
| 3 m | 4.2 | the wall or stall you walk past |
| 4.8 m | 2.6 | the hero in play |
| 10 m | 1.3 | the other side of the street |
| 40 m | 0.3 | upper floors, far houses |
| 200 m | 0.06 | towers on the skyline |

For comparison, one large engine maker aims at about 5 pixels per cm for most things and more for characters, vehicles and anything seen close up [1]. That is for PC and console. Nobody we found publishes one number for phones, so these targets come from our own camera.

| Object | Aim, pixels per cm | We had on 25 December 2026 |
|---|---|---|
| Face of a person | 10 or more | 4 |
| Clothes, arms, legs | 5 to 6 | 2.6 |
| Hands | 8 | 4 |
| Hero in play | 6 | 6.0 (Tiger) |
| Vehicle | 3 | 1.2 to 1.8 |
| Small prop, stall, sign | 3 | 0.7 to 1.7 |
| House up to 4 m high | 3 to 4, by repeating pieces | 0.2 to 0.4 |
| House above 4 m, tower | 0.5 to 1, by repeating pieces | 0.05 to 0.15 |

Measure with `scripts/tools/picture_detail.py`. Things that stand side by side must have a similar value, or the blurred one looks broken [1].

## Which method for which object

| Object | Method |
|---|---|
| Person, animal, hero | Own sheet. Pictures of front, side and back, each painted on the surface it faces. Packed parts |
| Hands, feet, ears | One shared shape. Own close-up picture, because the whole-body picture is too small for them |
| Vehicle, stall, machine | Own sheet from five views. Mirror left and right, and repeat wheels, lights and seats |
| House, shop, tower | **Pieces that repeat**: one sheet with plaster, brick, window, door, shutter, cornice, railing and sign strips. The wall uses them again and again [2] [3] |
| Road, ground, roof, water | A repeating square picture, with a second large soft picture to hide the repeat [4] |
| Far things | A small sheet of their own. Never load the near one |

## Making the pictures

1. **Order big, single-purpose pictures.** A head alone at 700 pixels high beats a head inside a whole-body picture at 150.
2. **All views at one scale**, on flat grey, with even light and no cast shadows. Light painted into the colour looks wrong at night and in rain. Research tools have a separate step that takes the light out again [5]. We ask for flat light from the start.
3. **Order a height map of the same picture**: near is light, far is dark, no fur, no pattern, no light from one side. The image tool makes it from the finished painting. It drifts by up to 30 pixels, so our code lines it up by the outlines.
4. **Never enlarge a small picture to call it sharp.** Enlarging tools invent detail, each view differently. If a part is blurred, order a close-up.

The wording is in [prompts](../concept/prompts.md).

## Twelve angles

A rule for every new or remade object, by the author's order of 25 December 2026.

| Number | Turn | Height | Number | Turn | Height |
|---|---|---|---|---|---|
| 1 front | 0° | level | 7 left | 270° | level |
| 2 | 45° | level | 8 | 315° | level |
| 3 right | 90° | level | 9 top | 0° | straight down |
| 4 | 135° | level | 10 bottom | 0° | straight up |
| 5 back | 180° | level | 11 | 45° | 40° from above |
| 6 | 225° | level | 12 | 225° | 40° from above |

**What the mannequin showed.** We took a shape we know exactly, made depth maps of it, built it again from those maps alone and measured the distance to the true surface.

| Angles | Head not seen | Body not seen | Head, mean error at 0 / 2 / 5 % drawing fault | Body, the same |
|---|---|---|---|---|
| 3 | 25.1 % | 25.9 % | 0.7 / 1.2 / 2.6 mm | 3.3 / 5.5 / 13.4 mm |
| 4 level | 12.3 % | 15.7 % | | |
| 8 level | 9.0 % | 3.8 % | | |
| 12 in one flat ring | 8.7 % | 3.9 % | | 2.5 / 4.6 / 9.0 mm |
| **12 at mixed heights** | **0.0 %** | **0.8 %** | 0.5 / 0.8 / 2.3 mm | 2.5 / 4.6 / 9.3 mm |
| 20 at mixed heights | 0.0 % | 0.5 % | | 2.6 / 4.6 / 12.1 mm |
| 26 | 0.0 % | 0.3 % | 0.5 / 0.8 / 1.9 mm | |

**What it means**

- Height matters more than number. Twelve in one ring miss the crown, the chin and the armpits. Twelve at mixed heights miss almost nothing.
- 12 mixed is our standard. 20 is for objects with many hollows, or when more than 1 % is still unseen. The author's own research advises 18 to 20 for the same reason.
- Agreement between drawings matters more than number. With drawings 5 % off, 20 angles were worse on the body than 12.
- A real photo scan takes 40 to 100 photos because it has to find the camera and the shape by itself. We know both, because the guides come from our own model.

**How to get angles that agree**

1. Build a rough shape from front, side and back.
2. Render that rough shape in grey from all 12 angles, at one scale.
3. Give the painter each grey picture as the guide, together with the approved front picture, and ask for the painting and the depth map in exactly that outline.
4. `rig360` lays every painting and every depth map on the model by itself: width, height, place, then a soft pull so that eye lies on eye. After this the outlines must overlap 90 % or more. Below that the angle is painted again.
5. Line up features between the angles. In `head_marks.py` these are `eye` and `lines`: nostril, mouth, chin. Without this a wolf gets two mouths.
6. Merge the depth maps. Each angle counts most where it looks straight at the surface.
7. One picture alone paints an eye, a mouth or a sign. Two pictures are never mixed there.

**Limits to reach:** outlines agree 90 % or more after laying on, features within 5 pixels between angles, mean error on the mannequin 1.5 mm or less for a head and 5 mm or less for a body.

**State:** the 18 city people have front, side and back heads with depth maps. The wolf is the first with the six other angles. Full bodies and all other objects are still to be done.

### Reading a picture: the ruler

Outlines and landmarks are read from a piece of the picture under a ruler, enlarged: `sh scripts/tools/ruler.sh <picture> <left> <top> <width> <height> [mm] [mm per pixel]`.

| Between lines | For |
|---|---|
| 10 mm | most things: ears, horns, beard, clothes, body, objects |
| 5 mm | face: mouth, nose, chin, and hands and feet |
| 2 mm | eyes and lips |

Finer than 1 mm brings nothing: one dot of a head picture is about 0.7 mm. The ruler is for reading only. It is not the mesh.
A 73 mm ruler over the whole picture was not enough: it put turban paint on the Nilgai's ear and the root of the beard through the mouth.

- Put an outline 1 or 2 pixels inside the real edge, so that no neighbour's paint comes along.
- The root of a beard or horn must end inside the head. Look at the model in plain grey from four sides: a hole or a box at the mouth shows there first.
- A finer mesh is not the same as more detail. With at most 10 mm between points all round, the mean loss on three heads went from 1.7-2.9 mm to 1.2-2.0 mm for about twice the triangles, and wrong bumps of the depth map came along. More correct angles come first, a finer mesh second.

## The photo rig

`scripts/tools/rig360.py` works like a photo studio with a ring of cameras, but on our own model and without a person.

| Step | What happens | Where |
|---|---|---|
| 1 | The rough model is rendered from every angle, painted and in clay | `scripts/hero/head_guides.py` for heads |
| 2 | The painter paints over each guide and makes its depth map | [prompts](../concept/prompts.md) |
| 3 | The studio ground is found and removed | `figure` |
| 4 | Painting and depth map are laid on the model | `look`, `bend` |
| 5 | Points move to the height the depth maps agree on, by a few millimetres | `shape` |
| 6 | Every place on the sheet takes its paint from the view that looks straightest at it | `cover` |
| 7 | The noise filter cleans what is left | `clean` |

The points keep their number, bones and place on the sheet. So a wrapped model keeps every animation.

## Clean texture

A must for every texture, by the author's order of 25 December 2026.

| Fault | Where it comes from | What removes it |
|---|---|---|
| Two mouths, double eye | Two pictures that do not line up are mixed | One owner for each feature (`keep`), and `bend` |
| Stripes down the neck or under the jaw | Paint from a view that sees the place almost edge-on | Paint from a straighter view, else `clean` |
| Jagged or torn patch edge | Hard change from one view to the next | Colour flows softly over, hair and seams come from one view |
| Eye or lip colour in the wrong place | The rim of a view shows something that belongs elsewhere | Views paint only what they see openly (`SEEN`) |
| Grey patches | Studio ground on the sheet | `figure` cuts it, paint is grown past the edge |

`clean` finds places that no side saw better than about 20°, and places where all lines run one way without any change. It takes the false detail out, lets the colour flow in from around and mirrors real grain in from the nearest good place. Eyes, nose and mouth are never touched.

The filter repairs small places. When it has to clean more than 5 % of a sheet, order another angle instead.

## From pictures to a sharp surface

- **Weigh the views by angle.** Each texel takes colour from the pictures that face it. Research blends with the cosine of the angle between surface and view, raised to a power. A power of 6 for the last pass keeps detail, a low power gives soft ghosts [6].
- **Never blend an eye, a badge or writing.** Take it from one picture. Both views must place it at the same point of the surface.
- **How many views.** Good automatic tools use 8 to 12 views [5] [7]. We use 3 for a head and order extra pictures for hands, feet and ears.
- **Places no view sees** are filled from their neighbours on the surface, not on the flat sheet [5] [7]. Behind the ear, under the arm and between the legs are the usual ones.
- **Shape and paint must agree.** A drawn nose on a flat face looks deformed from the side. The height map gives the brow, eye holes, nose, cheeks, folds and pockets.
- **Small shapes go into the colour.** Many stylised and phone games paint the soft shadow of folds and gaps into the colour picture [8]. We do this from the height map, gently, and never with a light direction.

## Fine grain: why a surface feels alive

This is the quality the author wants everywhere: every surface should feel alive, like something you could touch. The effect has several names. **Film grain** is the look of old film, **noise texture** or **stipple grain** is the same idea on a surface, and in app design it belongs to tactile or skeuomorphic style.

**Why the eye believes it**

- **It breaks flat perfection.** A screen shows perfectly even colour, and nothing in the real world is even. Tiny uneven dots read as matte paint, cloth, skin, stone or metal.
- **It hides stripes.** A smooth fade shows bands of colour on a screen. Fine noise mixes the neighbouring shades. This is called dithering.
- **It wakes the memory of touch.** Rough things scatter light unevenly. Small changes of light and dark suggest weight and roughness, even on a flat picture.

**Kinds of grain**

| Name | Looks like | Use here |
|---|---|---|
| Fine even grain | matte paint, skin, plastic | vehicles, walls, bare skin |
| Woven grain | threads crossing | shirts, turbans, awnings |
| Strands | short lines in one direction | fur, hair, dry grass, wood |
| Perlin or simplex noise | clouds, stone, paper fibre, no hard dots | ground, plaster, rock, water |
| Riso grain | coarse ink specks from stencil printing | posters and shop signs only |
| Grainy gradient | soft colour fade with light grain on top | sky, app backgrounds |
| `feTurbulence` | noise made by the browser itself | web pages only, not in our app or game |

**How we do it in the game**

1. **Grain belongs to the surface, not to the screen.** It is fixed to the object and moves with it. Grain over the whole picture crawls when the camera moves, costs a pass over every pixel, and makes a small screen look dirty.
2. **One small grey tile that repeats**, 128 or 256 pixels, shared by all objects. Its average is exactly middle grey, so it never changes the colour of a thing. The shader multiplies the colour by it.
3. **Do not bake fine grain into the big sheet.** Phone compression smears it, it makes the file larger, and it is never as sharp as a repeating tile.
4. **Its size is measured in centimetres, not in picture pixels.** Then a hand and a wall have the same fineness.
5. **Keep it quiet.** Start with 3 to 5 % lighter and darker on skin and paint, 6 to 8 % on cloth and fur, 8 to 12 % on plaster, stone and road. If you notice the grain before the object, it is too strong.
6. **Vary the shine too**, by about 5 %. A real surface catches light unevenly, and this does more for metal and leather than colour does.
7. **Let it fade out** between about 5 and 9 m. Beyond that a dot is smaller than a pixel and would flicker. Mipmaps must be on.
8. **Three sizes together look real:** large soft patches of colour, medium marks such as folds, stains and wear, and fine grain on top. Grain alone on a flat colour still looks fake.
9. **Never on** eyes, glass, lamps, wet spots and small writing. These should be clean, and the contrast makes the rest look rougher.
10. **On Low** the grain may be switched off if it costs frames. Measure first: it is one more texture read per pixel.

In the app, the smoked-glass pills and circles may carry the same tile at 2 to 4 %. It is a small repeated picture, never a live filter.

**State:** decided on 25 December 2026, not built yet. The strengths above are starting values and must be checked on a phone. Water, ground and road already use shared noise.

## Laying out the sheet

- **Keep parts straight and simple.** They pack better and lose less in the distance [9] [10].
- **Cut on hard edges and hidden places**: inside of the arm, inside of the leg, under the hem, back of the head [9].
- **Space between parts.** Mipmaps mix neighbours. A common minimum for the coloured margin is 2 pixels on a 256 sheet, 4 on 512, 8 on 1024 and 16 on 2048, with twice that between parts [10]. We use less between parts and let the colour of each part run on 14 pixels into the empty places, so nothing dark shines through far away.
- **Fill all empty ground** with a similar colour [10].
- **Use the same place twice** for left and right, but not for writing, badges or faces.
- **Aim for 70 % of the sheet or more.** Below 50 % the sheet is wasted.

## What it costs on the phone

| Sheet | In memory, compressed, with mipmaps [11] |
|---|---|
| 512 | about 0.33 MB |
| 1024 | 1.33 MB |
| 2048 | 5.33 MB |

- Four times the pixels cost four times the memory. Pack better first, enlarge last.
- Mipmaps cost a third more memory, and save time and flicker [9]. Always on for 3D.
- Our renderer uses ETC2 on Android. The sharper ASTC option of the engine is **not available** in the Compatibility renderer [11]. Very fine noise and thin lines suffer most, so keep them a little softer and slightly larger.
- Nothing above 4096 on phones [11]. In this game nothing above 2048, and that only with a yes from the lead agent.
- Roughness, metal and shade share one small picture, one per colour channel [9]. A quarter of the colour size is enough.
- No normal maps on people and props for now: a second sheet for every object is too much for a phone with 1 GB. Test one before changing this.
- Smoothing at flat angles above 2x costs a lot [9]. Use it for roads only.

## Automatic flow

| Step | Tool |
|---|---|
| Line up height map and painting, build the head | `scripts/hero/heads.py`, landmarks in `head_marks.py` |
| Shared hand and feet | `scripts/hero/hands.py`, `footwear.py` |
| Cut into parts, pack, sharpen, fill the ground | `scripts/hero/sheet.py` |
| Lay paintings from all angles round the model, clean the sheet | `scripts/tools/rig360.py` |
| Measure sharpness and use of the sheet | `scripts/tools/picture_detail.py` |
| Find stretched, dark and open places | `scripts/models/quality.py` |

New objects follow the same order: pictures, height map, shape, paint by angle, pack, measure, look at it from four sides and up close.

## Before you call it done

- [ ] Sharpness meets the table, and the face and hands have the most.
- [ ] At least 70 % of the sheet is used, or you can say why not.
- [ ] It went through the noise filter, and you looked at the flat sheet: nothing drawn twice, no stripes, no torn edges, no specks, no grey ground.
- [ ] No painted light from one side.
- [ ] It fits beside its neighbours: neither sharper nor softer.
- [ ] You looked at it up close, from the play camera and from far away.

## Not known yet

- Sheet sizes of the old GTA characters. We found no reliable source, so do not quote one.
- How much normal maps would cost and gain on our weakest phone.
- Houses, towers and vehicles still have the old, soft sheets. Repeating pieces for houses are the next large gain.

## References

1. CryEngine manual, Texels per metre, read as a search extract only: cryengine.com/docs
2. Roblox Creator Hub, Develop polished assets: create.roblox.com/docs
3. Meshy 3D glossary, Trim sheet: meshy.ai/3d-glossary/trim-sheet
4. O3DE manual, Terrain detail material: docs.o3de.org
5. Hunyuan3D 2.0, 2025: arxiv.org/abs/2501.12202
6. Text-Guided Texturing by Synchronized Multi-View Diffusion, 2023: arxiv.org/abs/2311.12891
7. MVPaint, 2024: arxiv.org/abs/2411.02336
8. Polycount forum, shade in the colour picture: polycount.com/discussion/comment/2783692
9. Android developers, Optimise textures: developer.android.com/games/optimize/textures
10. Polycount wiki, Edge padding and Texture coordinates: wiki.polycount.com
11. Godot manual, Importing images: docs.godotengine.org
