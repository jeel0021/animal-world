# Status

Updated 2026-12-24. Progress on the 47 pictures is in the [asset checklist](assets.md).

## Start here next time

Stopped on 2026-12-24, 18:40, by the author's order. Nothing is running.

**Clean build:** `build/JungleCity.apk`, 138.7 MB, built from empty on 2026-12-24 at 18:29 from game commit f382ec0. It starts on the emulator, and the `move` and `flight` touch tests pass on it. All other touch tests except `soak` and `air` passed on the build made 20 minutes earlier from the same game files. It has not been on a real phone.

**In this build, not yet approved by the author:** real tree and plant models, birds that hide the tail until the wings open, street birds that fly over the roofs, the new sound, the mail bag that hangs straight.

**Do first, in this order:**

1. Fly a bird over the whole island: `python3 scripts/tools/app_test.py <agent-device path> air`. It flies by touch through 20 places and saves `tmp/test_air_*.png` and `tmp/air.json`. It was stopped after the first place, Old City, so the other 19 are not flown and the script has never run to its end. Look at every picture and fix what is wrong.
2. Look at trees close up in Jungle reserve, Wetlands (mangroves), Beach island and Southern islands. Only Pahadi Hills and one Farmland tree were seen close, and they look right. From far away the jungle showed many bright tan trunks in a row. Judge that with the hero standing there.
3. See a street bird fly, and a bird hero without tail on the ground and with tail in the air.
4. Run `check_open_ground.sh`, `check_ground_ready.gd` and `check_drive_grades.gd` in `scripts/world/`. They have not run since the trees changed. Then `soak`, and the emulator with 1024 and 1536 MB.
5. Sound: the author listens and says what is wrong. Animal voices come after that.
6. Real phones: crash and FPS on the Realme and the Samsung.

**Later:** more tall towers, softer river banks, softer grass edges in Suryanagar, night look, 120 FPS on Low, final app ID, signing key and Play build.

**Git:** the work is committed on local `main` and is not pushed. Push only when the author says so.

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
