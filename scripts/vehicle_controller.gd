extends CharacterBody3D
## Arcade driving for every vehicle in scripts/vehicles.gd.

signal vehicle_hit(at: Vector3)
signal stunt_landed(air_time: float, distance: float)

const Vehicles := preload("res://scripts/vehicles.gd")
const Upgrades := preload("res://scripts/vehicle_upgrades.gd")
const COLUMN := Vector3(0.0, 0.6, -0.8)  ## the way a steering wheel faces, from scripts/models/car.py
const REVERSE := 9.0
const EDGE := 0.18  ## metres a wheel can roll up, a little more than a kerb
const HAND_TURN := 0.7  ## radians the steering wheel turns, as far as the shortest arms reach
static var GLOW := {"Beacon_Red": _glow(Color(1.0, 0.16, 0.1)), "Beacon_Blue": _glow(Color(0.2, 0.45, 1.0))}

var vehicle_kind := "motorcycle"
var data: Dictionary
var model: Node3D
var turner_rest: Basis  ## the handlebar or steering wheel when it points straight ahead
var seat_driver: Node3D
var upgrades := Upgrades.new()
var half_size := Vector3.ONE
var has_driver := false
var is_boosting := false
var fuel_left := 0.0
var service_left := 0.0

var throttle_input := 0.0
var steer_input := 0.0
var brake_input := false
var boost_held := false
var patrolled := false  ## an officer drives it, see scripts/patrol.gd

var audio_mgr: Node
var weather_mgr: Node

var _speed := 0.0
var _road_speed := 0.0
var _steer := 0.0
var _air_time := 0.0
var _launch_pos := Vector3.ZERO
var _airborne := false
var _dust: CPUParticles3D
var _front: Array[Node] = []
var _wheels: Array[Node] = []
var _hand_wheel: Node3D
var _hand_basis: Basis
var _ground_ray := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.DOWN, 1)
var _slope := 0.0
var _sink := 0.0
var _settling := 0.5  # seconds until a dropped vehicle has come to rest
var _beacons: Array[Node] = []  # red and blue glass on a police car
var pursuit := false
var _contact_id := 0
var _beat := 0.0


func _enter_tree() -> void:
	preload("res://scripts/road_users.gd").revision += 1


func _exit_tree() -> void:
	preload("res://scripts/road_users.gd").revision += 1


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
	turner_rest = (model.find_child("Socket_Grip_L").get_parent() as Node3D).basis
	add_to_group("grounded")
	set_meta("patch", Vector2(data.box.x * 1.35, data.box.z * 1.2))
	_beacons = model.find_children("Beacon_*", "MeshInstance3D", true, false)
	_flash(0.0)
	_build_dust()


func get_drive_anim() -> String:
	return data.clip


func get_speed_kmh() -> float:
	return _road_speed * 3.6


func set_driver_active(active: bool) -> void:
	has_driver = active
	if not active:
		audio_mgr.stop_vehicle()


func set_rocket_booster(on: bool) -> void:
	upgrades.set_rocket(on, model)


func set_monster_tyres(on: bool) -> void:
	upgrades.set_monster(on, model, data.wheel)


## After it was put somewhere else.
func stand_still() -> void:
	_speed = 0.0
	_road_speed = 0.0
	velocity = Vector3.ZERO
	_settling = 0.5
	reset_physics_interpolation()


func honk() -> void:
	audio_mgr.play_sfx(data.horn, -4.0)


