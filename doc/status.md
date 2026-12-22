# Status

Updated 2026-12-22.

## Working now

- Tiger and Tigress on HeroRig, one mesh and one material each, 77 bones, 16 shared clips. See [hero](hero.md).
- Bear, SheBear, Stag and Doe are built, animated and added to the hero picker. All six heroes can be picked, stand at the start point and ride the rickshaw in the app.
- The game opens on a plain test ground (`world/test_ground.gd`) with steps, a wall, a launch ramp, crates and lamps.
- Walk, run, sprint, jump, land, roar, riding, weather, three quality levels, and save all run there. The HUD, phone menu, hero picker, pause and splash are in the app only, in our own minimal style. See [interface](interface.md).
- The motorcycle, rickshaw, rocket and monster tyres are **stand-ins** from the old art. Delete each one when its new version is ready.
- New app icon, splash and title are in place, made from `concept/ui/` by `scripts/tools/app_art.py`. The splash and title were seen in the app. The icon was not looked at on the phone's app list.

## Next

Phase 1 of the [plan](plan.md). The author approved the four new heroes and the world look on 2026-12-22. Pictures to make next are in [prompts](../concept/prompts.md).

## Tested

Emulator Pixel_8_Pro, Android 17, 2026-12-22, `scripts/tools/app_test.py`: ALL PASS. It covers opening, picking all six heroes and riding with each new one, joystick, weather, entering, driving and leaving the bike, phone, quality, hero picker, pause, and settings kept after a restart.

The emulator mostly shows 60 FPS at Low and 30 at High, which are the set limits, with dips to about 30 at Low just after changing hero. Loading takes about 20 seconds there, and 45 the first time after installing.

Mac, 1280 × 720, Medium quality, 2026-12-22: hero on test ground 32 draw calls and 14,700 triangles. Riding with both vehicles in view 123 and 28,632. The stand-in vehicles cause most of it.

## Not tested

Any real phone, Realme C21Y, two fingers at once, the new heroes on the motorcycle, walking or running with them by joystick, and long play sessions.

## Removed

The old town, nature kits, six first-version characters, their rig, and their docs were removed on 2026-12-22. To look at them, use the local git tag `before-cleanup-2026-12-22`.
