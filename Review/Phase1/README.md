# Phase 1 · River study

Open index.html locally to compare the three views at both resolutions across four passes. The cameras are inside the same 20 m square. The rest of the existing valley stays visible. No new area or camera was added.

## Reproduce the final pass

From Monsoon with Godot 4.7.2 on PATH, run the following with a fresh capture name. The receiver binds to localhost on port 6158. Leave the small render window visible.

```sh
godot --headless -s Tools/phase1_maps.gd
sh Tools/phase1.sh repeat
python3 -B Tools/retry.py repeat
```

Use the saved names before, maps, projected and final only when deliberately replacing evidence. Tools/phase1_report.py reads these four names. Each .jsonl contains Godot Visual Profiler packets and markers. The matching .json contains the eye position, 75-frame interval statistics, Godot texture counter and the 85 managed batch selections. These selections are independent of final renderer culling. The custom river fig and scanned fern share the top two slots to avoid switching them to a different procedural shape. Group membership and instance transforms are static after initialization.

## Change boundary

- Tools/scans.gd and 15 Kit/Scans texture resources. All source sets are 1024 px. Hero sets allow 1024–2048 and common sets allow 512–1024. The loader never enlarges smaller inputs.
- World/detail.gd. Pixel size is estimated from the projected mesh span, instance scale and camera depth. A group uses its largest potentially visible member. There is 10% detail hysteresis, a 3 m visibility margin and an extent allowance. The tuned version shortens the highest-detail range for groups larger than four. It caches stationary camera results. The first projected version is retained as a text comparison.
- Only capture, validation and reporting tools were added. The original renderer, lights, geometry, scene layout, player and 60 fps cap are unchanged. No new art, no Blender edits. No final quality approval or movement stability claim.

The raw screen timer includes the frame limiter. Visual Profiler CPU duration is a render timeline and may include waits. GPU timestamps of zero are unavailable data. Native-profile timing on the Metal renderer is reserved for a later phase. Keep the source and license links in index.html with any extracted images.
