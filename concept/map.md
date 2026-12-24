# Island map

The author's reference is a GTA-style island state with several counties. It is kept locally in `concept/reference/map_reference.png` and is not pushed. We take the idea from it: one large island, clear regions, a big city, a lake, a highway ring and small islands. The coastline, names and layout must be our own. Never trace it or reuse its names or logos.

The author approved the look and layout on 2026-12-22. Names can still change.

## Layout

About 2 km east to west and 3 km north to south, with sea on every side. The approved picture uses 2 m per pixel. Its crossroads at (491, 684.5) stays at (40, −20) m. North is negative Z. The scale and both conversions live in `scripts/world/layout.py`.

```text
                     N
            Pahadi Hills        fort, waterfalls, hill station
        ________|___________
 Port  |  Jungle  |  Lake   |  Fishing villages
 Bandar|  reserve |  + dam  |
       |----------+---------|
       | Farmland |  Old    |  Suryanagar city ==bridge== Beach island
       | villages |  City   |  towers, metro, stadium
       |----------+---------|
       | Wetlands | Airport |  Industrial area
        \_________|________/
             Highway bridge
          Southern small islands, lighthouse, hideout
```

| Region | What players do there |
|---|---|
| Suryanagar city | missions, shops, police, traffic, the cricket stadium |
| Old City | narrow bazaar chases, chai, rooftops |
| Beach island | nightlife, races, boats |
| Port Bandar | smuggling missions, trucks, cranes |
| Airport | runway stunts, later aircraft |
| Farmland and villages | tractors, dirt roads, garage home |
| Lake and dam | swimming, boats, big jump |
| Jungle reserve | animals, hidden shrines, off-road |
| Pahadi Hills | mountain roads, fort, waterfalls |
| Southern islands | bridge ride, secret base |

The stadium is a cricket stadium, by the author's decision: round ground with boundary rope, pitch, wickets, sight screens, scoreboard and floodlights. The map picture shows a running track there, do not build it.

A ring highway joins every region. Two roads cross the middle. Every region has one landmark visible from far away, so players can find their way without the map.

## Building it for phones

- The terrain spans 9 × 13 tiles of 250 m, including sea. Its 451 × 651 vertices start at (−1000, −1500) m and lie 5 m apart. The game builds tiles from `assets/island/ground.bin`.
- The hand-built square stays flat at height zero from −150 to 150 m on both axes. The main road outside it is 8 m wide. Four level approaches line up with the two streets inside.
- Heights follow the painted relief. Sea and lake stay at −3 and 14 m. Ordinary roads stay below 10% grade and the climb to the fort stays below 12%.
- Buildings, vehicles and trees keep their model sizes. The stadium has 31 stands and a south entrance around an 87 m radius cricket ground. The airport has a 720 × 48 m runway and nine terminal sections.
- Only the tile you are on and its neighbours load in full. Farther land is one simple low-detail island mesh plus the landmarks.
- Each region shares one atlas and one kit of buildings and props.
- Roads, ground height and water edges must match on every shared tile border. Villages, farms, woods and historic districts follow the existing contours with irregular clusters and curved lanes. The tower district can use blocks along curved roads.

## Regenerating and checking the island

Run `scripts/world/island.py` with Blender's bundled Python and ffmpeg available, then run `scripts/world/road_check.py` (which also runs `relief.py`), `scripts/world/streets.py` and `scripts/world/budget.py` with the same interpreter. The generator writes the terrain, occlusion grid, objects and road data, plus the map scale and 21 arrival pins in picture pixels in `app/src/places.json`. Compare `tmp/island.png` and the district views with `concept/map/island_map.webp`. The whole plan omits the hand-built shops. The street views include the main road and fixed street furniture in that block.

The three binary files and `island.json` must total less than 3,000,000 bytes. The generated island allows up to 1,600 building records and 24,000 plants and rocks. A circle of radius 85 m may contain at most 900 plants and rocks.

On Low, the near geometry must stay within 120,000 triangles, 160 groups and 16 visible building models. The scan reads the distances from `world/island.gd`, includes the extent of each group and adds half a grid diagonal to cover positions between samples. It reports loaded models separately. The scan includes the hand-built square, its house rows and furniture, steps, loose props and an upper bound for random greenery. It counts the road cutouts. Actors, terrain, road meshes, shadows and distant geometry are outside this budget. A phone frame includes those costs too.

