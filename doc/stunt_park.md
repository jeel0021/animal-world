# Old City practice park

[Layout and checkpoints](../world/stunt_park.gd) · [Drawings](../concept/stunt_park/) · [Builder](../scripts/models/stunt_park.py)

The square has a two-lap foot course. The new vehicle loop goes west from the paved yard south of the square. North is negative Z. The original northbound launch on the main road is unchanged.

## Course data

Use a 1.5 m radius. Read each list in order, starting at the first position and finishing at the last. Repeated endpoints are deliberate. Advance only the current checkpoint, because the scaffold steps are closer than two radii. The [missions](missions.md) controller uses both tables for replayable races. The ring is optional for a bonus. Vehicle gates use horizontal distance because a fast vehicle may still be airborne over a ramp. The ring and foot checkpoints use all three dimensions.

| Foot course, two laps | Position in metres (X, Y, Z) |
|---|---|
| Start | −14, 0, 9.8 |
| Vault box | −14, 1, 7.5 |
| Low wall | −14, 1, 4.5 |
| Beam | −14, 1, −0.7 |
| Three pillars | −14, 0.6, −4.2 → −14, 1, −7 → −14, 1.4, −9.8 |
| High wall | −10.65, 2.2, −9.8 |
| Tank roof | −7, 2.2, −9.8 |
| Bridge | −2.2, 2.2, −9.8 → 2.8, 2.2, −9.8 |
| Downhill | 9.8, 0.9375, −10.2 → 17, 0, −10.2 |
| Turn | 17, 0, −6.6 → 10.5, 0, −6.6 |
| Rail and wall | 10.5, 1, 5 → 10.5, 1, 14 |
| Turn west | 10.5, 0, 26 |
| Scaffold | −1.5, 1, 26 → −2.5, 2, 26 → −3.5, 2.9, 26 → −4.5, 3.8, 26 |
| Roof and slope | −6.5, 2.2, 26 → −14, 0.9375, 26 |
| Return | −20.8, 0, 26 → −20.8, 0, 9.8 |
| Lap end and finish | −14, 0, 9.8 |

| Stunt loop, one lap | Position in metres (X, Y, Z) |
|---|---|
| Start | 14, 0, 54 |
| Kicker | 3, 0.3, 54 |
| Long ramp and lip | −19, 0.9375, 54 → −25, 2.5, 54 |
| Ring | −30, 3.2, 54 |
| Landing | −36, 2.2, 54 |
| Bank | −54, 0, 54 → −61.07, 0.705, 51.07 → −64, 0, 44 |
| North straight and turn | −64, 0, 17 → −54, 0, 7 |
| Quarter pipe | −40, 1, 7 |
| South return | −50.5, 0, 24 → −50.5, 0, 54 |
| East straight | −41, 0, 65 → 10, 0, 65 |
| Turn and finish | 19, 0, 60 → 14, 0, 54 |

## Jumps

For rise h in metres the descending crossing is at t = (6.4 + √(6.4² − 36h)) / 18 seconds. The apex is 1.138 m. On level ground the range at 4.2–6.8 m/s is 2.99–4.84 m. Distances below include takeoff and landing space on the platforms.

| Move | Clear gap | Rise | Horizontal speed | Air distance | Takeoff and landing |
|---|---:|---:|---:|---:|---|
| Beam to first pillar | 0.60 m | −0.40 m | 4.20 m/s | 3.23 m | Leave at Z −0.97 and land at −4.20 |
| Pillar one to two | 2.00 m | 0.40 m | 4.35 m/s | 2.79 m | Centre to centre |
| Pillar two to three | 2.00 m | 0.40 m | 4.35 m/s | 2.79 m | Centre to centre |
| Third pillar to high wall | 2.70 m | 0.80 m | 6.10 m/s | 3.35 m | Turn east and land at X −10.65 |
| High wall to roof | 1.90 m | 0 | 5.13 m/s | 3.65 m | X −10.65 to −7 |
| Roof to near bridge | 2.30 m | 0 | 6.33 m/s | 4.50 m | X −6.7 to −2.2, south of tank |
| Bridge jump | 3.00 m | 0 | 6.33 m/s | 4.50 m | X −2 to 2.5, with 0.8 m before and 0.7 m after the gap |

