# Testing

Run from the project folder with Godot 4.7.2.

```sh
godot --headless --import                              # after adding or changing assets
godot --headless -s tests/test_smoke.gd                # must end in ALL PASS
godot --headless -s tests/test_app_link.gd             # app buttons to game, must end in ALL PASS
godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/test_capture.gd   # screenshots in tmp/, look at them
godot --rendering-method gl_compatibility --always-on-top -s tests/test_perf.gd     # only when speed matters
```

The tests may print a few "leaked" or "resources still in use at exit" lines. Any other error is a failure.

For heroes and clips also run the checks in [hero](hero.md).

The Mac window shows only the 3D world, because all interface is in the app. Keys on Mac: WASD move, Shift sprint, Space jump, E enter or leave a vehicle, R roar, H horn, M weather, C next hero, B rocket, T monster tyres, F1 to F3 quality.

## Android

```sh
sh scripts/tools/disk_check.sh
cd app && npm run android:apk
```

This builds `build/JungleCity.apk` with Node, JDK 17, Android SDK 37 and NDK 28.2. It stages several gigabytes in `build/hybrid/`, so run `sh scripts/tools/clean.sh --builds` when you no longer need them. Use the Pixel_8_Pro emulator for layout and touch checks. Emulator FPS says nothing about real phones. Realme C21Y is the low-end target and stays untested until someone measures it.