func _physics_process(delta: float) -> void:
	var driven := has_driver or patrolled
	var gas := throttle_input if driven else 0.0
	var turn := steer_input if driven else 0.0
	var brake := driven and brake_input or gas < 0.0 and _speed > 0.3  # the backward pedal stops first, then drives backward
	var fuel := fuel_left > 0
	var service := service_left > 0
	if fuel:
		fuel_left -= delta
	if service:
		service_left -= delta
	is_boosting = upgrades.boost(delta, boost_held and has_driver)
	# Keep cooling, fuel and service clocks running. A parked car only needs
	# to recheck support at 10 Hz. Input, a push or a respawn wakes it now.
	if not driven and not pursuit and not is_boosting and is_on_floor() and _speed == 0.0 and _settling <= 0.0 and absf(_steer) < 0.001 and velocity.length_squared() < 0.000001:
		if (Engine.get_physics_frames() + get_instance_id()) % 6 != 0:
			return
	var wet: bool = weather_mgr.current_mood == "monsoon"
	var grip := 0.72 if wet else 1.0
	var top: float = data.top * (1.18 if upgrades.monster else 1.0)
	if fuel:
		top *= 1.2
	if service:
		grip *= 1.25
	if is_boosting:
		top *= 1.62
		_speed = move_toward(_speed, top, delta * 28.0)
	var forward := -global_basis.z
	var grounded := is_on_floor()
	if grounded:
		if brake:
			_speed = move_toward(_speed, 0.0, delta * float(data.get("brake",26.0)) * grip)
		elif not is_boosting:
			var wanted := gas * (top if gas > 0.0 else REVERSE)
			_speed = move_toward(_speed, wanted, delta * (data.accel * grip if absf(gas) > 0.01 else 8.5))
		if turn != 0.0:
			rotation.y += turn * data.turn * clampf(absf(_speed) / 5.5, 0.0, 1.0) * (1.0 if _speed >= -0.2 else -1.0) * delta
		var up := get_floor_normal()
		var along := (forward - up * forward.dot(up)).normalized()
		velocity.x = lerpf(velocity.x, along.x * _speed, minf(1.0, delta * 9.5 * grip))
		velocity.z = lerpf(velocity.z, along.z * _speed, minf(1.0, delta * 9.5 * grip))
		if along.y > 0.08 and _speed > 4.0:
			velocity.y = maxf(velocity.y, along.y * _speed * 1.05)
		elif along.y > 0.001 and gas > 0.0 and _speed > 0.0 and _road_speed < _speed * 0.25 and not _blocked_at(forward):
			# When the nose stops on a shallow rise, use the slope's tangent
			# for this step. Floor recovery alone can put the nose back on
			# the same edge each frame.
			var rise := -(velocity.x * up.x + velocity.z * up.z) / up.y
			velocity.y = maxf(velocity.y, rise + 0.03)
		_land()
	else:
		if not _airborne:
			_airborne = true
			_launch_pos = global_position
		_air_time += delta
		velocity.y -= 17.5 * delta
	if grounded and driven and velocity.x * velocity.x + velocity.z * velocity.z > 0.04:
		_climb_edge(Vector3(velocity.x, 0.0, velocity.z), delta)
	move_and_slide()
	var traveled := get_real_velocity()
	_road_speed = Vector2(traveled.x, traveled.z).length()
	if grounded and not is_on_floor():
		apply_floor_snap()  # climb the ramp, do not bounce off it. Past its end there is nothing to hold on to
	if has_driver:
		var contact_id := 0
		for i in get_slide_collision_count():
			var hit := get_slide_collision(i)
			var other := hit.get_collider() as CharacterBody3D
			if other != null and other.get("half_size") != null:
				contact_id = other.get_instance_id()
				if contact_id != _contact_id and -forward.dot(hit.get_normal())*_speed > 1.5:
					vehicle_hit.emit(hit.get_position())
				break
		_contact_id = contact_id
	_push_loose_things(forward)
	_move_parts(delta, turn)
	_sit_on_ground(delta)
	_flash(delta if has_driver or pursuit else 0.0)
	_dust.emitting = is_on_floor() and absf(_speed) > 4.5
	if has_driver:
		var skid := is_on_floor() and absf(_speed) > 6.5 and (brake or (wet and absf(turn) > 0.5))
		audio_mgr.drive_vehicle(data, absf(_speed) / top, is_boosting, skid)


## Wheels roll over a kerb or a paving edge, but the box would stop at it.
func _climb_edge(way: Vector3, delta: float) -> void:
	var hit := KinematicCollision3D.new()
	if not test_move(global_transform, way * delta, hit) or hit.get_normal().y > cos(floor_max_angle) or not hit.get_collider() is StaticBody3D:
		return
	var lift := Vector3.UP * EDGE
	var ahead := way * delta + way.normalized() * 0.08
	if test_move(global_transform, lift) or test_move(global_transform.translated(lift), ahead):
		return  # a wall, or something overhead
	if test_move(global_transform.translated(lift + ahead), -lift, hit) and hit.get_normal().y > cos(floor_max_angle):
		global_position.y += EDGE + hit.get_travel().y + 0.004


