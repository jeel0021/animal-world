# HighwayBits

All measurements are metres. The driver faces local −Z. Board fronts face +Z.
Use the ground between posts as the origin, or the foot of a single post.
The shared set has a 1024 square atlas and a 512 square roughness/metal map.

Use `preload("res://world/highway_bits.gd").new().board(kind, rows, far, span)`.
Rows are arrays such as `["Old City", "ahead", 9]`. Supply four rows at most on
HighwayGantry, three on DistanceBoard and one on PlaceBoard. The keys are in
PLACES and ARROWS. Use integer kilometres from 0 to 999. SpeedLimit accepts a
first row beginning with "30", "40", "50" or "60". Gantry panels are centred and distance boards shorten to fit the supplied rows. Templates have a Far suffix for optional distant use. The island merges
fixed boards per 62.5 m cell, uses signal instances per tile and hides distant groups.
SignalArm takes over the existing traffic light at the same foot.

| Kind | Width × depth × height | Setback and spacing |
|---|---|---|
| HighwayGantry | 17 × 1 × 7.2 at 16 span | Centre on highway 60–100 before forks. Posts ±span/2, at least 3 beyond asphalt, 5.5 clear. Increase span to clear the pavement. |
| DistanceBoard | 4.2 × .5 × 5.5 | Posts ±1.7, centre 4.8 beyond edge, 80 after junctions. |
| SpeedBoard | 3 × .5 × 5.2 | Posts ±1.15, centre 4 beyond edge on divided road approaches. |
| PlaceBoard | 3 × .4 × 3.25 | One post, 4 beyond edge at region entry. |
| SpeedLimit, StopSign, NoParking | .75 × .16 × 2.7 | 3.15 beyond edge when possible, at speed changes or stop line. |
| GiveWay, BendLeft, BendRight, Crossroads, Roundabout, SchoolZone, AnimalCrossing, ZebraCrossing, NarrowBridge | .9 × .16 × 2.7 | 3.15 beyond edge, 30–60 before hazard. Put GiveWay at approach. |
| PetrolAhead, FoodAhead | .7 × .16 × 2.7 | 3.15 beyond edge, 80 before services. |
| SignalArm | 7.75 × 1 × 7.3 | Foot 3.15 beyond left edge, lane head at +7, 5.5 clear. |
| SignalPole | .582 × .538 × 5 | One per urban approach, outside walking strip. |
| VillageLamp | 2.6 × .36 × 8 | Rural verge, 3.2 beyond edge every 35–50. Lamp at (1.7, 5.61, 0). |

Prepare lettering with Swift and encode the result as lossless lettering.webp.
Run highway_views.py with Blender Python for the six elevations before running
highway_bits.py in background Blender. Check with scripts/models/quality.py.

## Shared roadside layouts

Read FITTINGS in scripts/world/dressing.py. All four layouts use existing
objects. Transform each offset by the site's yaw and add the two yaws.
Use the normal prop solids for furniture and leave paint without collision.
Emit HighwayGantry through the board list only, with TOLL_ROWS and TOLL_SPAN.
The special row selects a single centred टोल / Toll panel. The gantry supplies
its own five boxes. Keep ordinary through traffic off the booth dividers.

| Key | Pad relative to origin | Use |
|---|---|---|
| toll_plaza | X ±11, Z −5.1 to 6.7 | Level three-lane approach, lane centres −6.7, 0, +6.7. Clear width at least 4.5, height 5.5. |
| truck_bay | X ±7, Z −13 to 0 | Highway pull-in beside a dhaba or fuel stop. Allow a turning apron in front. |
| bus_stop | X −4.25 to 3.61, Z −2.35 to 0 | Level passenger strip facing the road, beyond the pavement. The shelter already contains a bench. |
| hoarding | X ±3.45, Z −2.6 to 0 | Clear sight lines on straight stretches, at least 3 from asphalt. Uses the existing blank billboard and lights. |

The toll booths use HelpBooth. Do not substitute an older cash machine.
