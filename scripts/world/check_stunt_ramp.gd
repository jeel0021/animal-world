extends SceneTree
## Run with --headless --fixed-fps 30 or 60. Optional argument sets the physics tick rate.

const Probe := preload("res://host/app_probe.gd")
const OFFSETS := [-0.34, -0.17, 0.0, 0.17, 0.34]
const HEADINGS := [-2.0, -0.5, 0.0, 1.5]

# This low start and heading caught slice 177 on the old KickRamp.
const STALL_START := Vector3(13.51016, 0.030548, 54.46578)
const STALL_YAW := -1.5088981392788

var _failed := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		Engine.physics_ticks_per_second = int(args[0])
	_run.call_deferred()


func _run() -> void:
	seed(248)
	var game := (load("res://world/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	while game.loading < 1.0:
		await process_frame
	var trial := Probe.TrialSave.new()
	game.add_child(trial)
	game.save_mgr = trial
	game.weather_mgr.apply_weather("sunny")
	var bike: CharacterBody3D = game.vehicles[0]
	await game._teleport_actor(game.Ground.STUNT, PI / 2.0)
	game._on_spawn_vehicle("motorcycle")
	var start := bike.global_position
	for i in Engine.physics_ticks_per_second / 2:
		await physics_frame
	game._on_enter_exit()
	if game.active_vehicle != bike:
		push_error("Could not mount the parked bike")
		quit(1)
		return
	# Keep normal wildlife, traffic, physics and collision active.
	for z: float in OFFSETS:
		for yaw: float in HEADINGS:
			await _ride(bike, start + Vector3(absf(z) * 0.53, 0, z), yaw)
	await _ride(bike, STALL_START, STALL_YAW, 2)
	for barrier: Array in [["wall", 1, 3.0], ["kerb", 1, 0.45], ["vehicle", 4, 1.4], ["person", 2, 1.72]]:
		await _check_blocked(bike, barrier[0], barrier[1], barrier[2])
	for child in game.audio_mgr.get_children():
		if child is AudioStreamPlayer:
			child.stop()
	game.queue_free()
	for i in 8:
		OS.delay_msec(20)
		await process_frame
	print("Kick ramp and blocked speed checks at %d Hz physics, failures %d" % [Engine.physics_ticks_per_second, _failed])
	quit(int(_failed > 0))


func _ride(bike: CharacterBody3D, at: Vector3, yaw: float, settle := -1) -> void:
	bike.throttle_input = 0.0
	bike.global_position = at
	bike.rotation = Vector3(0.0, PI / 2.0 + deg_to_rad(yaw), 0.0)
	bike.stand_still()
	for i in (Engine.physics_ticks_per_second / 3 if settle < 0 else settle):
		await physics_frame
	bike.throttle_input = 1.0
	var reached := false
	var top := 0.0
	for i in int(3.5 * Engine.physics_ticks_per_second):
		await physics_frame
		top = maxf(top, bike.position.y)
		if bike.position.x < 0.4:
			reached = top > 0.9
			break
	if not reached:
		_failed += 1
		print("STALL start=", at, " yaw=", yaw, " position=", bike.position, " actual=", bike.get_real_velocity(), " shown=", bike.get_speed_kmh(), " max_y=", top)
		for i in bike.get_slide_collision_count():
			var hit := bike.get_slide_collision(i)
			var collider := hit.get_collider()
			var shape := hit.get_collider_shape_index()
			var owner: Object = collider.shape_owner_get_owner(collider.shape_find_owner(shape)) if collider is CollisionObject3D else null
			print("  collider=", collider, " owner=", owner, " shape=", shape, " normal=", hit.get_normal(), " at=", hit.get_position())

func _check_blocked(bike: CharacterBody3D, label: String, layer: int, height: float) -> void:
	# Put the obstruction on a shallow approach to exercise the climb rule
	# while the nose is already stopped under throttle.
	var at := Vector3(115, 60.4, 105)  # above everything the city builds
	var hill := StaticBody3D.new()
	hill.position = at - Vector3.UP * 0.86
	hill.rotation.z = -atan(0.06)
	var slope := BoxShape3D.new()
	slope.size = Vector3(12, 2.0, 5.0)
	hill.shape_owner_add_shape(hill.create_shape_owner(hill), slope)
	root.add_child(hill)
	var barrier := StaticBody3D.new()
	barrier.collision_layer = layer
	barrier.position = at + Vector3(-2.2, 0.24 + height * 0.5, 0)
	var box := BoxShape3D.new()
	box.size = Vector3(0.4, height, 4.0)
	barrier.shape_owner_add_shape(barrier.create_shape_owner(barrier), box)
	root.add_child(barrier)
	var mask := bike.collision_mask
	bike.collision_mask |= layer
	bike.throttle_input = 0.0
	bike.global_position = at + Vector3.UP * 0.5
	bike.rotation.y = PI / 2.0
	bike.stand_still()
	for i in Engine.physics_ticks_per_second:
		await physics_frame
	bike.throttle_input = 1.0
	for i in Engine.physics_ticks_per_second * 3:
		await physics_frame
	if not bike.is_on_wall() or bike.get_speed_kmh() > 0.2 or bike.position.y > at.y + 0.3:
		_failed += 1
		print("Blocked-speed check failed for ", label, ": %.1f km/h, wall=%s, y=%.3f" % [bike.get_speed_kmh(), bike.is_on_wall(), bike.position.y])
	bike.collision_mask = mask
	barrier.queue_free()
	hill.queue_free()
