# Monsoon frame benchmark

Run from the project root on macOS with Godot 4.7.2 and Python 3. Use new tags to retain existing captures. Do not run two graphics jobs together. Close other GPU-intensive programs. The script reads process counters only for the Godot child it launches. No input automation, network or editor debugger is needed.

```sh
python3 Bench/audit.py
python3 Bench/run.py phase15 a 880536c,ce5e900,fade,maps
python3 Bench/run.py phase15 b maps,fade,ce5e900,880536c
python3 -B Bench/stats.py phase15
```

The revision runner extracts Assets, Kit, World, Tools and project.godot from the exact Git commit in a disposable folder and supplies the same measurement script. Fade uses ce5e900 with only the 85 visibility modes set to SELF. Saved values are DISABLED. A nonzero visibility margin with disabled fade is hysteresis. Renderer behavior depends on backend. Do not infer that a fade transition occurred from the property alone.

## Workload

- Apple M2. Native 1280×720 and 1920×1080 SubViewport textures, each with a shared world, the scene's live 512×288 mirrored viewport, and small host window. The normal title, input and physics-controlled movement are bypassed. The 3D scene, camera FOV, time of day, light and atmosphere remain. No game configuration changes during measurement.
- Godot V-Sync disabled, max_fps 0, automatic presentation disabled. Each engine iteration explicitly calls RenderingServer.force_draw(false, 1/60) to render without waiting for display presentation. One frame_pre_draw callback is required per measured frame. The render step is fixed, the timer uses real elapsed time. This is an offscreen workload. The OS compositor, present time and end-to-end latency are outside it.
- Seed 818 matches the atmosphere's RNG. River starts at the recorded Phase 1 eye height. Banyan and Waterfall call Player.visit(1) and (2). Sine offsets follow the same 1,800-frame loop in each view and return to zero for the screenshot. Sun transform is constant. Godot shader time and OS clock phases are not guaranteed pixel-identical between launches.
- Each view gets 600 moving warmup frames and 1,800 consecutive measured frames. Warmup uses negative indices so the trajectory is continuous. The PNG is captured at the exact anchor after 12 more draws, outside timing. No data discarded within the measured interval. CSV formatting, writes and readbacks happen outside it.
- Reported percentiles use nearest rank. Runs, pooled views and pooled resolutions are separate CSVs. A resolution fails if any individual view in either run exceeds p95 14 ms or p99 16.6 ms, or contains any frame above 33 ms. A frame exactly at a threshold is allowed. Pooled results are descriptive only.

## Counters and units

| Field | Source | Interpretation |
|---|---|---|
| wall_us | Time.get_ticks_usec() differences | End-to-end offscreen frame interval. Includes waits, script work and instrumentation. Statistics divide by 1,000. |
| draw_delta | RenderingServer.frame_pre_draw | Number of submitted draw callbacks. Does not assert GPU completion. |
| draw_calls / objects / primitives | Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME, RENDER_TOTAL_OBJECTS_IN_FRAME, RENDER_TOTAL_PRIMITIVES_IN_FRAME | Godot totals as returned, including other viewports. Scene objects and triangles cannot be inferred directly. |
| process_ms / physics_ms | Performance.TIME_PROCESS and TIME_PHYSICS_PROCESS × 1000 | Sampled engine monitor values. Godot refreshes these less often than every frame. Repeated values are expected. They are neither additive nor measures of CPU execution. |
| cpu_core_ms | macOS proc_pidinfo(PROC_PIDTASKINFO) pti_total_user + pti_total_system for the Godot child | Delta of cumulative scheduled thread execution at BEGIN and END markers, converted from Mach ticks with mach_timebase_info, divided by 1,800. Aggregate core-ms per frame across threads. It excludes blocked time, can include spinning, and can exceed wall time. Marker delivery has scheduling uncertainty. Not a per-frame CPU trace. |
| main_gpu_ms / reflection_gpu_ms | RenderingServer.viewport_get_measured_render_time_gpu for scene and mirror | Read only on RenderingDevice. Negative is unsupported, zero is unavailable. Values may lag submission. No GPU inference from wall time. |
| texture / buffer / vram | Performance.RENDER_TEXTURE_MEM_USED, RENDER_BUFFER_MEM_USED, RENDER_VIDEO_MEM_USED | Post-view snapshots in bytes, largest such snapshot in aggregate reports. Godot estimates, not total system allocation or dedicated VRAM on unified memory. |

The numbers in execution.json are cumulative process boundary samples plus the computed per-frame cost. The capture settings include backend, caps, anchor transforms and memory counters. Raw CSVs preserve the monitor samples. The profiler in the prior Phase 1 report measured a rendering timeline that included waits. It cannot be compared directly to scheduled core-ms.

## Texture audit

Bench/audit.gd inspects serialized ImageTexture resources in Assets, Kit/Maps and Kit/Scans rather than inferring sizes from filenames. RSCC is compressed Godot resource storage, RSRC is ordinary serialization. On-disk compression is distinct from GPU formats. The audit does not count framebuffer textures, PNG screenshots or concept boards. Sources is excluded from the importer. Tools/scans.gd builds resources directly. The fern mask is packed into the diffuse alpha channel. See Design/Sources.md for attribution.

The maps control uses ce5e900 with World/detail.gd from 880536c. A failed launch of the first fade pass was excluded before analysis because it stopped before completing the last view. Its full replacement is included. Run python3 -B Bench/report.py to rebuild the Phase 1.5 report. CSV summaries are grouped by view and resolution. Gate checks use unrounded data.
