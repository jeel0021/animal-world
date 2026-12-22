# Picture prompts

One batch at a time. Copy one box to the image agent. When the pictures are in the folder, delete that box from this page.

Batches 1, 2 and 6 are done. Their pictures are in `concept/heroes/`, `concept/map/` and `concept/ui/`. Batches 3 to 5 can go once the author approves the world look in `concept/map/`. Review their wording then.

## Batch 3 · Vehicles, 12 pictures, after Batch 2 is approved

```text
Task: IMAGE GENERATION ONLY. 12 source pictures for 4 original Indian vehicles.

Project: /Users/jilkumar/Documents/checks/test check/Monsoon
Style references: concept/style/hero_style.webp and concept/map/old_city.webp.

Only make pictures. Do not open Blender or Godot, run project scripts, edit or
delete existing files, or commit.

For each vehicle make 3 pictures, flat #808080 background, soft even light:
1. <name>_side.webp, 1536 x 1024: exact RIGHT SIDE view, filling most of the width.
2. <name>_ends.webp, 1536 x 1024: exact FRONT, exact BACK and exact TOP view, all at
   one scale, not touching.
3. <name>_parts.webp, 1024 x 1024, 2 x 2 grid: one wheel from the side / steering
   wheel or handlebar from the front / seat from the front / one headlight and one
   tail light.
Flat blueprint views with no perspective, wheels straight, doors closed, no driver.

Style: grown-up, stylized-realistic, painted metal with light wear and dust at the
bottom. Clean strong shapes. Not cartoon, not toy-like.

- motorcycle: classic Indian commuter-cruiser, deep maroon tank with gold pinstripes,
  brown leather seat for two, 2.05 m long.
- auto: three-wheel auto-rickshaw, green body, yellow canvas roof, open sides, painted
  floral border, 2.65 m long.
- hatchback: small boxy Indian family car, faded sky blue, roof rack, 3.4 m long.
- jeep: open-top off-road jeep, olive and cream, spare wheel at the back, 3.9 m long.

Original designs only. No real brands, badges, logos, letters or readable number
plates. Leave the plates blank.

Save all 12 as lossless WebP in concept/vehicles/. Remake any view with perspective or
details that do not match the side view. List the paths with pixel sizes, STOP.
```

## Batch 4 · Old City kit, 10 pictures, after Batch 2 is approved

```text
Task: IMAGE GENERATION ONLY. 10 source pictures for one Old City street block.

Project: /Users/jilkumar/Documents/checks/test check/Monsoon
Style references: concept/map/old_city.webp and concept/style/hero_style.webp. Every
building must look like it stands on that street.

Only make pictures. Do not open Blender or Godot, run project scripts, edit or
delete existing files, or commit.

Pictures 1 to 6, 1536 x 1024, one building each: exact flat FRONT on the left, exact
RIGHT SIDE on the right, same scale, no perspective, flat #808080 background, soft
even light. Every door is 2.2 m high and every floor 3.2 m, so sizes match.
1. shop_house.webp: 2 floors, shop shutter below, wooden balcony above, 6 m wide
2. sweet_shop.webp: 1 floor, striped awning, glass counter, 5 m wide
3. haveli.webp: 3 floors, carved arches and jharokha windows, 10 m wide
4. apartment.webp: 4 floors, laundry, water tank, air coolers, 9 m wide
5. garage.webp: tin roof workshop, wide open door, tyres outside, 9 m wide
6. chai_tapri.webp: small wooden tea stall with cloth roof, 2.4 m wide

Pictures 7 and 8, 1536 x 1024, props in a clear grid, exact front views, not touching:
7. street_props.webp: electric pole with transformer, street lamp, bench, plastic
   stool, water drum, dustbin, handcart, crates, stacked tyres, blank signboard
8. plants.webp: banyan branch card, neem branch card, palm leaf, tulsi pot, marigold
   pot, bush, grass clump, hanging vines

Pictures 9 and 10, 1024 x 1024, 2 x 2 grid of SEAMLESS square surfaces seen straight
from above or front, edges tile perfectly, no shadows:
9. ground.webp: patched asphalt / stone paving / packed dirt / dry grass
10. walls.webp: old lime plaster / painted plaster / worn brick / rusty tin sheet

Signs blank, no letters, logos, flags or religious symbols.

Save all 10 as lossless WebP in concept/buildings/. List paths with pixel sizes, STOP.
```

## Batch 5 · Townspeople, 6 pictures, after Batch 2 is approved

```text
Task: IMAGE GENERATION ONLY. 6 character concept sheets for townspeople.

Project: /Users/jilkumar/Documents/checks/test check/Monsoon
Style and layout reference: concept/heroes/tiger_body.webp (men) and
concept/heroes/tigress_body.webp (women). Same canvas, scale, A-pose and #808080
background. Exact FRONT on the left, exact BACK on the right, NO TAIL.

Only make pictures. Do not open Blender or Godot, run project scripts, edit or
delete existing files, or commit.

They are ordinary people, so clothes are simpler and more worn than the heroes'.
1. npc_langur_chai.webp: langur man, checked lungi, vest, towel on the shoulder
2. npc_goat_driver.webp: goat man, khaki auto driver shirt and trousers
3. npc_buffalo_farmer.webp: heavy buffalo man, white kurta, dhoti, faded turban
4. npc_fox_shopkeeper.webp: fox woman, teal salwar kameez, no dupatta
5. npc_lioness_police.webp: lioness, plain khaki police uniform, blank badge
6. npc_wolf_goon.webp: wolf man, black shirt with rolled sleeves, chain, jeans

Grown-up, stylized-realistic. No text, real badges, flags, weapons or props.

Save all 6 as lossless WebP in concept/people/. List paths with pixel sizes, STOP.
```
