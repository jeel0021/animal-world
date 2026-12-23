# Status

Updated 2026-12-23. Progress on the 47 pictures is in the [asset checklist](assets.md).

## Working now

- Tiger and Tigress on HeroRig, one mesh and one material each, 77 bones, 32 shared clips. See [hero](hero.md).
- Bear, SheBear, Stag and Doe are built, animated and added to the hero picker. All six heroes can be picked, stand at the start point and ride the rickshaw in the app.
- The game opens on a plain test ground (`world/test_ground.gd`) with steps, a wall, a launch ramp, crates and lamps.
- Walk, run, sprint, jump, land, roar, riding, weather, three quality levels, and save all run there. The HUD, phone menu, hero picker, pause and splash are in the app only, in our own minimal style. See [interface](interface.md).
- The motorcycle, rickshaw, rocket and monster tyres are **stand-ins** from the old art. Delete each one when its new version is ready.
- New app icon, splash and title are in place, made from `concept/ui/` by `scripts/tools/app_art.py`. The splash and title were seen in the app. The icon was not looked at on the phone's app list.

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

Vehicles from the pictures, then the rest of the [asset checklist](assets.md) in its order.

## Tested

The author's phone, 2026-12-23: version 0.5 works, steady 60 FPS at Low.

Emulator Pixel_8_Pro, Android 17, 2026-12-23, `scripts/tools/app_test.py`: every part passes except the camera-behind-a-wall step, where the test run stopped short of the wall. Name one part to run only that part. It covers fighting, guard, dodge, scaring, a vehicle hitting a person, two fingers at once (run and sprint, run and jump, drive and steer), looking, attack, the camera behind a wall, opening, picking all six heroes and riding with each new one, joystick, weather, entering, driving and leaving the bike, phone, quality, hero picker, pause, and settings kept after a restart.

The emulator mostly shows 60 FPS at Low and 30 at High, which are the set limits, with dips to about 30 at Low just after changing hero. From tap to play takes about 13 seconds there at Low and 16 at High. Nearly all of it is preparing shaders.

Mac, 1280 × 720, Medium quality, 2026-12-22: hero on test ground 32 draw calls and 14,700 triangles. Riding with both vehicles in view 123 and 28,632. The stand-in vehicles cause most of it.

Also checked by hand: a 640 × 360 dp screen, and leaving the app while running (the hero stands still on return).

## Not tested

Version 0.6 on a real phone, Realme C21Y, turning the camera with one finger while running with another, the new heroes on the motorcycle, and long play sessions.

## Removed

The old town, nature kits, six first-version characters, their rig, and their docs were removed on 2026-12-22. To look at them, use the local git tag `before-cleanup-2026-12-22`.