At Low the near model switches to the skyline copy at 43 m for small houses, 100 m for tall ones and 250 m for cranes, before group padding and the low-memory reduction. Dense shop rows use 31.25 m groups. In Old City the fixed street furniture uses 32 m groups.

## Order

1. Author approves the layout and names, then one top-down map picture and one mood picture per region.
2. Whole island as plain grey shapes with roads. Drive it and fix distances before any art.
3. One finished 250 m tile in Old City. It sets the quality and the phone budget for everything else.
4. Finish Old City, then the city, highway, beach, farmland, and the rest.


## Road edges

The road mesh carries both the pavement and collision. Town footpaths rise 12 cm and run 2.25 m wide around the kerbs. Each junction has one level deck. The approaches stop at its edge, with crossings and stop lines in towns. Outside town the gravel shoulder blends into the local bank material. In each road's edges array, bits 0–3 and 6–9 identify the two surfaces and bit 5 selects a raised kerb.

The street check projects objects onto each road and checks both sides of every sliding 100 m stretch within 12 m of the asphalt edge. Bridges, runway and taxiways are excluded. The minimum is six objects per side. A separate count measures mean spacing by side outside the hand-built block and junctions. It excludes plants and road cutouts. Repeated generated furniture stays 25 m apart, wells 150 m apart. Rails, bollards, poles and lamps can repeat closer together. The close-ups in `tmp/streets.png` show Old City, city, stadium, port, industry, airport, farms, reserve, fort, beach, southern islands and hill road in reading order.

The ring and main roads bend on radii of at least 40 m. Streets use 15 m, farm lanes 8 m and mountain hairpins 10 m. The fixed streets meet at (40, −20). Shops follow the street tangent, with narrower walking lanes and tree courts behind them in Old City. Quayside cranes have reserved plots.

## Reading the game map

Use `assets/island/island.json` for the grid origin (X, Z), step and size (width, height). Binary records are little-endian. In `ground.bin` the first width × height float32 values are terrain heights, X changing fastest. Set the hand-built square to height zero. The next width × height bytes hold a surface index in the low seven bits and select lake water with bit 7. Compare the height with `lake` or `sea`. Use `surfaces` for names and `rivers` for the watercourses.

Each road stores its width in metres in `wide`. Read `line` in groups of five (X, Y, Z and two bank heights). The runway is named `runway`. Omit segments in `cuts` when drawing the junction polygons. Each junction arc is a sequence of X, Z and two outward normal components. The `skip` samples belong to the hand-built streets. Place records hold a name, centre X and Z, radius, then arrival X and Z. The matching entry in `arrival_yaw` faces down the street or towards the fort or lighthouse. Road cutouts use the ordinary object records. The `mark_pitch` dictionary maps those object indices to the slope rotation in radians about local X. Zebra crossings, stop lines and lane dashes stay in the road shader.

Skip `things × 24` bytes in `things.bin` to find the building records. Each is five float32 values (kind index, X, Y, Z, yaw in radians). Look up the name in `kinds` and width, depth and height in `sizes`. The front faces (sin yaw, cos yaw). Subtract half the depth along that direction for the centre. Add the pivot offset along the same direction for round_dome (11 m) and red_temple (12.765 m). The cricket ground uses its centre and an 87 m radius.

## Walking routes and details

`Island.footpaths_near(at, reach)` returns an array of continuous town footpaths within the requested radius, each a PackedVector3Array of world points 5–10 m apart. The data comes from `footpaths` in the island export, with a flat list of XYZ triples per line. Lines break at crossings and bridges.

Keep Main road clear from X 35 to 45 and Z −60 to 60. Nothing stands on it. Ramps belong in the stunt park. The road check tests this strip, crossing mouths and the grade change at both ends of every bridge.

The object table also holds wall fixtures and shoreline details. The `tilt` dictionary gives the local X and Z slopes for ground-mounted objects by record index. The generator rejects plots where the four corners do not share a plane within 3 mm. Floating leaves use the water level instead. Wall mounts use individual façade offsets in `scripts/world/details.py`.

## Traffic and shop fronts

The island generator exports 122 directed left lanes between junctions. Main road carries both directions through the hand-built block. Its traffic runs 3 m from the centre, easing to 2 m over the final 20 m at each end. Each lane stores integer XYZ triples in decimetres, centimetres and decimetres respectively. The sample at `mouth` starts the turn through junction `end`. The final sample equals the first point on lane `next`. Run `scripts/world/road_check.py` to check joins, offsets, kerb clearance and the Low traffic mesh budget.

