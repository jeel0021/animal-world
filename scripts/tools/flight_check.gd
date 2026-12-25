extends SceneTree
## godot --headless --fixed-fps 60 --script scripts/tools/flight_check.gd
## Exercise the player capsule against a flat runway and roof without a world scene.

const Island := preload("res://world/island.gd")
const Rig := preload("res://scripts/camera_rig.gd")

class Bird extends "res://scripts/player_controller.gd":
	func set_character(hero: String) -> void:
		gifts = Abilities.of(hero)
		char_instance = Skeleton3D.new()
		visual_root.add_child(char_instance)
		var mesh := MeshInstance3D.new()
		mesh.mesh = ArrayMesh.new()
		char_instance.add_child(mesh)
		anim_player = AnimationPlayer.new()
		var clips := AnimationLibrary.new()
		var flight_clips := load("res://assets/heroes/motion/BirdMotion_Male.res") as AnimationLibrary
		for name_ in flight_clips.get_animation_list():
			var pose := Animation.new()
			pose.length = flight_clips.get_animation(name_).length
			pose.loop_mode = flight_clips.get_animation(name_).loop_mode
			clips.add_animation(name_, pose)
		for clip in ["idle", "run", "sprint", "walk", "leap_air", "jump_air"]:
			clips.add_animation(clip, Animation.new())
		anim_player.add_animation_library("", clips)
		add_child(anim_player)
		upper = UpperBody.new()
		char_instance.add_child(upper)
		flight.bind_body(self)
		swim.body = self

	func _footsteps(_dt: float) -> void:
		pass

var bird := Bird.new()
var rig := Rig.new()
var failures := 0


func _initialize() -> void:
	call_deferred("_run")


func _check(ok: bool, label: String, result: Variant) -> void:
	print("PASS " if ok else "FAIL ", label, " ", result)
	if not ok:
		failures += 1


func _wait(ticks: int) -> void:
	for i in ticks:
		await physics_frame


func _box(at: Vector3, size: Vector3) -> void:
	var obstacle := StaticBody3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	obstacle.position = at
	obstacle.shape_owner_add_shape(obstacle.create_shape_owner(obstacle), shape)
	root.add_child(obstacle)


func _run() -> void:
	Island.wide = 501
	Island.deep = 501
	Island.origin = Vector2(-1250, -1250)
	Island.step = 5
	Island.heights.resize(501 * 501)
	Island.kinds_of_ground.resize(501 * 501)
	_box(Vector3.DOWN, Vector3(2500, 2, 2500))
	root.add_child(rig)
	bird.current_char = "Peahen"
	bird.camera_ref = rig.camera
	root.add_child(bird)
	bird.gifts = bird.Abilities.of("Eagle")
	rig.rider = bird
	rig.set_target(bird, 4.8, 1.45, false)
	await _wait(6)
	bird.trigger_special()
	bird.jump_held = true
	await _wait(12)
	_check(bird.is_on_floor() and bird._current_anim == "fly_takeoff", "toe-off waits six frames", bird.position.y)
	await _wait(348)
	bird.jump_held = false
	_check(bird.position.y > 38, "climb in 6 s", bird.position.y)
	bird.move_input = Vector2.UP
	await _wait(180)
	var altitude := bird.position.y
	await _wait(1200)
	_check(absf(bird.velocity.length() - 32.4) < 0.1, "cruise m/s", bird.velocity.length())
	_check(absf(bird.position.y - altitude) < 0.1, "20 s height change", bird.position.y - altitude)
	bird.move_input = Vector2.RIGHT
	var start := bird.position
	var yaw := bird.rotation.y
	await _wait(60)
	var radius := start.distance_to(bird.position) / (2.0 * sin(absf(bird.rotation.y - yaw) / 2.0))
	_check(radius > 20.0 and radius < 46.0, "turn radius m", radius)
	_check(absf(rig.rotation.z) <= deg_to_rad(8.01), "camera roll degrees", rad_to_deg(rig.rotation.z))
	bird.move_input = Vector2.UP
	bird.sprint_held = true
	await _wait(180)
	_check(absf(bird.velocity.length() - 39.6) < 0.1, "sprint m/s", bird.velocity.length())
	bird.jump_held = true
	await _wait(1200)
	_check(bird.position.y > 149.9 and bird.position.y <= 150.01, "ceiling", bird.position.y)
	bird.jump_held = false
	rig.look(Vector2(0, 200))
	await _wait(180)
	_check(bird.velocity.length() > 43.0 and bird.velocity.length() < 46.01, "dive m/s", bird.velocity.length())
	var impact := 0.0
	for i in 600:
		impact = bird.velocity.y
		await physics_frame
		if not bird.flight.active:
			break
	_check(bird._current_anim == "fly_land" and absf(bird.anim_player.current_animation_position * 24 - 11) < 1, "touchdown frame", bird.anim_player.current_animation_position * 24)
	_check(bird.is_on_floor() and absf(impact) < 1.5, "touchdown m/s", impact)
	_check(bird._walk.length() > 5, "runout m/s", bird._walk.length())
	bird.move_input = Vector2.ZERO
	bird.sprint_held = false
	rig.reset_behind_target()
	await _wait(60)
	bird.flight.strength = 1
	bird.trigger_special()
	await _wait(3600)
	_check(bird.flight.active and bird.flight.strength > 0.15 and bird.velocity.length() < 0.1, "hover after 60 s", bird.flight.strength)
	bird.flight.strength = 0
	bird.position.y = 30
	await _wait(120)
	_check(bird.flight.active and bird.velocity.y >= -1.6 and bird.velocity.length() > 10 and bird.flight.strength > 0, "exhausted glide", bird.velocity)
	_box(Vector3(bird.position.x, 4, bird.position.z), Vector3(100, 8, 100))
	bird.trigger_special()
	await _wait(240)
	_check(bird.is_on_floor() and absf(bird.position.y - 8) < 0.01, "roof landing", bird.position.y)
	bird.position = Vector3(0, 6, 0)
	bird.velocity = Vector3.DOWN * 7.0
	bird.rotation.y = 0
	bird.flight.strength = 1
	rig.reset_behind_target()
	await _wait(10)
	bird.trigger_jump()
	await _wait(60)
	_check(bird.flight.active and bird.position.y > 1, "recover from fall", bird.position.y)
	bird.position = Vector3(0, 7, 0)
	var air := preload("res://world/overhead.gd").new()
	air.wires(PackedVector3Array([Vector3(-10, 7.8, -8), Vector3(10, 7.8, -8)]))
	root.add_child(air)
	bird.move_input = Vector2.UP
	await _wait(120)
	_check(bird.position.z > -8 and bird.position.z < -7, "wire stops capsule", bird.position)
	bird.position = Vector3(0, 50, -1150)
	bird.sprint_held = true
	await _wait(270)
	_check(bird.position.z > -1250 and bird.velocity.z > 0, "turn back from boundary", bird.position)
	bird.move_input = Vector2.UP
	bird.sprint_held = false
	bird.gifts = bird.Abilities.of("Peacock")
	bird.position = Vector3(200, 60, 200)
	await _wait(180)
	_check(absf(bird.velocity.length() - 15.0 * lerpf(1.0, 1.8, bird.flight.pace)) < 0.7, "Peacock cruise m/s", bird.velocity.length())
	bird.reactions.struck.emit(Vector3.ZERO)
	_check(not bird.flight.active and bird.collision_mask == 7, "hit restores walking mask", bird.collision_mask)
	quit(1 if failures else 0)
