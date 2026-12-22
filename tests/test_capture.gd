extends SceneTree
## Screenshots for visual review, saved to tmp/.
## Run: godot --rendering-method gl_compatibility --fixed-fps 60 -s tests/test_capture.gd


func _init() -> void:
	call_deferred("_run")


func _wait(frames: int) -> void:
	for i in frames:
		await process_frame


func _shot(file: String) -> void:
	await _wait(8)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://tmp/" + file))
	print("SHOT %s | draw calls %d | tris %d" % [file, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])


func _view(main: Node, from: Vector3, to: Vector3) -> void:
	main.cam_rig.camera.look_at_from_position(from, to)


func _run() -> void:
	var main := (load("res://world/main.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(main)
	await _wait(60)
	main.cam_rig.set_physics_process(false)
	main.weather_mgr.apply_quality(1)
	main.weather_mgr.apply_weather("sunny")
	var at: Vector3 = main.player.global_position

	_view(main, at + Vector3(1.6, 1.6, -3.4), at + Vector3(0.0, 0.95, 0.0))
	await _shot("game_hero.png")
	main.player.set_character("Tigress")
	main.player.rotation.y = PI
	await _shot("game_hero_back.png")
	main.player.set_character("Tiger")
	main._on_enter_exit()
	var ride: Vector3 = main.active_vehicle.global_position
	_view(main, ride + Vector3(-2.8, 1.7, -3.2), ride + Vector3(0.0, 0.8, 0.0))
	await _shot("game_ride.png")
	main._on_enter_exit()
	main.weather_mgr.apply_weather("night")
	_view(main, Vector3(-9.0, 3.5, 16.0), Vector3(0.0, 1.0, 0.0))
	await _shot("game_night.png")
	main.weather_mgr.apply_weather("sunny")
	var layer := CanvasLayer.new()
	main.add_child(layer)
	main.commands.build_turntable(layer)
	main.commands.preview_hero("Tigress")
	await _shot("game_turntable.png")
	quit(0)
