extends SceneTree
## Fixed-view performance benchmark (avg/p95/worst ms, DC, tris) on Low/Med/High.
## Run: godot --rendering-method gl_compatibility --always-on-top -s tests/test_perf.gd

func _init() -> void:
	call_deferred("_run")


func _wait(n: int) -> void:
	for i in range(n):
		await process_frame


func _bench_view(label: String, cam: Camera3D, pos: Vector3, look: Vector3, frames: int = 45) -> Dictionary:
	cam.global_position = pos
	cam.look_at(look, Vector3.UP)
	await _wait(12)
	var dts: Array[float] = []
	for i in range(frames):
		var t0 := Time.get_ticks_usec()
		await RenderingServer.frame_post_draw
		var dt_ms := (Time.get_ticks_usec() - t0) / 1000.0
		dts.append(dt_ms)
	dts.sort()
	var sum := 0.0
	for x in dts:
		sum += x
	var avg := sum / dts.size()
	var p95 := dts[mini(dts.size() - 1, int(dts.size() * 0.95))]
	var worst := dts[-1]
	var dc := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var prim := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	print("BENCH %-22s | avg=%5.2fms (%5.1f FPS) | p95=%5.2fms | max=%5.2fms | dc=%3d | tris=%6d" % [
		label, avg, 1000.0 / maxf(0.1, avg), p95, worst, dc, prim
	])
	return {"avg": avg, "p95": p95, "max": worst, "dc": dc, "tris": prim}


func _run() -> void:
	var scene := load("res://world/main.tscn") as PackedScene
	var main := scene.instantiate() as Node3D
	root.add_child(main)
	await _wait(12)
	var ui := main.get("ui") as CanvasLayer
	ui.call("hide_splash")
	main.set("_splash_done", true)
	var wmgr := main.get("weather_mgr") as Node
	var cam_rig := main.get("cam_rig") as Node3D
	cam_rig.set_physics_process(false)
	var cam := cam_rig.get("camera") as Camera3D
	var pacing := main.get("pacing") as Node
	if pacing != null:
		pacing.call("set_playing", true)

	for lvl in [0, 2]:
		var pname := "Low" if lvl == 0 else "High"
		wmgr.call("apply_quality", lvl)
		if pacing != null:
			pacing.call("set_quality", lvl)
		for mood in ["sunny", "monsoon", "night"]:
			wmgr.call("apply_weather", mood)
			await _bench_view("%s/%s/Spawn" % [pname, mood], cam, Vector3(1.6, 1.7, 11.0), Vector3(0.0, 1.0, 0.0), 40)

	print("=== PERF BENCH COMPLETE ===")
	quit(0)
