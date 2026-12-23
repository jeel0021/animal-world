# Picture prompts

The author allowed on 2026-12-23 that the working agent briefs the image agent directly (Astra 6.3, medium). Send **the shared top** plus **one batch**. Look at every picture before the next batch goes out. When a batch is in the folder and checked, delete it here and tick it in [assets](../doc/assets.md).

Batches 1 to 8 are done. Batches 9 to 15 are every picture the [island map](map.md) still needs, in building order.

## Shared top

```text
Task: IMAGE GENERATION ONLY, for a phone game set on an original Indian island.

Project: /Users/jilkumar/Documents/checks/test check/Monsoon
Look first at concept/map/island_map.webp (the whole island) and at the style
references named in the batch. Every picture must look like it stands in that world:
stylized-realistic, hand-painted surfaces, warm colours, worn edges.

Only make pictures. Do not open Blender or Godot, run project scripts, edit or
delete existing files, or commit. Do not start other agents.

MUST: every object gets ALL its views, drawn like an engineer's plan with your image
tool: front, right, back, left, top, and bottom when it can be seen from below. They come
as three pictures of the same kind and layout:
  <name>.webp       front and right (right side: front points left)
  <name>_back.webp  back and left (left side: front points right)
  <name>_top.webp   top (front points down) and bottom (front points up)
All views of one thing have one scale. Each part has the same place, size and colour in
every view. Open the first picture while you draw the next ones. Never mirror a view when
the sides differ, never leave one out. Below, "front and side" always means the first
picture; make the other two as well.

Three kinds of picture. Each line of the batch says which kind:
SHEET: 1536 x 1024. Exactly 4 items in 4 equal columns. Top row: exact FRONT view.
  Bottom row: exact RIGHT SIDE view of the same item directly below, same scale,
  same details. Nothing touches or crosses a column.
BUILDING: 1536 x 1024. One thing only. Exact flat FRONT on the left, exact RIGHT SIDE
  on the right, same scale, bases on one line. Doors are 2.2 m high, floors 3.2 m.
SURFACE: 1024 x 1024. 2 x 2 grid of SEAMLESS square surfaces seen straight on. Each
  square tiles perfectly with itself. No shadows, no single feature that stands out.

SHEET and BUILDING: flat #808080 background, soft even light, no cast shadows, no
perspective, straight like an engineering drawing, whole object visible with a margin.

Our own designs only. No people or animals. No letters, numbers, logos, brands, flags
or religious symbols. Signs, plates and screens stay blank.

Look at each picture after you make it. Remake it if a view has perspective, if the
side does not match the front, if items touch, or if something is cut off.
Save as lossless WebP under the exact names given. List the paths with pixel sizes, STOP.
```

## Batch 9 · Ground, coast and roads, 10 pictures

```text
Style references: concept/map/hills.webp, beach.webp, village.webp.
Save in concept/buildings/:
1. ground_wild.webp, SURFACE: lush short grass / dry sand / jungle floor with leaves /
   wet dark mud
2. ground_rock.webp, SURFACE: grey-brown cliff rock / mossy rock / gravel / farm soil
   in straight furrows
3. ground_road.webp, SURFACE: clean dark asphalt / pale concrete slabs / red-brown
   pavement tiles / rough stone fort blocks
4. ground_field.webp, SURFACE, seen straight from above: ripe yellow rice / young green
   rice / tea bushes in rows / lily pads on dark water
Save in concept/props/:
5. rocks.webp, SHEET: mossy boulder, 1.5 m / tall cliff rock, 8 m / wide cliff rock,
   6 m / sea rock with dark wet base, 3 m
6. trees_wild.webp, SHEET: coconut palm, 9 m / tall jungle tree with buttress roots,
   12 m / hill pine, 9 m / mangrove on stilt roots, 5 m
7. plants_wild.webp, SHEET: reed clump, 2 m / fern, 1 m / banana plant, 3 m / flowering
   bush, 1.5 m
8. road_edge.webp, SHEET: metal crash barrier, 3 m / black and white concrete road
   block, 1 m / blank milestone, 80 cm / blank road sign on two poles, 4 m
9. road_city.webp, SHEET: traffic light, 5 m / tall highway lamp, 8 m / bus stop
   shelter, 4 m / small stone roundabout fountain, 4 m
10. road_bridge.webp, SHEET: concrete bridge rail piece, 4 m / concrete bridge pillar,
   8 m / overhead metro pillar, 8 m / fuel pump, 2 m
```

