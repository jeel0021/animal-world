extends SceneTree
## Repeat the same seeded starts at 60 physics ticks with each render rate.
## Each lane uses the production collision and vehicle controller.

const Park := preload("res://world/stunt_park.gd")
const Vehicle := preload("res://scripts/vehicle_controller.gd")
const TYPES := ["motorcycle", "auto_rickshaw", "hatchback", "scooter", "truck"]
const RAMPS := ["KickRamp", "LongRamp", "LandingRamp", "QuarterPipe", "BankTurn"]
const GRADES := [0.015, 0.035, 0.055, 0.075, 0.13]
const REPEATS := 100

class Quiet extends Node:
	var current_mood := "sunny"
	var engines := self
	func drive(_data: Dictionary, _effort: float, _boost: bool, _skid: bool, _gas: float, _delta: float) -> void:
		pass
	func play(_name: String, _at := Vector3.INF, _softer := 0.0) -> void:
		pass

class Lane:
	var vehicle: CharacterBody3D
	var foot: Vector3
	var direction: float
	var passed := false
	var test_rise := false

var _lanes: Array[Lane] = []
var _fixtures := Node3D.new()
var _quiet := Quiet.new()
var _fails := 0


func _initialize() -> void:
	Engine.physics_ticks_per_second = 60
	_run.call_deferred()


func _run() -> void:
	seed(248)
	root.add_child(_fixtures)
	root.add_child(_quiet)
	var source := (load(Park.SET + ".glb") as PackedScene).instantiate()
	var park := Park.new()
	for kind: String in TYPES:
		var vehicle_group := Node3D.new()
		_fixtures.add_child(vehicle_group)
		for i in RAMPS.size() + GRADES.size():
			_lanes.append(_lane(i, kind, park, source, vehicle_group))
		var failed_before := _fails
		for j in REPEATS:
			await _trial(j)
		print(kind, " ", REPEATS * _lanes.size() - _fails + failed_before, "/", REPEATS * _lanes.size())
		vehicle_group.queue_free()
		_lanes.clear()
		await process_frame
	source.free()
	quit(int(_fails > 0))


func _lane(i: int, kind: String, park: RefCounted, source: Node, group: Node3D) -> Lane:
	var lane := Lane.new()
	var at := Vector3(i * 45.0, 0.0, 0.0)
	var ground := StaticBody3D.new()
	group.add_child(ground)
	park._body = ground
	park._place = Transform3D(Basis.IDENTITY, at)
	lane.direction = -1.0
	if i < RAMPS.size():
		var label: String = RAMPS[i]
		var part := source.find_child(label, true, false) as MeshInstance3D
		park._solid(label, part.mesh)
		var bounds := part.mesh.get_aabb()
		lane.test_rise = label == "QuarterPipe"
		lane.foot = at + Vector3(0, 0, bounds.end.z)
		if label == "LandingRamp":
			lane.foot.z = bounds.position.z
			lane.direction = 1.0
		elif label == "BankTurn":
			lane.foot.x += 3.5
		park._box(Vector3.DOWN, Vector3(30, 2, 55))
	else:
		var incline := Basis(Vector3.RIGHT, atan(GRADES[i - RAMPS.size()]))
		park._place = Transform3D(incline, at)
		park._box(Vector3.DOWN, Vector3(12, 2, 50))
		lane.foot = at
	lane.vehicle = Vehicle.new()
	lane.vehicle.vehicle_kind = kind
	lane.vehicle.weather_mgr = _quiet
	lane.vehicle.audio_mgr = _quiet
	group.add_child(lane.vehicle)
	lane.vehicle.has_driver = true
	return lane


func _trial(index: int) -> void:
	for lane: Lane in _lanes:
		var vehicle := lane.vehicle
		var approach: float = vehicle.half_size.z + randf_range(2.7, 8.0)
		vehicle.position = lane.foot + Vector3(randf_range(-0.38, 0.38), 0.42, -lane.direction * approach)
		vehicle.rotation = Vector3(0, (PI if lane.direction > 0 else 0.0) + deg_to_rad(randf_range(-2.3, 2.3)), 0)
		vehicle.stand_still()
		vehicle.throttle_input = 0.0
		lane.passed = false
	for tick in 23 + index % 8:
		await physics_frame
	for lane: Lane in _lanes:
		lane.vehicle.throttle_input = 1.0
	for tick in 165:
		await physics_frame
		for lane: Lane in _lanes:
			if lane.passed:
				continue
			var vehicle := lane.vehicle
			if (vehicle.position.z - lane.foot.z) * lane.direction > 0.65 or (lane.test_rise and vehicle.position.y > 0.35):
				lane.passed = true
				vehicle.throttle_input = 0.0
		if _lanes.all(func(lane: Lane) -> bool: return lane.passed):
			return
	for i in _lanes.size():
		var lane := _lanes[i]
		if not lane.passed:
			_fails += 1
			var vehicle := lane.vehicle
			print("STALL ", vehicle.vehicle_kind, " lane=", i, " trial=", index, " position=", vehicle.position, " speed=", vehicle.get_speed_kmh())
			for j in vehicle.get_slide_collision_count():
				var hit := vehicle.get_slide_collision(j)
				print("  collider=", hit.get_collider(), " shape=", hit.get_collider_shape_index(), " normal=", hit.get_normal())
