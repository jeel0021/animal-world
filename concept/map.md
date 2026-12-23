# Island map

The author's reference is a GTA-style island state with several counties. It is kept locally in `concept/reference/map_reference.png` and is not pushed. We take the idea from it: one large island, clear regions, a big city, a lake, a highway ring and small islands. The coastline, names and layout must be our own. Never trace it or reuse its names or logos.

The author approved the look and layout on 2026-12-22. Names can still change.

## Layout

About 3 km east to west and 4 km north to south, with sea on every side. Driving across takes roughly three minutes.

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

- The world is a grid of 250 × 250 m tiles, saved as `world/tiles/x_y.tscn`. About 100 of the 192 squares contain land.
- Only the tile you are on and its neighbours load in full. Farther land is one simple low-detail island mesh plus the landmarks.
- Each region shares one atlas and one kit of buildings and props.
- Roads, ground height and water edges must match on every shared tile border.

## Order

1. Author approves the layout and names, then one top-down map picture and one mood picture per region.
2. Whole island as plain grey shapes with roads. Drive it and fix distances before any art.
3. One finished 250 m tile in Old City. It sets the quality and the phone budget for everything else.
4. Finish Old City, then the city, highway, beach, farmland, and the rest.