`world/traffic.gd` selects vehicle kinds by district in `FLEET`. Low, Medium and High keep 4, 6 and 8 vehicles respectively. Only the nearest two use collision sweeps. Until the district vehicles arrive, each uses the simplified hatchback with one body and four instances of a 24-sided wheel. The four Low vehicles total 5,780 triangles and eight draws. Register matching body and wheel sets with the kind name and its `_Far` suffix at load. Check dimensions and braking gaps against the new vehicles before enabling them.

WallCity uses the same fixture placement rules as WallOld. Each façade has measured mounting points. Identical fixtures must be at least 25 m apart. The canopies use the central doors of city shops and offices.

## Airport, shore and skyline

The 720 m runway uses procedural threshold stripes, 09 and 27 in painted segments, centre dashes and paired touchdown marks. The six taxiways use yellow paint. The terminal forecourt and service gates stay open between mesh fence runs. The apron has ten parked small planes, a tug, stairs, luggage, fuel equipment and two windsocks. Run `scripts/world/road_check.py` to check the approaches and the shoreline.

The sea, lake and streams share one opaque surface. In `water_rows` each base64-decoded byte advances the X column from −1, with zero ending each row. The mesh keeps every corner of a 5 m shoreline cell, samples the shelf every 20 m and joins long spans beyond it. `lake_bounds` holds the first and last grid row and column. Water vertex colours store depth, inland calm, foam and falling water in RGBA order. A stream marked `spill` starts with white water. The stadium skyline uses 31 radial sections of 14 triangles each and leaves the south gate open.

### Comparison with island_map.webp

Read in travel order. The reference exaggerates vertical scale and landmark size. The comparison uses a north-up view from the south, with each metre of height moving the roof half a metre north on the map. The offline render uses exported terrain, road ribbons, building and plant meshes and a still approximation of water. It cannot test motion, mobile lighting or streaming.

| Place | Changes to match the picture | Still different |
|---|---|---|
| Hill fort | Moss between flagstones, lower crowns by the walls, cooler exposed stone | The wall is rounder and the court more open. |
| Pahadi Hills | Greener saddles, pines on wooded slopes, grey outcrops on steep faces | Smooth ridges between crags |
| Waterfall | Three narrow drops, rock lips, rounded pools and foam | Less spray at the foot |
| Lake | Deep blue centre, shallow shelves, lower trees around the water | Fewer small coves |
| Dam | Pale stone on the cut, white spill at the outlet, quieter flow downstream | Broader outlet |
| Jungle reserve | Mixed crowns, open saddles and moss beside the stream | Larger clearings |
| Port Bandar | Cool concrete, stone quay edge, smaller yard trees | Fewer container rows and a straight quay |
| Farmland | Gold plots, darker bunds, alternating green crops | Larger plots |
| Old City | Red shared roofs, stone lanes and a stepped well court | Straighter lanes and more regular roofs |
| Suryanagar | Cooler slabs, greener frontages, stronger lawn colour | Wider tower spacing |
| Stadium | Radial roof, sloping seats, green centre at distance | Cricket oval with an open gate as designed |
| Beach island north | Wider pale sand, coconut spine, turquoise surf | Fewer beachfront premises |
| Beach island south | Lower edge palms, taller inland palms, changing beach width | The wooded strip is narrower |
| Industrial area | Grey yards, gravel patches, shorter verge trees | Less equipment between sheds |
| Airport | Gate openings, fuel and baggage stands, grass between decks | Terminal roof is modular |
| Runway | Thresholds and designators, centre and touchdown marks, yellow taxi lines | Shorter than a full airport runway |
| Wetlands | Three winding channels, lily ponds and groups of mangroves | Less dense bank planting |
| Fishing village | Shore jetty, fishing boat, canoe and nets | Fewer boats |
| Southern islands west | Paler beach, coconut canopy, grassy inland slopes | Sparse village |
| Southern islands east | Palm clusters, smaller rocky rim, shallow water around islets | Smaller houses in the long view |
| Lighthouse | Lower crowns, exposed cool rock, foaming outer ledges | The lighthouse occupies less of the headland |

## Roadside controls and signs

Each arm of a public junction has a control on the incoming driver's left. Small farm lanes use stop signs, roundabouts use give-way signs and the other approaches use lights. The generator emits a normal traffic light at each future SignalArm foot. Replace that light when the long arm is installed.