## Batch 10 · Landmarks, 10 pictures

```text
Style references: concept/map/hills.webp, modern_city.webp, old_city.webp.
Save in concept/buildings/, all BUILDING:
1. fort_gate.webp: ruined hill fort gate with two round towers, 14 m high
2. fort_tower.webp: broken round fort tower with a small domed top, 12 m high
3. city_gate.webp: Old City sandstone gate, one tall arch for cars, 11 m high
4. mahal.webp: palace with one big dome, four small domes and arches, 18 m high
5. step_tower.webp: old stepped stone tower, plain carved bands, 26 m high
6. dam.webp: one concrete dam section with spillway gate and walkway, 20 m high
7. lighthouse.webp: red and white lighthouse with lamp room, 24 m high
8. control_tower.webp: airport control tower, 26 m high
9. stadium.webp: one stadium segment, seats on the inside, white roof edge, 16 m
   high. FRONT is the outside, RIGHT SIDE is the cut profile
10. chimney.webp: red and white factory chimney with ladder, 40 m high
```

## Batch 11 · Suryanagar city, 8 pictures

```text
Style reference: concept/map/modern_city.webp.
Save in concept/buildings/, all BUILDING:
1. tower_glass.webp: blue glass tower, 20 floors, 24 m wide
2. tower_round.webp: tower with one rounded glass corner, 16 floors, 22 m wide
3. tower_flats.webp: apartment tower with balconies, 12 floors, 18 m wide
4. office.webp: wide low office, 5 floors, 24 m wide
5. mall.webp: shopping centre with glass entrance, 3 floors, 26 m wide
6. city_shops.webp: three modern shops under two office floors, 14 m wide
7. metro_station.webp: raised metro station with stairs, 20 m wide
Save in concept/props/:
8. props_city.webp, SHEET: food truck, 5 m / newspaper stand, 2 m / long planter with
   flowers, 2 m / blank billboard on a pole, 8 m
```

## Batch 12 · Port and industrial area, 8 pictures

```text
Style references: concept/map/modern_city.webp, concept/buildings/garage.webp.
Save in concept/buildings/, all BUILDING:
1. port_crane.webp: yellow quay crane on four legs, 30 m high
2. warehouse.webp: port warehouse with two roller doors, 20 m wide
3. cargo_ship.webp: red and black cargo ship with white bridge, 80 m long. FRONT is the
   bow, make the RIGHT SIDE as wide as fits, same height in both views
4. factory.webp: factory hall with saw-tooth roof, 24 m wide
5. blue_shed.webp: open steel shed with blue sheet roof, 18 m wide
6. storage_tank.webp: white round tank with spiral stairs, 10 m high
Save in concept/props/:
7. props_port.webp, SHEET: blank shipping container, 6 m / forklift, 3 m / iron
   mooring post, 60 cm / stack of wooden pallets, 1.2 m
8. props_factory.webp, SHEET: pipe rack piece, 5 m / gas cylinder cage, 2 m / metal
   mesh fence piece, 3 m / electric transformer box, 2 m
```

## Batch 13 · Airport, 6 pictures

```text
Style reference: concept/map/modern_city.webp.
Save in concept/buildings/, all BUILDING:
1. terminal.webp: one repeating section of a terminal with a wavy white roof and glass
   front, 24 m wide, 14 m high
2. hangar.webp: aircraft hangar with arched roof and open door, 26 m wide
3. airliner.webp: blank white passenger plane with one orange stripe, 36 m long
4. small_plane.webp: single propeller plane, cream and teal, 8 m long
Save in concept/props/:
5. props_airport.webp, SHEET: passenger stairs truck, 6 m / baggage tug with one cart,
   5 m / runway light, 50 cm / striped wind sock on a pole, 5 m
6. props_waiting.webp, SHEET: row of waiting seats, 2 m / luggage trolley, 1.2 m /
   queue post with belt, 1 m / blank flight screen on a stand, 2.5 m
```

