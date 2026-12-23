extends CharacterBody3D
## Arcade driving for every vehicle in scripts/vehicles.gd.

signal stunt_landed(air_time: float, distance: float)

const Vehicles := preload("res://scripts/vehicles.gd")
const Upgrades := preload("res://scripts/vehicle_upgrades.gd")
const COLUMN := Vector3(0.0, 0.6, -0.8)  ## the way a steering wheel faces, from scripts/models/car.py
const REVERSE := 9.0
const STEER := 0.45  ## radians the front wheels turn
const EDGE := 144.0  ## the test ground is 300 m wide

var vehicle_kind := "motorcycle"
var data: Dictionary
var model: Node3D
var seat_driver: Node3D
var upgrades := Upgrades.new()
var half_size := Vector3.ONE
var has_driver := false
var is_boosting := false

var throttle_input := 0.0
var steer_input := 0.0
var boost_held := false

var audio_mgr: Node
var weather_mgr: Node

var _speed := 0.0
var _steer := 0.0
var _air_time := 0.0
var _launch_pos := Vector3.ZERO
var _airborne := false
var _dust: CPUParticles3D
var _front: Array[Node] = []
var _wheels: Array[Node] = []
var _hand_wheel: Node3D
var _hand_basis: Basis


func _ready() -> void:
	data = Vehicles.VEHICLES[vehicle_kind]
	collision_layer = 4
	collision_mask = 1 | 4 | 8
	floor_snap_length = 0.45
	floor_max_angle = deg_to_rad(42.0)
	half_size = data.box / 2.0
	var box := BoxShape3D.new()
	box.size = data.box
	var col := CollisionShape3D.new()
	col.shape = box
	col.position.y = half_size.y + 0.05
	add_child(col)

	model = Vehicles.create(vehicle_kind)
	add_child(model)
	add_child(upgrades)
	seat_driver = model.find_child("Socket_Seat_Driver")
	for part in ["Steering", "Steering_L", "Steering_R", "Handlebar"]:
		var node := model.find_child(part)
		if node != null:
			_front.append(node)
	_wheels = model.find_children("Spin_*", "Node3D", true, false)
	_hand_wheel = model.find_child("Wheel_Turn")
	if _hand_wheel != null:
		_hand_basis = _hand_wheel.basis
	_build_dust()


func get_drive_anim() -> String:
	return data.clip


func get_speed_kmh() -> float:
	return absf(_speed) * 3.6


func set_driver_active(active: bool) -> void:
	has_driver = active
	if not active:
		audio_mgr.stop_vehicle()


func set_rocket_booster(on: bool) -> void:
	upgrades.set_rocket(on, model)


func set_monster_tyres(on: bool) -> void:
	upgrades.set_monster(on, model, data.wheel)


func honk() -> void:
	audio_mgr.play_sfx(data.horn, -4.0)


func _physics_process(delta: float) -> void:
	var gas := throttle_input if has_driver else 0.0
	var turn := steer_input if has_driver else 0.0
	var brake := gas < 0.0 and _speed > 0.3  # the backward pedal stops first, then drives backward
	var wet: bool = weather_mgr.current_mood == "monsoon"
	var grip := 0.72 if wet else 1.0
	var top: float = data.top * (1.18 if upgrades.monster else 1.0)
	is_boosting = upgrades.boost(delta, boost_held and has_driver)
	if is_boosting:
		top *= 1.62
		_speed = move_toward(_speed, top, delta * 28.0)

	var forward := -global_basis.z
	if is_on_floor():
		if brake:
			_speed = move_toward(_speed, 0.0, delta * 26.0 * grip)
		elif not is_boosting:
			var wanted := gas * (top if gas > 0.0 else REVERSE)
			_speed = move_toward(_speed, wanted, delta * (data.accel * grip if absf(gas) > 0.01 else 8.5))
		rotation.y += turn * data.turn * clampf(absf(_speed) / 5.5, 0.0, 1.0) * (1.0 if _speed >= -0.2 else -1.0) * delta
		var up := get_floor_normal()
		var along := (forward - up * forward.dot(up)).normalized()
		velocity.x = lerpf(velocity.x, along.x * _speed, minf(1.0, delta * 9.5 * grip))
		velocity.z = lerpf(velocity.z, along.z * _speed, minf(1.0, delta * 9.5 * grip))
		if along.y > 0.08 and _speed > 4.0:
			velocity.y = maxf(velocity.y, along.y * _speed * 1.05)
		_land()
	else:
		if not _airborne:
			_airborne = true
			_launch_pos = global_position
		_air_time += delta
		velocity.y -= 17.5 * delta
	move_and_slide()
	global_position.x = clampf(global_position.x, -EDGE, EDGE)
	global_position.z = clampf(global_position.z, -EDGE, EDGE)
	_push_loose_things(forward)
	_move_parts(delta, turn)
	_dust.emitting = is_on_floor() and absf(_speed) > 4.5
	if has_driver:
		var skid := is_on_floor() and absf(_speed) > 6.5 and (brake or (wet and absf(turn) > 0.5))
		audio_mgr.drive_vehicle(data, absf(_speed) / top, is_boosting, skid)


func _land() -> void:
	if _airborne and _air_time > 0.45:
		var gap := global_position - _launch_pos
		stunt_landed.emit(_air_time, Vector2(gap.x, gap.z).length())
		audio_mgr.play_sfx("stunt", -5.0)
	_airborne = false
	_air_time = 0.0


func _push_loose_things(forward: Vector3) -> void:
	if absf(_speed) < 4.5:
		return
	for i in get_slide_collision_count():
		var thing := get_slide_collision(i).get_collider() as RigidBody3D
		if thing != null:
			thing.apply_central_impulse(forward * absf(_speed) * 2.2 + Vector3.UP * 4.5)
			audio_mgr.play_sfx("crate", -7.0, randf_range(0.88, 1.15))


func _move_parts(delta: float, turn: float) -> void:
	_steer = lerpf(_steer, turn, minf(1.0, delta * 10.0))
	for part: Node3D in _front:
		part.rotation.y = _steer * STEER
	if _hand_wheel != null:
		_hand_wheel.basis = Basis(COLUMN, _steer * 1.2) * _hand_basis
	model.rotation.z = -_steer * data.lean * clampf(absf(_speed) / 14.0, 0.0, 1.0)
	for wheel: Node3D in _wheels:
		wheel.rotate_object_local(Vector3.RIGHT, _speed / (data.wheel * (Upgrades.GROW if upgrades.monster else 1.0)) * delta)


func _build_dust() -> void:
	_dust = CPUParticles3D.new()
	_dust.emitting = false
	_dust.amount = 20
	_dust.lifetime = 0.45
	_dust.position = Vector3(0.0, 0.12, half_size.z - 0.2)
	_dust.direction = Vector3(0.0, 0.45, 1.0)
	_dust.spread = 28.0
	_dust.gravity = Vector3(0.0, -3.5, 0.0)
	_dust.initial_velocity_min = 1.2
	_dust.initial_velocity_max = 3.2
	var puff := SphereMesh.new()
	puff.radius = 0.12
	puff.height = 0.24
	puff.radial_segments = 6
	puff.rings = 3
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0.76, 0.68, 0.54, 0.36)
	puff.material = mat
	_dust.mesh = puff
	add_child(_dust)