In `island.json`, `boards` contains [kind, X, Y, Z, yaw, rows] with an optional seventh value for gantry span in metres. The front faces local +Z. Each destination row is [place, arrow, whole km]. One signed kilometre represents 100 m along the road graph. Directions use the outgoing arm at the junction. Speed limits store the number in the first column. Place names use the public approach to the arrival. A gantry requires room for both supports at nearly the same height. Bridge decks and the hand-built square are excluded. The board data awaits the HighwayBits meshes. No school is marked on this island.

Run `scripts/world/road_check.py` to measure the gaps between actual lamp posts and roadside objects by projecting them onto the road centre lines. The test covers public road runs including bridges, excluding junction interiors, the hand-built block and airfield decks. It checks the control type, position and facing on each approach.

## Shops and road access

The ring has 19 stops spaced 275–395 m apart, measured along the centre line including the closing interval. Each entry in a road's `markets` list gives the centre sample, bank sign and shop names. On the ring the bank opens over eight metres at both ends of a 24 m apron. Three marked parallel bays leave 3.45 m clear to drive through. The road mesh supplies the collision. The promenade railings and walking routes break at the openings.

Four shop plots opposite the mall carry seven businesses. Shorter groups occupy both Old City loops and its northern approach, the farm and fort roads, the two sides of the beach district and the stadium road. The shop origin is the front wall with +Z facing the road. The generator reads installed GLB bounds and counter markers. All 73 shops use the shared counter and furniture layouts in `scripts/world/dressing.py`. The `fittings` map identifies the prop records in each layout so an intentional group, such as the four pumps under a canopy, can be checked against its source.

The ring widens on both sides of the southern toll plaza. The two traffic lanes follow the outer openings at ±6.7 m. The centre lane remains open. A single gantry spans 21 m between the posts. Four stops have truck parking opposite the shops with three stalls each. The service layouts also include three bus shelters and three roadside billboards.

The outer lip of each ring-road parking apron follows the shop pad. Its crown stands 11.5 cm above the terrain. The counter check samples the ground at the customer marker and around a 39 cm radius, allows one 15 cm step and includes the kerb, stairs, neighbouring plots, fittings, props and tree trunks.

The fishing village, beach and reservoir each have a boat, a canoe, a buoy and a jetty aligned to the shoreline. The larger eastern roundabout has a fountain. The farm roads carry village lamps and the runway lights stand outside the aircraft lanes.

Old City rooftops cover 60.3% of the circle inside the wall. Shared walls join upright house bays. A few blocks taper and turn with the tighter bends. The bays step independently onto stone plinths, which close against the terrain. Pitched roofs vary in direction, with some flat roofs and four plaster colours. The street-facing walls use doors, shutters, jali and balconies from the existing 2048² façade atlas. For a typical 10 × 14 m bay the walls average about 14 texels per metre. The ground atlas adds wall detail and textures the plinths. Roofs, walls and plinths merge into 96 m cells.

The Old City uses the same height grid for the square and the outer streets. The practice and stunt area, bazaar and main road entrances stay level. Twenty stone paths connect the quarters, wall and squares. The paths curve around tighter corners and climb over small rises near the centre. The through lanes reach 3 m wide, and the side paths are 1.2–1.6 m wide. Outside the practice square, 97.06% of the interior survey grid lies within 25 m of a path and the furthest sample is 34.0 m away. In the practice square the furthest sample is 27.2 m from its authored circuits. Thirteen paths have shallow treads and the largest climb is 7.71 m. Four tree courts each have three crowns, among 81 court and street trees in the district. The courts have 20 separate furnishings in addition to the lane fixtures.

The paths join six circular road junctions through the main streets. The two central junctions have six zebra crossings on their approaches. Each roundabout uses the same asphalt outline for the road, collision and connecting traffic lanes.

Three winding channels drain the wetland. Six shallow ponds sit on the outside of bends. Blue channels give way to blue-green pools over pale shelves, with a gradual transition at the mouth. The quiet pools carry 264 lotus mats. Patches of floating leaves use the same lotus texture and keep the channels open. Reeds follow the low banks, mangroves occupy the silt margins, and palms and some banyans rise above them on higher ground. Wet grass and mud break up the approach to the airport. The village plots allow 225 m² per dwelling including shared yards.

The reserve thins at the hill saddles and around nine clearings. Taller palms and coconuts rise through the broadleaf canopy, especially near the stream. Neem and banyan break up the darker crowns. A few gulmohars retain their orange flowers. Near trees and far billboards use the same variation in crown colour. At steep viewing angles the far billboard displays the crown with less foreshortening while reusing the same texture and two triangles.