## Batch 14 · Farmland, villages and lake, 8 pictures

```text
Style references: concept/map/village.webp, beach.webp.
Save in concept/buildings/, all BUILDING:
1. village_house.webp: mud and brick house, tiled roof, porch on posts, 8 m wide
2. village_hut.webp: small round-edged hut with straw roof, 5 m wide
3. farm_barn.webp: open brick barn with hay loft, 9 m wide
4. lake_house.webp: wooden fishing house on stilts, red tiled roof, 7 m wide
Save in concept/props/:
5. village_farm.webp, SHEET: bullock cart, 3 m / haystack, 2 m / wooden plough, 2 m /
   stick fence piece, 2 m
6. village_home.webp, SHEET: stone well with bucket, 1.5 m / clay stove, 50 cm / grain
   basket, 50 cm / wooden gate, 2 m
7. water_boats.webp, SHEET: painted wooden fishing boat, 6 m / narrow canoe, 4 m /
   fishing net on poles, 2 m / wooden jetty piece, 3 m
8. water_props.webp, SHEET: lobster basket, 50 cm / fish drying rack, 2 m / red round
   buoy, 80 cm / stack of fish crates, 1 m
```

## Batch 15 · Beach, jungle, hills and small islands, 8 pictures

```text
Style references: concept/map/beach.webp, hills.webp.
Save in concept/buildings/, all BUILDING:
1. beach_cafe.webp: beach cafe with straw roof and wooden deck, 9 m wide
2. beach_house.webp: old seaside house, balcony, tiled roof, 2 floors, 9 m wide
3. hill_lodge.webp: hill rest house, stone base, wooden upper floor, 10 m wide
4. watch_hut.webp: jungle watch hut on tall wooden legs with ladder, 7 m high
5. hideout.webp: secret hideout, rusty tin and wood built into rock, 8 m wide
Save in concept/props/:
6. beach_fun.webp, SHEET: straw umbrella, 2.5 m / deck chair, 1.5 m / coconut stall,
   2 m / surfboard standing, 2 m
7. jungle_props.webp, SHEET: broken stone pillar with vines, 3 m / fallen mossy log,
   3 m / rope bridge piece, 3 m / camp tent, 2 m
8. hill_props.webp, SHEET: wooden view bench, 1.5 m / coin telescope on a post, 1.5 m /
   low stone wall piece, 2 m / tea basket, 60 cm
```

## Batch 16 · Tops of all buildings, 11 pictures

