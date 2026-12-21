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

## Rebuild note

After the rebuild, keep automated tests under `tests/`. Gemini Helium owns optimization → Godot → Android testing. Do not launch benchmarks while files are being cleared, and do not write or send agent prompts until the author asks.

## Waterwheel handoff for Gemini

Run from Monsoon on Mac. Keep the test window visible until PASS.

```sh
godot --rendering-method gl_compatibility --fixed-fps 60 --always-on-top -s Sources/test_waterwheel.gd
```

The script creates one isolated instance of `res://Assets/Waterwheel/Waterwheel.tscn`. Check the log for atlas, draw, mesh, rotation and collision results. Compare `build/gd_*.png` with the local Blender references `build/bl_*.png` and inspect the paired `build/switch_*.png` frames. Rain uses overcast lighting only.

For interactive QA use a temporary test scene. Place the pivot 1.35 m above water. Try 0, 6 and −6 rpm. Check player capsule contact at both supports, the feet and the paddle guard. At 75° vertical FOV move out past 26.4 and 49.5 m, then back through 40.5 and 21.6 m. Watch for chatter, highlight changes and shadow jumps. Repeat on Pixel 8 Pro before sign-off. Leave the live world and Phase 3 untouched.
