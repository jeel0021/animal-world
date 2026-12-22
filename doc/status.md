# Status

Updated 2026-12-22.

## Working now

- Tiger and Tigress on HeroRig, one mesh and one material each, 77 bones, 16 shared clips. See [hero](hero.md).
- The game opens on a plain test ground (`world/test_ground.gd`) with steps, a wall, a launch ramp, crates and lamps.
- Walk, run, sprint, jump, land, roar, riding, weather, three quality levels, and save all run there. The HUD, phone menu, hero picker, pause and splash are in the app only.
- The motorcycle, rickshaw, rocket and monster tyres are **stand-ins** from the old art. Delete each one when its new version is ready.
- App icon, splash, title and menu icons are also old art and still in use, in `app/assets/` and `assets/ui_branding/`.

## Next, in order

1. Reaction system and the missing clips.
2. Bear, SheBear, Stag and Doe, once their pictures are made.
3. New vehicles.
4. Island map: approve the layout, then grey shapes, then the first finished tile.

## Measured

Mac, 1280 × 720, Compatibility renderer, 2026-12-22, `tests/test_capture.gd` at Medium quality:

| View | Draw calls | Triangles |
|---|---:|---:|
| Hero on test ground | 32 | 14,700 |
| Riding, both vehicles in view | 123 | 28,632 |

The stand-in vehicles cause most of the draw calls, which is a reason to rebuild them as single meshes.

## Not tested

The Android app has not been rebuilt since the clean-up. Phone FPS, Realme C21Y, short tails and long play sessions are untested.

## Removed

The old town, nature kits, six first-version characters, their rig, and their docs were removed on 2026-12-22. To look at them, use the local git tag `before-cleanup-2026-12-22`.
