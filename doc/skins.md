# Costumes by colour mask

One painted body can wear any number of costumes. We do not paint a new picture for each one. A small **mask** says which pixel belongs to which part, and a list of colours says how each part looks. A new costume for an event is a few lines of text.

## The idea in one minute

| Tiger's paint | Tiger's mask |
|---|---|
| ![paint](../assets/heroes/textures/Tiger.webp) | ![mask](../assets/skins/Tiger_MASK.webp) |

Both pictures have the same layout: a pixel in the mask talks about the same pixel in the paint. The mask is never seen in the game. Its colours are only names:

| Colour in the mask | Part | Word in the list |
|---|---|---|
| red | jacket or coat | `main` |
| green | vest and trousers | `second` |
| blue | gold embroidery, borders, buttons | `trim` |
| white | fur | `fur` |
| black | stays as painted: eyes, nose, stripes, claws, shirt, scarf | none |

While the game draws the hero, a small program on the graphics chip, the shader, does this for every pixel:

1. Read the mask. Black: show the paint and stop.
2. Look up the new colour of that part.
3. Take light and shadow from the first paint, so folds, seams and hair stay.
4. If the costume has a pattern, print it on the cloth.

So the picture is not changed. The colours are chosen again each time, and that is why we can reprogram them.

**Why it is good for the game.** Every costume of a hero shares one mask. A mask is about 0.3 MB in the project and about 1.4 MB in phone memory while worn. A new costume adds almost nothing to the download, and old bodies get a new look.

## Add a costume

Open [skins.json](../assets/skins/skins.json) and add one entry under the hero's name:

```json
{"id":"royal", "title":"Royal blue", "main":"#223A7C", "second":"#E6DAC0"}
```

A part you leave out keeps its first colour. The costume then appears by itself as a round button on the hero page.

| Word | Meaning |
|---|---|
| `id` | short name in small letters. It is saved on the player's phone, so **never change or reuse it** after a release |
| `title` | the name read out for the button |
| `main` `second` `trim` `fur` | new colours, like `#A3182A` |
| `print` | a pattern: `bandhani`, `leheriya`, `checks`, `stars` or `splash` |
| `print_colour` | colour of the pattern |
| `print_size` | how often it repeats over the picture. Bigger number, smaller pattern. Usual: 5 to 10 |
| `print_on` | `main` (usual), `second` or `both`. That cloth needs its own colour too |
| `shine` | 0 to 1, makes the cloth smoother, like silk |
| `glow` | makes the trim give light. 0.5 is soft |
| `from` `until` | the first and last day of an event, like `2027-03-18` |

## Add a costume for an event

Put it under `"*"` and every hero with a mask gets it:

```json
{"id":"holi", "title":"Holi", "main":"#E23D84", "second":"#F4EFE6", "trim":"#F2B632",
 "print":"splash", "print_colour":"#29B6C8", "print_size":5, "print_on":"both",
 "from":"2027-03-18", "until":"2027-03-25"}
```

- It shows only from the first to the last day, with a marigold dot on its button.
- Who wore it once keeps it after the event.
- The dates use the phone's own clock. There is no server.
- Send it to players with a normal Play release before the event starts. The game opens and closes it by itself.
- Keep old events in the list, or players lose what they kept. To bring one back next year, change its dates.

## Look and check

1. `python3 scripts/hero/check_skins.py` finds wrong colours, dates and names. The app build runs it too and stops on a mistake.
2. See all costumes of one hero in about a minute, without building: `sh scripts/tools/mac_check.sh run blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview_skins.py -- Tiger`, then open `tmp/skins_Tiger.png`. The rig file for each hero is Tiger Male, Tigress Female, and the hero's own name for the other four.
3. Build the app and run the `skins` part of the touch test, see [testing](testing.md).

## Make a mask

`blender -b --factory-startup --python-exit-code 1 -P scripts/hero/skin_masks.py -- Tiger`

- It reads the paint and finds the parts by itself: gold from the metal picture, cloth by its place and colour, fur by its warm colour. It also writes the average first colour of each part to `masks.json`, which the shader needs.
- The coat, the vest and the trousers can have nearly the same first colour, so the inner edge of the coat is measured by hand once for each hero, in `EDGE`. The script moves that line onto the painted border. A new hero needs its own line.
- Run it again after the hero's paint changes. Then look at the mask: clean edges, nothing red on the vest, black eyes.
- The mask must be saved **lossless**. Normal WebP smears the colours at the edges, and a coloured line shows around the gold.
- Do not use transparency in the mask. WebP throws colours away under transparent pixels.
- The importer keeps it in high quality for the same reason. The setting is in the `.import` file.

Only the six heroes have masks today. Outfits and townspeople are painted with another layout, so each needs its own rules for finding the parts. Fox, Goat, Langur and Buffalo still use two finished pictures each from `people_colours.py`.

## Where everything is

| File | Job |
|---|---|
| `assets/skins/skins.json` | the costumes. For most work this is the only file you change |
| `assets/skins/<Hero>_MASK.webp` | the masks |
| `assets/skins/masks.json` | average first colours, written by the mask script |
| `assets/skins/patterns/` | small grey tiles that repeat, drawn in `patterns` of `skin_masks.py` |
| `assets/skins/Skin.gdshader` | the program on the graphics chip |
| `scripts/skins.gd` | reads the list, knows what is open today, dresses the body |
| `app/src/ui/creator.js`, `swatch` in `theme.js` | the round colour buttons |

A look is written as hero and costume together, `Tiger:royal`. That text goes from the app to the game and into the save file. `Tiger` alone means the first colours, which use the normal material and cost nothing extra.
