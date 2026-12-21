# Pixel 8 Pro AVD measurements

Use bash Tools/mobile/export.sh bench test followed by bash Tools/mobile/check.sh test with the Android platform-tools on PATH and the existing AVD on emulator-5554. Only use the dedicated staging directory. Use game instead of bench for a playable APK. The instrumented export injects forward movement into the staged player controller. Each suite measures three runs of 140 process-frame intervals after 12 warmup frames per route. Pool the intervals and compute 1% low as the reciprocal of the mean of the slowest five. These are debug process intervals, not physical input or display latency.

Step B used 1280×720. Baseline walk averaged 56.52 FPS with 18.03 low. Flight averaged 58.41 with 17.86 low. After spatial batching High produced 57.86 / 20.53 walking and 59.09 / 22.75 flying. Low produced 60.04 / 48.49 and 60.00 / 54.15 respectively. Low disables sun shadows, MSAA and the mirror and uses 12 m grass. Medium uses a single 26 m shadow range and 320×180 mirror. High keeps both cascades and 512×288 mirror. Select with F1–F3.

Per-view draw calls shown as baseline / High / Low. Main excludes mirror and sun shadows. Sun is the difference when disabling sun shadows with the mirror off. Mirror includes its shadows. Separate object deltas measure scene groups hidden individually across passes and must not be added to pass counts. Vegetation is a proxy including other instanced ground cover. Some stones share batches. Probe settings can affect shadow cache reuse.

View | Total | Main | Sun | Mirror | Vegetation | Castle | Terrain | Station
---|---|---|---|---|---|---|---|---
Station | 1687/1120/303 | 429/293/303 | 437/287/0 | 821/540/0 | 362/362/118 | 8/7/0 | 95/95/34 | 1111/545/112
Banyan | 1326/981/193 | 222/194/193 | 310/236/0 | 794/551/0 | 390/390/98 | 0/0/0 | 80/80/24 | 718/373/34
Falls | 674/621/181 | 194/181/181 | 142/131/0 | 338/309/0 | 353/353/99 | 0/0/0 | 88/88/29 | 149/96/20
Jetty | 1386/1026/266 | 359/268/266 | 339/241/0 | 688/517/0 | 317/317/93 | 0/0/0 | 98/98/33 | 941/581/133
Castle | 1339/887/240 | 354/241/240 | 320/207/0 | 665/439/0 | 247/247/73 | 993/541/133 | 98/98/33 | 0/0/0

Step C expands the Android viewport to fit wide screens. The Pixel 8 Pro reports 1602×720 logical pixels on a 2992×1344 display. Drag left stick to walk, drag open space to look, tap Jump or Fly, and hold Up or Down in flight. Tap the current quality label to cycle presets. FPS toggles engine metrics. Realme hardware remains untested.

The editor-only plugin is enabled by a local override.cfg. Move it aside when rolling back Step A. It is excluded from the staging copy along with the local Codex settings.

## Step D · Full-width Android Low

On this Pixel 8 Pro AVD the internal viewport expanded to 1602×720. The low preset skips mirror frustum checks and sun shadow rendering. The benchmark build excludes touch UI. Three runs per route produced these measurements.

Mood | Walk average / 1% low | Flight average / 1% low | Mean frame time walk / flight
---|---|---|---
Morning | 58.97 / 21.58 | 59.70 / 35.08 | 16.96 / 16.75 ms
Rainy | 58.95 / 23.47 | 58.26 / 16.14 | 16.96 / 17.16 ms
Night | 59.30 / 27.14 | 59.21 / 23.91 | 16.86 / 16.89 ms

In camera order, the morning views used 306, 221, 192, 283 and 251 draws. Android dumpsys PSS at benchmark completion was 357329 KiB versus 355101 KiB before. These snapshots include shared and managed memory. Longest recorded interval was 116.08 ms in rainy flight. Even with prewarming the rain shader and reusing the tone mapper for lightning, the 60 FPS target is not sustained. The original first rainy walk had a 2601.93 ms interval. Cache state may contribute to the improvement.

Tap the top-right mood button to cycle Morning, Rainy and Night. On desktop M changes moods, F1–F3 set quality, and day/night runs unless paused with P. Android Low locks time to the selected mood. The optional FPS panel times touch delivery in Godot to the next frame_post_draw signal. It does not measure the touchscreen, GPU completion or display latency.

Historical Mac Phase 1 ranges for Station 63.14–66.28 versus 62.30–65.51, Banyan 62.49–66.68 versus 61.85–63.58, Falls 87.61–88.34 versus 86.34–89.86, and Castle 90.79–95.90 versus 85.75–93.67 overlap. A three-run overlap cannot establish noise or a particular cause. Static camera measurements exclude streaming overhead. No new Mac or physical phone gameplay was run.
