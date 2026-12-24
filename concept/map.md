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
- Heights follow the painted relief. Sea and lake stay at −3 and 14 m. All road grades, including the fort climb, must stay at or below 12%.
- Buildings, vehicles and trees keep their model sizes. The stadium has 31 stands and a south entrance around an 87 m radius cricket ground. The airport has a 720 × 48 m runway and nine terminal sections.
- Only the tile you are on and its neighbours load in full. Farther land is one simple low-detail island mesh plus the landmarks.
- Each region shares one atlas and one kit of buildings and props.
- Roads, ground height and water edges must match on every shared tile border.

## Regenerating and checking the island

Run `scripts/world/island.py` with Blender's bundled Python and ffmpeg available, then run `scripts/world/relief.py`, `scripts/world/streets.py` and `scripts/world/budget.py` with the same interpreter. The generator writes the terrain, occlusion grid, objects and road data, plus the map scale and 21 arrival pins in picture pixels in `app/src/places.json`. Compare `tmp/island.png` and the district views with `concept/map/island_map.webp`. These previews omit the hand-built block.

The three binary files and `island.json` must total less than 3,000,000 bytes. The generated island allows up to 1,600 building records. A circle of radius 85 m may contain at most 900 plants and rocks.

On Low, the generated near geometry must stay within 120,000 triangles, 160 groups and 16 visible building models. The scan reads the distances from `world/island.gd`, includes the extent of each group and adds half a grid diagonal to cover positions between samples. It reports loaded models separately. The hand-built square, actors, terrain, roads, shadows and distant geometry are outside this budget.

## Order

1. Author approves the layout and names, then one top-down map picture and one mood picture per region.
2. Whole island as plain grey shapes with roads. Drive it and fix distances before any art.
3. One finished 250 m tile in Old City. It sets the quality and the phone budget for everything else.
4. Finish Old City, then the city, highway, beach, farmland, and the rest.


## Road edges

The road mesh carries both the pavement and collision. Town footpaths rise 12 cm and drop back to road height before junctions. Outside town the gravel shoulder blends into the local bank material. In each road's edges array, bits 0–3 and 6–9 identify the two surfaces and bit 5 selects a raised kerb.

The street check projects objects onto each road and checks both sides of every sliding 100 m stretch within 12 m of the asphalt edge. Bridges, runway and taxiways are excluded. The minimum is six objects per side. The close-ups in `tmp/streets.png` show Old City, city, stadium, port, industry, airport, farms, reserve, fort, beach, southern islands and hill road in reading order.
