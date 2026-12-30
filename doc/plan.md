# Phase plan

The goal is a phone open world in the spirit of GTA and Indian games like Sharu Bhai: walk, fight, steal a ride, escape the police, take missions, all as an animal hero.

The author asked on 2026-12-23 to go on through the 47 pictures without stopping at each phase. The [asset checklist](assets.md) shows how far that is.

One phase at a time. A phase starts when the one before it passes on the emulator and the author has said yes to it. Pictures are ordered one phase early, so nobody waits.

| Phase | Player can now | Pictures needed | State |
|---:|---|---|---|
| 0 | Open the app, walk, ride, change hero and weather | none | done |
| 1 | Move, look around and act with proper mobile controls | Batch 6, done | controls built; historical 60 FPS report does not pass the current build |
| 2 | Fight, get hit, fall, get up, get scared | none | built |
| 3 | Play as Bear, SheBear, Stag or Doe | Batch 1, done | done |
| 4 | Drive across the whole island in plain grey shapes | Batch 2, done | map approved |
| 5 | Drive the new bike, auto, car and jeep | Batch 3, done | built |
| 6 | Explore one finished Old City block | Batches 4 and 7, done | built |
| 7 | Meet townspeople, traffic and police | Batch 5, done | people walk the street and a police car patrols, no traffic or chase yet |
| 8 | Earn points, do missions, own a garage | none yet | |
| 9 | Explore every region finished | one batch per region | |
| 10 | Install a smooth release build | store pictures | |

## Phase 1 · Mobile controls and camera

- Already in: our minimal [interface](interface.md), the joystick, and buttons that change when driving.
- App: drag anywhere on the right to look, sprint and attack buttons, tidy spacing on small phones.
- Game: smooth camera that avoids walls and pulls back at speed. Shorter loading.
- Pass: with two fingers, run in a circle while turning the camera, jump, enter the bike, drive, leave. Nothing sticks when a finger lifts or the app goes to the background.

## Phase 2 · Reactions and fighting

- Bake the missing clips listed in [hero](hero.md). Add `scripts/reactions.gd`.
- Punch combo, kick, dodge and block. Hits push the target back in the right direction. A hero can wave or flinch while walking.
- A few practice dummies using Tiger and Tigress to hit, scare and bump with a vehicle.
- Pass: each reaction is seen from a tap in the app, from all four sides, on both body sizes, with feet on the ground and no broken poses.

## Phase 3 · Bear and Deer

- Build four heroes from Batch 1 on the same rig. Add hooves, antlers and short tails. Bake a heavy body size for Bear.
- Pass: all six heroes can be picked, and each one walks, fights, rides both vehicles and shows no holes or stretched paint.

## Phase 4 · Grey island

- Author approves the map picture. Build the coastline, hills, water and main roads as light grey tiles that load around the player. Add the mini map to the app.
- Pass: drive the full ring road without a hole, a visible loading stop or a fall through the ground. The author agrees the distances feel right.

## Phase 5 · New vehicles

- Motorcycle, auto-rickshaw, hatchback and jeep, one body mesh each, with turning wheels and steering. Better handling, damage marks, horn and enter animation. Delete the old stand-ins.
- Pass: every vehicle is entered, driven, crashed, jumped and left. Hands stay on the controls.

## Phase 6 · First finished block

- One 250 × 250 m Old City block: buildings, chai tapri, wires, signs, props, wet roads and night lights. This block sets the quality and phone budget for all others.
- Pass: walk every street in sun, monsoon and night. The author tries the APK on a real phone and we measure it. No further art before this block runs well there.

## Phase 7 · Living city

- Townspeople who walk, talk, sit and run away. Traffic that follows roads. Police with a wanted level.
- Pass: cause trouble, get chased, escape or get arrested, and carry on playing.

## Phase 8 · Game

- Outfits for every hero, bought and changed in a clothes shop and in the hero picker. Two test outfits come earlier, from Batch 8.
- Points, shops, garage with jugaad upgrades, save points and the first ten missions with a short story.
- Pass: a new player goes from the first screen to the end of mission three without help.

## Phase 9 · Whole island

- Finish regions in this order: city, highway, beach, farmland, port, hills, jungle, lake, airport, southern islands.
- Pass for each: same checks as phase 6.

## Phase 10 · Release

- Tune on real phones, reduce the download, add sound, settings, icon and store page.
- Updates come through the Play Store without a server (`AppUpdate.java`). At the start the app asks Play for a newer version, Play shows its own update screen, installs it and opens the game again. Nobody is interrupted while playing, and a refused or failed update never blocks the game.
- Every release needs a higher `versionCode` in `app/android/app/build.gradle`, the same app id and the same signing key. It works only for copies installed from the Play Store.
- Before the first upload: the author's own signing key instead of the debug key, an app bundle (`.aab`), and the author's yes to the app id. `com.multicodegenius.junglecity`, from the author's web address, is temporary. The id can never change after that upload.
- Test the update with two versions through Play's internal app sharing. The emulator with an installed APK can only show that the game starts normally without Play's answer.
- Pass: 30 minutes of play on the target low-end phone without a crash or overheating, sustaining 60 FPS in every gameplay and menu view at Low quality. Record average FPS, 1% low and frame-time stalls for each region and activity; a drop below 60 FPS fails the performance target.

## How each phase ends

1. Build the app, run it on the emulator and test by touch, as in [testing](testing.md).
2. Save the work in a commit and update [status](status.md).
3. Show the author screenshots, what passed, what failed and the APK.
4. Stop and wait for the author's yes.
