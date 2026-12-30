# Status

Updated 2026-12-28. Progress on the 47 pictures is in the [asset checklist](assets.md).

**Current performance gate:** the author reported about 22 FPS on a phone at Low quality for the current APK. The target is now 60 FPS in every rendering mode and playable activity on the budget phone. This build has not passed that gate; the phone model, frame-time breakdown and thermal state have not yet been measured. Emulator 60 FPS is not a substitute for the phone result.

## Start here next time

Work goes on since 2026-12-26. Everything up to the evening build of that day is committed and pushed, by the author's order.

**In the installed build of 2026-12-26, 10:55, and seen in the app:**

- Freezes from 60 to 1 FPS are gone in all places, in rain, at night, running and driving. The first start with an empty cache takes 69 s on the emulator, 9 to 12 s after that. The list is in [first_look](../world/first_look.gd).
- Bodies go up edges to 35 cm by themselves (`STEP` in [character](../scripts/character.gd)). Town pavements run out gently into the land and carry its paint ([Ground.gdshaderinc](../assets/island/Ground.gdshaderinc)), so there is no trench and no line. Check: `godot --headless --fixed-fps 60 --script scripts/world/check_steps.gd`, 24 banks, stuck at none, before the change at 7.
- Grass, paddy and wheat are single blades made in code ([grass](../world/grass.gd)), on both sides of the roads and in the fields. A second layer of fewer blades carries the field on to 34, 52 or 68 m, every clump fades at its own distance, and the far ground takes the colour of the tips. 58 to 60 FPS on Low.
- All 24 characters looked at in the picker: faces, feet and clothes colours are right.
- Far buildings, trees and the airport match the near ones. The port crane is the weakest, but it reads as the same crane.
- Medium and High were a third brighter than Low, because a sun with shadows is added in a second pass. Sun and rain match now.

Night is equally bright on Low and High too.

**Bus stop:** open in front, with the bench inside, whole glass and solid parts that fit. The hero can walk in. Grass stays out of it, and grass now keeps the right distance from turned houses.

**Do next:**

1. Look at the far buildings from the air and in a full freeze tour with the next build. So far the new grass was toured at the lake, jungle, farmland and wetlands.
2. Shared material: every building uses it now, see [guide](shared_material.md). Seen on the emulator by day, at night and in rain, 55 to 60 FPS on Low. The app went from 159 to 143 MB. Still to do: a real phone.
   **Lake edge and Low budget (2026-12-28):** the local terrain change raises the two reported bank sections while preserving the cascade's submerged bed. The Low scan is now below all three limits: 119,233 triangles (120,000), 155 groups (160), 16 models (16). The Budget Phone emulator showed 59–60 FPS at the lake and 60 FPS in Old City; a focused Lake, Old City and Fishing Village freeze tour passed. A weak real phone is still required. Do not raise the limits.
3. A shorter first start: fewer different shaders. Taking out the "Shared test" costume saves one.
4. Read the ears, beards and mouths of the other heads again with the ruler, 5 mm for faces, as done for the Nilgai.
5. Peacock's feet are too close together. Fox and Wolf still have their old models; the unfinished new ones are in `tmp/wip`.
6. Hands: motion libraries again with the new fist, then poses and portraits.
7. Touch test part `air` over the whole island, `check_drive_grades.gd`, `soak`, 1024 and 1536 MB, water at night and in rain, real phones.
8. Masks for the outfits and the townspeople. Sound: the author listens and says what is wrong.

**Open question for the author:** 12 painted angles for every object, or a rig of 40 to 50 virtual cameras.

**Asset repaint trial (2026-12-28):** a five-view image edited from BeachCafe's actual mesh produced an attractive flat sheet, but rebaking it to the existing UVs left visible artifacts on the railing, counter and roof, and 8% of used texels had no source view. The candidate was rejected and the game keeps the approved texture. `scripts/tools/repaint.py` now writes candidates only and reports failure above 1% unseen paint. The measured guide, depth/height, material-map and review sequence for future and existing assets is in [workflow](workflow.md#repaint-on-measured-guides-then-bake). Do not bulk-replace existing assets until one planar and one occluded asset pass the full sequence and phone cost check.

**Known small faults:** a thin brown tip at Eagle's collar and orange at the Nilgai's ear root, a dark rectangle near the waterfall road, the far stadium is plain white, field outlines are dark red, a small elbow fold on Parrot, printed patterns stretch a little on the shoulder top.

**Later:** more tall towers, softer river banks, softer grass edges in Suryanagar, night look, 120 FPS on Low, final app ID, signing key and Play build.

**Git:** `main` is pushed. Push only when the author says so.

## Working now

- [District life](../world/district_life.gd) uses the same crowd pool for fishing banks, tents, farm work, truck bays, bus shelters and the fountain pavement. BuffaloCow, SheGoat and SheWolf join the street cast. LangurNurse staffs the medical store.

- [Shop counters](../world/shops.gd) borrow keepers and customers from the street crowd. Eleven reusable counters cover the highest crowd setting. The nearest counter has a two-person line. Visitors stop to look in the mall windows. [Shop service](../world/shop_service.gd) passes the item on frame 16, then plays a bite or sip. Salon customers sit and stand before the picker opens for the player. Mechanics carry a wrench to a parked vehicle when the path is clear. Food and drinks restore health, Dress opens the hero picker, Repair cools the vehicle and improves grip for 20 seconds, Fuel boosts speed for 10 seconds and Heal restores full health. Only the dhaba, petrol pump and medical store stay open at night. New models need keeper and customer markers. The five existing shop types use local offsets.