func _blocked_at(forward: Vector3) -> bool:
	for i in get_slide_collision_count():
		var hit := get_slide_collision(i)
		var normal := hit.get_normal()
		if normal.y < cos(floor_max_angle) and normal.dot(forward) < -0.15:
			return true
	return false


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
	if _speed == 0.0 and turn == 0.0 and _steer == 0.0:
		return
	_steer = lerpf(_steer, turn, minf(1.0, delta * 10.0))
	for part: Node3D in _front:
		part.rotation.y = _steer * data.steer
	if _hand_wheel != null:
		_hand_wheel.basis = Basis(COLUMN, _steer * (.35 if data.clip == "drive_truck" else HAND_TURN)) * _hand_basis
	model.rotation.z = -_steer * data.lean * clampf(absf(_speed) / 14.0, 0.0, 1.0)
	for wheel: Node3D in _wheels:
		wheel.rotate_object_local(Vector3.RIGHT, _speed / (float(wheel.get_meta("radius",data.wheel)) * (Upgrades.GROW if upgrades.monster else 1.0)) * delta)


## Lays the model on what is under its front and rear wheels, so no wheel hangs in the air on a ramp or a step.
func _sit_on_ground(delta: float) -> void:
	if is_on_floor():
		if absf(_speed) > 0.05 or _settling > 0.0:
			_settling -= delta
			var reach: float = half_size.z * 0.68
			var front := _height_at(-reach)
			var rear := _height_at(reach)
			_slope = clampf(atan2(front - rear, reach * 2.0), -0.6, 0.6)
			_sink = clampf((front + rear) / 2.0, -0.6, 0.3)
			set_meta("ground", Plane(global_basis * Vector3(0.0, cos(_slope), sin(_slope)), global_position + Vector3.UP * _sink))
	else:
		_settling = 0.5
		_ground_ray.from = global_position + Vector3.UP * 0.5
		_ground_ray.to = global_position + Vector3.DOWN * 12.0
		var below := get_world_3d().direct_space_state.intersect_ray(_ground_ray)
		if below:
			set_meta("ground", Plane(below.normal, below.position))
		if _air_time > 0.3:  # a jump, not a small drop
			_slope = move_toward(_slope, clampf(velocity.y * 0.03, -0.3, 0.3), delta)
		_sink = move_toward(_sink, 0.0, delta)
	model.rotation.x = lerpf(model.rotation.x, -_slope, minf(1.0, delta * 14.0))
	model.position.y = lerpf(model.position.y, _sink + upgrades.lift, minf(1.0, delta * 14.0))


## Largest distance in metres between a wheel and the ground under it. The app test reads this.
func wheel_gap() -> float:
	var worst := 0.0
	for wheel: Node3D in _wheels:
		var hub := wheel.global_position
		var from := hub + Vector3.UP * 0.4
		var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 3.0, 1))
		if hit:
			worst = maxf(worst, absf(hub.y - float(wheel.get_meta("radius",data.wheel)) * (Upgrades.GROW if upgrades.monster else 1.0) - hit.position.y))
	return worst


func _height_at(z: float) -> float:
	var from := global_position + global_basis * Vector3(0.0, 0.9, z)
	_ground_ray.from = from
	_ground_ray.to = from + Vector3.DOWN * 2.0
	var hit := get_world_3d().direct_space_state.intersect_ray(_ground_ray)
	return hit.position.y - global_position.y if hit else 0.0


## The two halves of the light bar take turns while somebody drives.
func _flash(delta: float) -> void:
	if _beacons.is_empty():
		return
	_beat = fmod(_beat + delta, 0.8)
	for i in 2:
		_beacons[i].material_override = GLOW[_beacons[i].name] if delta > 0 and (_beat < 0.4) == (i == 0) else null


static func _glow(color: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	paint.emission_enabled = true
	paint.emission = color
	return paint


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