Vault the 0.56 m box and 0.35 m walls. The controller probes 0.20 m inside and 0.95 m farther on. The clear landing distances behind the solids are 0.59 and 0.80 m. Climb the beam from its end. Jump over the narrow rail at the apex. The scaffold steps touch and rise 1, 1, 0.9 and 0.9 m. Cross rails prevent a vault landing below the next deck. Drop 1.6 m onto the return roof. Both downhill entries touch the adjacent platform with a 0.3 m step up. Each tank rises 0.8 m off the roof.

One lap is 150.13 m along the checkpoints. Two laps at an effective 3.34–5.00 m/s including turns, climbs and alignment take 60–90 seconds. This is a pacing target. No phone timing was taken.

## Vehicle approach

For a final segment slope m and approach speed s, use horizontal speed u = s / √(1 + m²) and initial vertical speed 1.05mu. At horizontal distance x the wheel path is y = lip height + 1.05mx − 8.75(x/u)². The controller uses 17.5 m/s² gravity. This calculation assumes steady speed along the last segment and ignores suspension and pitch.

* Kicker at 12 m/s, m = 0.4725. The wheels land 8.56 m beyond the lip. The long ramp begins 13.5 m beyond the lip.
* Long ramp at 18 m/s, m = 0.309245. The wheels cross the 0.95 m barrels at 3.21 m and the hoop at 3.38 m. The ring centre is 3.2 m high with 2.25 m inner radius. At 1 m either side of centre the upper clearance is 5.22 m. The wheels reach the 10 m gap edge at 2.79 m, then meet the curved landing at 13.40 m from launch. Slow down for the 10 m radius turn.
* Take the quarter pipe eastbound and return south between the landing and bank. The original road launch and its X 35–45, Z −60–60 strip remain separate.

## Checks and limits

The 19 meshes use one 1024 colour atlas and one 512 RMA. The installed set has 23 placements and 49 painted arrows, 3,933 triangles in five merged groups. Contact patches join the existing shadow surface. The Low scan charges every park group at every sample. Its peak is 116,241 near triangles and 145 groups. No dynamic props were removed to meet budget.

The old steps, plinth, charpoy, chair by the tree, manhole and leaf scatter under the pillars made way for the course. The banyan moved west. The camera wall, road ramp and loose physics props are unchanged.

Godot 4.7.2 headless checked imported meshes, the 363 park collision shapes, the block's static obstacles, protected paths and checkpoint heights. The straight ramps use 32 common cross sections. The bank uses convex prisms following its actual deck diagonals. Curve checks in metres supplement pixel comparisons where one drawing pixel exceeds 2 cm. The largest sampled curve error was 1.93 cm on the bank. Phone controls, actual lap times, wheel response and frame rate remain untested.


## Paint density

The ramp beside the gap at (9.8, −10.2) previously stretched one narrow brick
crop across 12 m. Four mirrored 3 m bays now line up at the edges. The 32
contact sections are unchanged. Each number below is the lower of the two
principal texture densities in pixels per metre, weighted by triangle area.
The pair gives the 10th percentile and median over visible faces, excluding
downward faces with normal Z below −0.9 in Blender. The side column covers
faces whose absolute normal X exceeds 0.95.

| Piece | Before | After | Sides after |
|---|---|---|---|
| BankTurn | 11/12 | 37/38 | 169/169 |
| BarrelRow | 78/105 | 78/105 | 116/116 |
| BeamPlank | 53/61 | 53/61 | 101/119 |
| CrashMat | 89/89 | 89/89 | 75/75 |
| GapBridge | 40/53 | 40/53 | 40/43 |
| HighWall | 35/72 | 35/72 | 50/66 |
| HoopFire | 48/74 | 48/74 | 74/76 |
| KickRamp | 17/45 | 44/48 | 96/96 |
| LandingRamp | 7/19 | 36/36 | 60/60 |
| LongRamp | 7/19 | 36/36 | 60/60 |
| LowWall | 35/78 | 35/78 | 77/78 |
| QuarterPipe | 14/14 | 40/40 | 50/50 |
| RailBar | 82/107 | 82/107 | 60/107 |
| RampSign | 28/119 | 28/119 | 28/125 |
| RoofBlock | 35/50 | 35/50 | 50/52 |
| Scaffold | 20/65 | 36/65 | 8/73 |
| StepPillars | 70/80 | 70/80 | 70/75 |
| TyreStack | 155/155 | 155/155 | 155/155 |
| VaultBox | 94/130 | 94/130 | 129/131 |