- [Missions](missions.md) has the list of 51 role jobs, four island jobs and two replayable park events. Each role uses its animal move. Start at a marigold column or from Phone → Missions. Points and completed jobs are saved.

- Tiger and Tigress on HeroRig, one mesh and one material each, 77 bones, 32 shared clips. See [hero](hero.md).
- Bear, SheBear, Stag and Doe are built, animated and added to the hero picker. All six heroes can be picked, stand at the start point and ride the rickshaw in the app.
- The game opens in one Old City block (`world/old_city.gd`) with houses, shops, trees and street things, the original road launch and a [parkour and stunt park](stunt_park.md). Park sprint saves times by animal. The stunt loop awards points for the ring and long jump. Wheel landings and bike tricks earn points across the island. Riding and running both courses on a phone remain untested. Weather, three quality levels and saving work there.
- Motorcycle, rickshaw, car and jeep from the pictures, with rocket and monster tyres. Three pedals: brake, backward, forward.
- The original ten townspeople stay in the Old City block. On the island, 12, 16 or 20 more load with the game. Farm and dock workers, airport passengers, beach walkers and temple visitors change activities at night. Walkers join marked crossings while traffic has red. The crowd crosses the Old City gates, visits stalls, waits at stops and sits on benches. Walkers watch fights, step aside for runners and hurry home in rain. Half as many come out at night. Low allows eight awake people and fewer than 25,000 triangles, including practice and patrol.
- A police car patrols the cross road and the main road (`scripts/patrol.gd`). It stops for people and vehicles. Take it, or call it from the phone, and the officer steps out and comes after you on foot. He does not go back on patrol until the game restarts.
- Hands, feet and wheels really touch: fists close round the bar and follow it, feet stand on the pegs, wheels follow the ground, and everything has a soft ground shadow at every quality level. See Contact in [workflow](workflow.md).
- A slim status strip shows health, place, speed and the health of a rival.
- Kurta for Tiger and zip jacket for Tigress in the hero picker.
- The HUD, phone menu, hero picker, pause and splash are in the app only. See [interface](interface.md).
- New app icon, splash and title are in place, made from `concept/ui/` by `scripts/tools/app_art.py`. Android draws the splash picture itself (`drawable-nodpi`), so it is there before the app code and the engine start; the app adds title and loading line. The splash and title were seen in the app. The icon was not looked at on the phone's app list.

- Phase 1 controls: drag to look, sprint, attack, guard, and buttons that work with several fingers at once.
- The camera keeps the same feel at any frame rate, steps in front of walls, hides the hero when a wall pushes it right up close, pulls back at speed, and returns behind the target 1.6 seconds after the last drag.
- Loading draws the world piece by piece behind a progress line. Vehicle paints share one shader. Keep new materials to the same options, because every different kind adds loading time.

- Walking, running and sprinting come from recordings of real people and were approved by the author on 2026-12-23. See [hero](hero.md).
- Fighting: a combo of two punches and a kick, guard while held, dodge on a quick tap, flinching from four sides, falling on the back or the front, getting up. Roar and horn scare people. A vehicle knocks people down.
- Practice, in the phone menu, goes to two partners: a bear that hits back and a doe that runs away and hides.

## Picture notes for building

- `ground.webp` and `walls.webp` in `concept/buildings/` tile, but asphalt, plaster, dirt and grass look mirrored. Use a crop and mix it, or ask for new ones. Brick, tin and paving are fine.
- Vehicles: build right-hand drive, although one jeep view shows the wheel on the left.
- Townspeople have front and back views only.

## Next

The author's feedback on this version. Then traffic and the police chase from phase 7 of the [plan](plan.md).

## Fixed crash, 2026-12-23

The game closed and started again whenever Android changed a system setting, for example text size or screen density. Android then rebuilds the screen, and Godot can only start once in a process, so our restart code ran. `AndroidManifest.xml` now lists these changes in `configChanges`, so the game goes on. Never shorten that list. The `phone` part of `app_test.py` checks it.

A missing model file also closes the app at start, because the released engine does not stop at a missing scene.

## Tested

The author's phone, 2026-12-23: version 0.5 works, steady 60 FPS at Low. The author reported that a later version closes after some time.

The emulator (Pixel 8 Pro), 2026-12-23, this version: every part of `app_test.py` passes, 146 checks, including all vehicles, all heroes, wheels, hands and feet, the ramp, the phone settings and the police car. The soak part played 10 rounds in one run of the game without a restart, and memory stayed level.

Also checked by hand: a 640 × 360 dp screen, and leaving the app while running (the hero stands still on return).

Godot 4.7.2 headless on Low, 2026-12-24. Across 21 road trips of 200 m, 209 placements during travel passed the distance and camera checks. The largest ground error was 10.8 cm. Peak counts were eight awake and 21,443 triangles. In 500 arrivals looking north from (40, 0, 90), at least five people were in view. Phone performance with the new cast is untested.

## Not tested

Version 0.8 on a real phone. Two crashes were reported for 0.7: a Realme RMX3263 ran out of memory because of an engine leak, which 0.8 avoids, and a Samsung SM-S948B stopped with an engine fault whose cause is not known, because the report was cut off.

## Removed

The old town, nature kits, six first-version characters, their rig, and their docs were removed on 2026-12-22. To look at them, use the local git tag `before-cleanup-2026-12-22`.