```text
Every building has a front and a side picture in concept/buildings/<name>.webp but no top.
Make the missing TOP view: what a bird sees looking straight down. It is an engineering
plan drawing, painted in the same style, colours and wear as that building's own picture.

TOPS sheet: 1536 x 1024, flat #808080 background, 2 x 2 equal cells of 768 x 512, one
building in the middle of each cell, at least 24 px of grey round it, nothing crosses a
cell. Exact orthographic view from straight above: no walls visible, no perspective, no
shadow on the ground. The FRONT of the building points to the BOTTOM of the picture. The
building's right side as seen from its front is on the right.

Before you draw a building, open its picture and work out its roof from both views:
flat terrace with parapet, pitched, hipped, thatched, sawtooth, arched, domed, stepped,
open rail. Ridges, hips, eaves, chimneys, domes, stairs, ladders, pipes, balconies, canopies
and planters sit exactly where the front and the side put them. Width : depth must match
the numbers below (metres, width across the picture x depth down the picture).

Roofs must be real, believable and rich, never an empty coloured slab. Flat roofs get a
parapet edge, a laid surface (terracotta terrace tile, limewash with rain stains, concrete
panels or metal sheets, as fits the building) and a few fitting fixed things that are low
enough to be hidden behind the parapet from the front: roof hatch, vent, water pipe, low
solar panel, drain. Do NOT add a thing that would stick out above the front view.

top_1.webp: tower_flats 23.5 x 10 | tower_glass 34.1 x 20.3 | tower_round 29.2 x 18.3 | office 22.3 x 9.2
top_2.webp: mall 22.8 x 9.3 | city_shops 13 x 5.5 | metro_station 20 x 6 (with its two stairs and planters) | stadium 20.2 x 15.5 (roof is a sheet roof, rows of blue seats show behind it)
top_3.webp: village_house 9.3 x 6.1 | village_hut 6.5 x 4.2 | farm_barn 11 x 4.8 | lake_house 9.3 x 6.6
top_4.webp: beach_house 10.1 x 5.8 | beach_cafe 9 x 4.8 | hill_lodge 10 x 5.4 | watch_hut 6.1 x 3.7
top_5.webp: mahal 17.4 x 11.7 | fort_gate 23.5 x 13.3 (open tower tops with a floor behind the battlements) | fort_tower 9.6 x 10.1 | city_gate 20.8 x 11.7
top_6.webp: step_tower 11.3 x 10.8 | lighthouse 7.7 x 7.9 | hideout 8.6 x 3.8 | dam 23.8 x 10.4
top_7.webp: factory 24.2 x 19 | warehouse 19.6 x 8.9 | blue_shed 20 x 8.8 | storage_tank 9.3 x 9.3 (round lid with ribs and hatch, the curved yellow stair runs round the outside from the front left foot past the right side up to the top)
top_8.webp: terminal 26.7 x 12.6 | control_tower 11.3 x 10.9 (eight-sided top) | hangar 25.4 x 21.7 (arched sheets, ribs across) | chimney 9.6 x 9.4 (open dark flue, round rail walks, ladder at the front)
Four long things get a picture of their own, 1024 x 1536 upright, front at the bottom, filling
the picture up to a margin of 40 px: port_crane_top.webp 11.1 x 32.1 | cargo_ship_top.webp
17.4 x 80 | airliner_top.webp 23 x 36 | small_plane_top.webp 9.1 x 8
top_10.webp: shop_house | sweet_shop | garage | apartment
top_11.webp: haveli | chai_tapri (two cells only, the lower row stays grey)
For 10 and 11 measure width in the front view and depth in the side view.
```

## Batch 17 · Back and left side of all buildings, 42 pictures

```text
Every building has front and right side in concept/buildings/<name>.webp, and its top in
top_1.webp to top_11.webp. Make the two missing views, one picture for each building:
concept/buildings/<name>_back.webp, 1536 x 1024, flat #808080.

Same layout and exactly the same scale as <name>.webp: BACK view on the left half, with
the same width, height and ground line as the front view there. LEFT side on the right
half, with the same width, height and ground line as the right side there, but the front
of the building points to the RIGHT.

It must be the same building. Every ledge, floor line, roof edge, base and corner has the
same height as in the front and side views and the same material, colour and wear. Corner
things that can be seen from behind (posts, balcony ends, stairs, pipes, towers) are where
they must be. Compare the outline: the back is the mirrored outline of the front, the left
is the mirrored outline of the right, unless the top view shows a difference.

The back is a real back, calmer than the front: a few windows in natural size, a service
door, pipes, air vents, meter boxes, stains, whatever fits that building. No main entrance
and no shop front. Towers and round things simply go on round. Gates, sheds and open
things stay open and show the background through the opening. Ship: stern, and port side.
Planes: tail, and the other side.

The left side is not a copy: same ledges and floors, with small differences in windows,
cracks and stains. Things that exist once (a stair, a ladder, a pipe) are only on the side
where the top view and the front view put them.

Names: tower_flats tower_glass tower_round office mall city_shops metro_station stadium
village_house village_hut farm_barn lake_house beach_house beach_cafe hill_lodge watch_hut
mahal fort_gate fort_tower city_gate step_tower lighthouse hideout dam factory warehouse
blue_shed storage_tank terminal control_tower hangar chimney port_crane cargo_ship airliner
small_plane shop_house sweet_shop garage apartment haveli chai_tapri

Seen from below as well, one picture <name>_bottom.webp, 1536 x 1024, the thing in the
middle, front points up: airliner, small_plane, port_crane, metro_station (underside of the
upper floor), stadium (underside of the roof), blue_shed (underside of the roof).
```
