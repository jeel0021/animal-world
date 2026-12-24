# Picture prompts

The author allowed on 2026-12-23 that the working agent briefs the image agent directly (Astra 6.3, medium). Send **the shared top** plus **one batch**. Look at every picture before the next batch goes out. When a batch is in the folder and checked, delete it here and tick it in [assets](../doc/assets.md).

Batches 1 to 8 are done. Batches 9 to 17 are the things already ordered. Batch 18 is what the [island map](map.md) shows and the game still lacks.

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
8. hill_props.webp, SHEET: wooden view bench, 1.5 m / viewing telescope on a post, 1.5 m /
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

## Batch 18 · New objects the map shows, 29 buildings with three pictures each, 1 surface

```text
Look at concept/map/island_map.webp very closely, enlarge each region first. These things
are on the map and are still missing in the game. Each must be recognisable as the thing on
the map: same outline, same proportions, same colours, in the same painted style as the
pictures in concept/buildings/.

For each name make three pictures in concept/buildings/, 1536 x 1024, flat #808080, no shadow:
  <name>.webp       front on the left half, right side on the right half (front points left)
  <name>_back.webp  back on the left half, left side on the right half (front points right)
  <name>_top.webp   straight from above, front points down, as large as fits. With the bottom
                    beside it where noted "+ bottom"
Straight drawing views without perspective. The first two pictures have exactly one scale
and one ground line. Finish all three pictures of a thing before the next one, compare them
piece by piece and remake what does not agree. Stairs, rails, balconies, pipes and roof
things are at the same place in every view. No writing, logo, flag or religious sign.

Old City (on the map: orange tiled roofs everywhere, a wall all around):
1. tile_house_a: narrow house, 2 floors, sloped terracotta tile roof with a ridge, wooden
   shutters, small shop door, 6 m wide, 8 m high
2. tile_house_b: wide house, 2 floors, tiled roof with two slopes, small balcony, stone
   steps, 9 m wide, 9 m high
3. tile_house_c: corner house, 3 floors, L-shaped, two tiled roofs of different height, a
   flat terrace with a real stair up to it, 10 m wide, 12 m high
4. tile_house_low: low row house, 1 floor, long tiled roof, open porch on wooden posts, 8 m
   wide, 5 m high
5. temple_tower: the broad stepped tower south-west of the crossroads. Wide base with a
   doorway, 9 steps that get smaller, carved bands and small niches, flat top with a ridge,
   24 m wide, 34 m high
6. dome_hall: the pale palace with one big cream dome, a walled court with arcades on both
   sides and a high arched gate, 26 m wide, 20 m high
7. round_dome: the large dark grey dome on two round stone steps with a small top, 22 m
   wide, 16 m high
8. city_wall: piece of the city wall, sandstone, walkway with battlements on the outside
   and a stair on the inside, 12 m long, 8 m high, both ends cut straight so pieces join
9. city_wall_tower: round tower that stands between two wall pieces, 9 m wide, 11 m high

Suryanagar (on the map: slim blue and silver glass towers, white-grey offices):
10. tower_spire: the tallest one, dark blue glass, slanted glass roof with a pointed corner,
   thin steel lines, entrance hall, 26 m wide, 95 m high
11. tower_slant: steel-blue glass, white frame lines, sloped roof, 22 m wide, 68 m high
12. tower_fins: silver-grey tower with upright fins and one rounded corner, 20 m wide, 55 m high
13. tower_slab: white-grey tower with level bands on a two-floor base, 24 m wide, 48 m high
14. office_wing: white-grey office with two wings in a V, 8 floors, 34 m wide, 30 m high
15. office_small: small white-grey office, 4 floors, coolers and a stair house on the roof,
   14 m wide, 15 m high
16. civic_hall: long low hall, glass roof in a white frame, columns in front, wide steps,
   44 m wide, 11 m high
17. The stadium is a CRICKET stadium, round inside, 174 m across. No football lines, no track.
   stadium_field.webp, 1024 x 1024, from above, 180 x 180 m: round cricket ground, mown
   stripes, boundary rope circle of 75 m radius, inner circle line, paler pitch square
   cricket_pitch.webp, 1536 x 512, from above, 30 x 10 m: the pitch close up with creases
   concept/props/cricket_props (+ _back, _top): wicket, sight screen, scoreboard without
   writing, floodlight mast 34 m high

Airport:
18. jet_bridge: closed walkway from the terminal to a plane, on two wheeled legs, 18 m long,
   6 m high (+ bottom)
19. air_service: white-grey service building, flat roof with ducts, two roller doors, 20 m
   wide, 8 m high
20. air_cargo: long hall with blue-grey ribbed roof and glass strip, 40 m wide, 11 m high

Industrial area:
21. plant_block: the big grey plant, three joined blocks of different height, small windows,
   outside steel stairs, ducts, 34 m wide, 28 m high
22. plant_tower: tall steel tower with round vessels, platforms, ladders and pipes, 9 m
   wide, 32 m high (+ bottom)
23. pipe_yard: group of pipes, two lying tanks and valves on a steel frame, 14 m long, 6 m high
24. grey_hall: long hall with grey ribbed roof, roof vents, big sliding door, 30 m wide, 10 m high

Port, coast, hills and small islands:
25. tug_boat: small harbour tug, red and white, 14 m long, FRONT is the bow (+ bottom)
26. fish_pier: wooden pier on posts with a small hut and steps down to the water, 16 m
   long, 5 m high (+ bottom)
27. sea_wall: beach promenade wall with openings and thick posts, as in concept/map/beach.webp,
   6 m long, 1.2 m high, both ends cut straight
28. keeper_house: small white house with red tiled roof beside the lighthouse, 9 m wide, 5 m high
29. fort_ruin: broken inner hall of the hill fort, open arches, half fallen walls, grass on
   top, 18 m wide, 9 m high
30. fort_wall_broken: piece of dark fort wall with a gap and fallen stones, 12 m long, 7 m
   high, both ends cut straight at full height so pieces join
```

## Batch 19 · Back, left and top of the props, 30 pictures

```text
These sheets in concept/props/ show four things each, front above and right side below:
road_edge road_city road_bridge props_city props_port props_factory props_airport
props_waiting village_farm village_home water_boats water_props beach_fun jungle_props
hill_props

For each sheet make two more, 1536 x 1024, flat #808080, no shadow, the same four things in
the same four columns, exactly the same scale as in <sheet>.webp:
  <sheet>_back.webp  top row: exact BACK view. Bottom row: exact LEFT side (front points
                     right). Same heights and base lines as in <sheet>.webp
  <sheet>_top.webp   top row: straight from above, front points down. Bottom row: straight
                     from below, front points down, only for things whose underside can be
                     seen (roofs, boats, carts, shelters, tables); otherwise leave it empty
It must be the same thing: every part, colour and wear at the same place. The back is the
mirrored outline of the front, the left the mirrored outline of the right, unless a part
stands on one side only. Width in the top view is the width of the front view, depth is the
width of the side view. Nothing crosses a column.
```
