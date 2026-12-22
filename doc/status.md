# Status

Updated 2026-12-22.

## Working now

- Tiger and Tigress on HeroRig, one mesh and one material each, 77 bones, 16 shared clips. See [hero](hero.md).
- The game opens on a plain test ground (`world/test_ground.gd`) with steps, a wall, a launch ramp, crates and lamps.
- Walk, run, sprint, jump, land, roar, riding, weather, three quality levels, and save all run there. The HUD, phone menu, hero picker, pause and splash are in the app only, in our own minimal style. See [interface](interface.md).
- The motorcycle, rickshaw, rocket and monster tyres are **stand-ins** from the old art. Delete each one when its new version is ready.
- App icon, splash and title are also old art and still in use, in `app/assets/` and `assets/ui_branding/`.

## Next

Phase 1 of the [plan](plan.md). Pictures the image agent can make now: batches 1, 2 and 6 in [prompts](../concept/prompts.md).

## Tested

Emulator Pixel_8_Pro, Android 17, 2026-12-22, `scripts/tools/app_test.py`: ALL PASS. It covers opening, joystick, weather, entering, driving and leaving the bike, phone, quality, hero picker, pause, and settings kept after a restart.

The emulator mostly shows 60 FPS at Low and 30 at High, which are the set limits, with dips to about 35 at Low during the test. Loading takes about 20 seconds there.

Mac, 1280 × 720, Medium quality, 2026-12-22: hero on test ground 32 draw calls and 14,700 triangles. Riding with both vehicles in view 123 and 28,632. The stand-in vehicles cause most of it.

## Not tested

Any real phone, Realme C21Y, two fingers at once, short tails and long play sessions.

## Removed

The old town, nature kits, six first-version characters, their rig, and their docs were removed on 2026-12-22. To look at them, use the local git tag `before-cleanup-2026-12-22`.
