# Testing

Run from Monsoon with Godot 4.7.2 and gl_compatibility.

## Mac

Open the project and press F5 for a visual check. Visit cameras 1–5, walk and fly, cross the gate, swim and change moods with M. F1–F3 select quality. For automated checks use the following commands.

```sh
godot --headless --fixed-fps 60 --quit-after 1800 -s Sources/test_cycle.gd
godot --headless --fixed-fps 60 --quit-after 1800 -s Sources/test_flight.gd
```

Require PASS in each run. Inspect the logs for missing resources and script errors even if the exit code is zero.

## Android

Use the Pixel_8_Pro AVD on emulator-5554 with adb on PATH. Verify the retained build with `(cd build && shasum -a 256 -c Monsoon.apk.sha256)`. Use a separate name for test exports.

```sh
bash Tools/mobile/export.sh bench probe
bash Tools/mobile/check.sh probe
bash Tools/mobile/export.sh game playable
bash Tools/mobile/play.sh playable
```

The probe replaces the installed game temporarily. Finish with the playable build. Check fullscreen edges, movement, look, jumping, flight, presets and moods. The FPS panel measures touch delivery to Godot’s next post-draw signal. It excludes screen response.

Realme C21Y performance remains unverified until measured on that phone.
