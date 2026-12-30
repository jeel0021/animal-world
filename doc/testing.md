# Testing

We test the real app on the Android emulator, by touch. Do not open Godot or run the game on the Mac to test. The build uses Godot by itself in the background to pack the game.

## Every change

This is compulsory, for every single test and every single view: run `sh scripts/tools/fresh_app.sh [save.json]` before each launch. Never measure or judge a launch that uses a cache. Every test starts from a fresh app: `emulator.sh` uninstalls before it installs, so there is no old save or shader cache. Report the cold launch time and the frame rate from that first run. A test save may be put in afterwards only to reach a place.

1. Close the emulator. Building beside it fills the Mac's memory, and that eats disk space.
2. `python3 scripts/tools/build_app.py`. It takes about a minute, checks storage and memory of the Mac before and after, and stops itself below 15 GB free. Look in `tmp/build.log` for script errors.
3. `rm -rf build/hybrid`, then `sh scripts/tools/emulator.sh`. This starts Budget_Phone (Android 11, 720 x 1600, 60 Hz, 2 GB) with the Mac graphics chip and installs the app. `RAM=1536` in front gives it less memory. `BIG=1` starts Pixel_8_Pro (Android 17, 120 Hz, 4 GB), then test with `HZ=120`. Started any other way, it may draw on the CPU and take minutes to load.
4. Open the device in T3 Code with `device_open`, so the author can watch.
5. `python3 scripts/tools/app_test.py <agent-device path>`. It taps through the whole app, checks the game's live state after each step, and must end in ALL PASS. It checks storage and memory of the Mac and of the phone before and after.
6. Look at `tmp/test_*.png`. The script cannot see a broken pose or an ugly screen.
7. Before giving out an APK, run the `soak` part too. It plays everything over and over in one run of the game and stops at the first restart.
8. After adding a shader or material, delete the app's `files/shader_cache` on the emulator and run the part `freeze`. It goes to every place and fails when one frame takes over 250 ms. Without an empty cache it proves nothing. The log line `FREEZE` says where and why.
9. Try the new thing yourself by touch, and add a step for it to `app_test.py`.

After changing anything that is removed during play (jobs, cars, people, map tiles, held things), run `sh scripts/world/check_lifetimes.sh`. A phone build closes when a removed thing is still used.

For memory changes, run `sh scripts/world/check_memory.sh` after importing assets. It runs the real main scene through 100 repetitions of each isolated action and 60 combined rounds. It prints object, node, orphan and resource counts and static bytes every ten rounds. The garage checkpoints use the same hero, weather, quality and tile set. After checkpoint 20, the bounds are 120 extra objects, 48 nodes, 64 resources and 4 MiB of static memory, with zero orphan nodes. Godot headless cannot measure Android graphics driver or app memory. Use the phone soak for those.

For the stunt ramp, run `sh scripts/world/check_stunt_ramp.sh`. It checks the parked bike from the normal Stunt Park entry and a recorded shallow-rise stall. The longer check in `scripts/world/check_drive_grades.gd` covers all five ramp profiles and five hill grades with five vehicle types. Run it with `godot --headless --fixed-fps 30 --script scripts/world/check_drive_grades.gd` and again with `--fixed-fps 60`.

For heroes and clips, also run the Blender checks in [hero](hero.md).

## Reading the game

`app_test.py` launches the app with `jc_probe` on. The app then writes its state, messages and input to the Android log under the tag `JungleCity`. To check something new, add it to the state in `host/bridge.gd`.

Launch, tap and take screenshots only with `agent-device`. Use `adb` only to install and to read logs.

## What the emulator cannot tell

Its FPS and loading time are not a phone's. At the end of a phase, build with `--phone` and give the author `build/JungleCity.apk` to try. Realme C21Y is the low-end target.

The release performance gate is **60 FPS (16.7 ms per frame) on the target budget phone at Low quality** in menus and every playable region and activity, including combat, driving, flight, day, rain and night. Record the same route, view, resolution, average FPS, 1% low, stalls, draw calls, memory and temperature after loading and during a 30-minute soak. The author's report of 22 FPS on a phone for the current build fails this gate; the exact device and bottleneck still need measurement. Emulator FPS is diagnostic only.
