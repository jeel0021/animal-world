extends SceneTree
## Mac M2 gl_compatibility 1280x720 screenshot capture for visual review.
## Run: godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/test_capture.gd

func _init() -> void:
	call_deferred("_run")


func _wait_frames(n: int) -> void:
	for i in range(n):
		await process_frame


func _shot(fname: String) -> void:
	await _wait_frames(8)
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	var out := ProjectSettings.globalize_path("res://build/" + fname)
	img.save_png(out)
	var dc := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var prim := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	print("SHOT %s | dc=%d | tris=%d" % [fname, dc, prim])


func _run() -> void:
	var scene := load("res://world/main.tscn") as PackedScene
	var main := scene.instantiate() as Node3D
	root.add_child(main)
	await _wait_frames(10)

	var ui := main.get("ui") as CanvasLayer
	var wmgr := main.get("weather_mgr") as Node
	var cam_rig := main.get("cam_rig") as Node3D
	var cam: Camera3D = cam_rig.get("camera") as Camera3D
	var vehs: Array = main.get("vehicles")

	# 1. Splash screen
	await _shot("jc_splash.png")
	ui.call("hide_splash")
	main.set("_splash_done", true)

	# Switch to Medium for shadow comparison shots, then capture Low too.
	wmgr.call("apply_quality", 0)
	wmgr.call("apply_weather", "sunny")

	# 2. Sunny Garage + Tiger + Bike + Auto (Low)
	cam_rig.set_physics_process(false)
	cam.global_position = Vector3(-78.0, 4.2, 114.0)
	cam.look_at(Vector3(-68.0, 1.5, 99.0), Vector3.UP)
	await _shot("jc_garage_sunny_low.png")

	# 3. Monsoon wet road + rain + Auto with Rocket Booster + Monster Tyres
	wmgr.call("apply_quality", 1)
	wmgr.call("apply_weather", "monsoon")
	vehs[1].call("set_rocket_booster", true)
	vehs[1].call("set_monster_tyres", true)
	cam.global_position = Vector3(-58.0, 2.0, 116.5)
	cam.look_at(Vector3(-63.0, 1.0, 111.2), Vector3.UP)
	await _wait_frames(12)
	await _shot("jc_monsoon_monster_auto.png")

	# 4. Night streetlamps & glowing headlights
	wmgr.call("apply_weather", "night")
	cam.global_position = Vector3(-79.0, 4.5, 117.0)
	cam.look_at(Vector3(-67.0, 1.5, 102.0), Vector3.UP)
	await _wait_frames(12)
	await _shot("jc_garage_night.png")

	# 5. Stunt Road (MegaRamp + StartBanner + DirtJump)
	wmgr.call("apply_weather", "sunny")
	cam.global_position = Vector3(119.0, 5.2, 78.0)
	cam.look_at(Vector3(110.0, 1.6, 44.0), Vector3.UP)
	await _wait_frames(12)
	await _shot("jc_stunt_ramp.png")

	# 6. Market & Chai Tapri social hub (facing shop fronts & kiosk!)
	cam.global_position = Vector3(31.0, 3.0, -64.5)
	cam.look_at(Vector3(52.0, 1.8, -86.0), Vector3.UP)
	await _wait_frames(10)
	await _shot("jc_market_chai.png")

	# 7. Phone UI + Central Banyan Square aerial
	cam.global_position = Vector3(-42.0, 30.0, 52.0)
	cam.look_at(Vector3(0.0, 1.5, 0.0), Vector3.UP)
	ui.get("phone_panel").visible = true
	await _shot("jc_phone_aerial.png")

	# 8. Live 3D Character Creator
	ui.get("phone_panel").visible = false
	ui.get("creator_panel").visible = true
	ui.call("_refresh_preview")
	await _wait_frames(15)
	await _shot("jc_char_creator.png")

	print("=== CAPTURE COMPLETE ===")
	quit(0)
