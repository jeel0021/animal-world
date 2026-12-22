extends SceneTree
## Headless check of heroes, vehicles, ground, weather and mounting. Exit code 1 on any failure.
## Run: godot --headless -s tests/test_smoke.gd

const Heroes := preload("res://scripts/heroes.gd")

var failures := 0


func _check(ok: bool, message: String) -> void:
	print("PASS: " if ok else "FAIL: ", message)
	if not ok:
		failures += 1


func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var main := (load("res://world/main.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(main)
	await process_frame
	await physics_frame
	var player: CharacterBody3D = main.player

	for hero in Heroes.HEROES:
		player.set_character(hero)
		await process_frame
		var skeleton := player.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var mesh := player.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
		var motion: AnimationPlayer = player.anim_player
		_check(skeleton.get_bone_count() == 77, "%s has 77 bones" % hero)
		_check(motion.get_animation_list().size() == 16, "%s has 16 clips" % hero)
		_check(mesh.mesh.get_surface_count() == 1 and mesh.get_active_material(0).albedo_texture != null, "%s is one textured surface" % hero)
		var broken := 0
		for clip in motion.get_animation_list():
			var animation := motion.get_animation(clip)
			for track in animation.get_track_count():
				var path := animation.track_get_path(track)
				var target := player.char_instance.get_node_or_null(NodePath(path.get_concatenated_names())) as Skeleton3D
				if target == null or target.find_bone(path.get_concatenated_subnames()) < 0:
					broken += 1
		_check(broken == 0, "%s clip tracks all find their bone" % hero)

	for vehicle in main.vehicles:
		var kind: String = vehicle.vehicle_kind
		_check(vehicle.seat_driver != null and vehicle.socket_rear != null and vehicle.steering_node != null, "%s sockets" % kind)
		vehicle.set_rocket_booster(true)
		vehicle.set_monster_tyres(true)
		_check(vehicle.booster_node != null and vehicle.monster_spin_nodes.size() == (2 if kind == "motorcycle" else 3), "%s parts attach" % kind)
		vehicle.set_monster_tyres(false)

	for i in 60:
		await physics_frame
	_check(player.is_on_floor() and absf(player.global_position.y) < 0.05, "Player stands on the ground")
	player.move_input = Vector2(0.0, -1.0)
	for i in 60:
		await physics_frame
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	_check(absf(speed - player.RUN_SPEED) < 0.1 and player.anim_player.current_animation == "run", "Player runs at %.1f m/s" % speed)
	player.move_input = Vector2.ZERO

	var layer := CanvasLayer.new()
	main.add_child(layer)
	main.commands.build_turntable(layer)
	main.commands.preview_hero("Tigress")
	main.commands.character_selected.emit("Tigress")
	_check(player.current_char == "Tigress", "App command changes hero")
	layer.queue_free()

	for mood in ["monsoon", "night", "sunny"]:
		main.weather_mgr.apply_weather(mood)
		_check(main.weather_mgr.current_mood == mood, "Weather %s" % mood)
	for level in [2, 1, 0]:
		main.weather_mgr.apply_quality(level)
		_check(main.weather_mgr.current_quality == level, "Quality %d" % level)

	player.global_position = main.vehicles[0].global_position + Vector3(2.0, 0.2, 0.0)
	main._on_enter_exit()
	await physics_frame
	_check(main.active_vehicle != null and player.anim_player.current_animation.begins_with("drive"), "Mounts a vehicle")
	main._on_enter_exit()
	await physics_frame
	_check(main.active_vehicle == null, "Dismounts")

	_check(main.find_children("*", "BaseButton", true, false).is_empty() and main.find_children("*", "Label", true, false).is_empty(), "No interface is drawn by Godot")

	print("=== SMOKE TEST: %s ===" % ("ALL PASS" if failures == 0 else "%d FAILURES" % failures))
	main.queue_free()
	await process_frame
	quit(mini(failures, 1))
