# Monsoon status

## Done

Phase 2 through Step D is complete. The open valley has streamed terrain, a castle, flight, touch controls, quality presets and WorldState weather with CC0 audio. Android Low has three fixed moods. Mac retains the day/night cycle.

The local debug build is `build/Monsoon.apk` (197,065,127 bytes, ARMv7 and ARM64). Its SHA-256 is beside it. The cleanup verified the checksum, loaded 291 resources and passed the headless scene, cycle and flight checks.

## Recorded results

Pixel 8 Pro emulator, Low, 1602×720, HUD excluded. Three runs per route, each with 12 warmup and 140 measured intervals. Each cell gives average FPS / 1% low FPS / mean ms. The low uses the slowest five pooled intervals.

| Mood | Walk | Flight |
|---|---|---|
| Morning | 58.97 / 21.58 / 16.96 | 59.70 / 35.08 / 16.75 |
| Rainy | 58.95 / 23.47 / 16.96 | 58.26 / 16.14 / 17.16 |
| Night | 59.30 / 27.14 / 16.86 | 59.21 / 23.91 / 16.89 |

Morning draw calls for Station, Banyan, Falls, Jetty and Castle were 306, 221, 192, 283 and 251. Final benchmark PSS was 357,329 KiB. Earlier 1280×720 walk / flight averages were 56.52 / 58.41 before batching, 57.86 / 59.09 on High and 60.04 / 60.00 on Low.

The older Phase 1 Mac M2 fixed views averaged 63.89, 62.84, 87.66, 65.81 and 88.83 FPS respectively at 1280×720. These predate weather.

## Known issues

The emulator missed sustained 60 FPS. Rainy flight peaked at 116.08 ms. The emulator recompiled a cached shader. Headless cleanup checks reported a macOS certificate lookup error and 4–6 resources still held on exit. No missing resources were reported.

## Pending and next step

Measure the current build on Mac and Realme C21Y. Target 60 FPS on Mac and emulator and at least 30 on the phone. Check the station pack licence before redistribution. Phase 3 machinery awaits approval.
