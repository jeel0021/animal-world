# Status

Updated 2026-12-22.

## Working now

- Tiger and Tigress on HeroRig, one mesh and one material each, 77 bones, 16 shared clips. See [hero](hero.md).
- Bear, SheBear, Stag and Doe are built, animated and added to the hero picker. They pass the file and motion checks, but **have not been run in the app yet**.
- The game opens on a plain test ground (`world/test_ground.gd`) with steps, a wall, a launch ramp, crates and lamps.
- Walk, run, sprint, jump, land, roar, riding, weather, three quality levels, and save all run there. The HUD, phone menu, hero picker, pause and splash are in the app only, in our own minimal style. See [interface](interface.md).
- The motorcycle, rickshaw, rocket and monster tyres are **stand-ins** from the old art. Delete each one when its new version is ready.
- New app icon, splash and title are in place, made from `concept/ui/` by `scripts/tools/app_art.py`. Not seen in the app yet.

## Next

Build the app and run `app_test.py`, which now also picks, walks and rides with the four new heroes. The build on 2026-12-22 stopped itself at the 15 GB disk limit. Then phase 1 of the [plan](plan.md).

## Tested

Emulator Pixel_8_Pro, Android 17, 2026-12-22, `scripts/tools/app_test.py`: ALL PASS, before the four new heroes and new app art were added. It covers opening, joystick, weather, entering, driving and leaving the bike, phone, quality, hero picker, pause, and settings kept after a restart.

The emulator mostly shows 60 FPS at Low and 30 at High, which are the set limits, with dips to about 35 at Low during the test. Loading takes about 20 seconds there.

Mac, 1280 × 720, Medium quality, 2026-12-22: hero on test ground 32 draw calls and 14,700 triangles. Riding with both vehicles in view 123 and 28,632. The stand-in vehicles cause most of it.

## Not tested

Any real phone, Realme C21Y, two fingers at once, the four new heroes, the new app art and long play sessions.

## Removed

The old town, nature kits, six first-version characters, their rig, and their docs were removed on 2026-12-22. To look at them, use the local git tag `before-cleanup-2026-12-22`.
