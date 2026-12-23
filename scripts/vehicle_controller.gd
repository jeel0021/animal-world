extends CharacterBody3D
## Arcade vehicle controller for Motorcycle & Auto-rickshaw with Jugaad attachments.
## Uses measured Batch 4 glTF sockets, offsets, steering pivots and wheel spin.

signal stunt_landed(air_time: float, distance: float)

const BIKE_SCENE := "res://assets/baked_vehicles/veh_motorcycle.tscn"
const AUTO_SCENE := "res://assets/baked_vehicles/veh_auto_rickshaw.tscn"
const BOOSTER_SCENE := "res://assets/baked_vehicles/jugaad_rocket_booster.tscn"
const MONSTER_SCENE := "res://assets/baked_vehicles/jugaad_monster_tyres.tscn"

@export var vehicle_kind: String = "motorcycle"

var model_root: Node3D
var seat_driver: Node3D
var socket_rear: Node3D
var steering_node: Node3D
var kickstand_node: Node3D
var spin_nodes: Array[Node3D] = []
var monster_spin_nodes: Array[Node3D] = []

var booster_node: Node3D
var flame_l: CPUParticles3D
var flame_r: CPUParticles3D
var dust_particles: CPUParticles3D

var half_size := Vector3.ONE
var has_driver := false
var rocket_enabled := false
var monster_enabled := false
var boost_heat := 0.0
var boost_overheated := false
var is_boosting := false

var throttle_input := 0.0
var steer_input := 0.0
var brake_input := false
var boost_held := false

var audio_mgr: Node
var weather_mgr: Node
var camera_ref: Camera3D

var _speed := 0.0
var _steer_angle := 0.0
var _wheel_radius := 0.325
var _max_speed := 24.0
var _accel := 14.0
var _turn_rate := 1.85
var _air_time := 0.0
var _launch_pos := Vector3.ZERO
var _was_airborne := false
var _lod_level := 0
var _lod0_nodes: Array[Node3D] = []
var _lod1_nodes: Array[Node3D] = []
var _stock_wheel_nodes: Array[Node3D] = []
var _monster_nodes: Array[Node3D] = []
var _drag_spacers: Array[Node3D] = []
var _monster_only_nodes: Array[Node3D] = []
var _stock_only_nodes: Array[Node3D] = []


func _ready() -> void:
	collision_layer = 4
	collision_mask = 1 | 4 | 8
	floor_snap_length = 0.45
	floor_max_angle = deg_to_rad(42.0)

	var col := CollisionShape3D.new()
	var box := BoxShape3D.new()
	if vehicle_kind == "motorcycle":
		box.size = Vector3(0.75, 1.15, 1.95)
		col.position = Vector3(0.0, 0.62, 0.0)
		_wheel_radius = 0.325
		_max_speed = 26.0
		_accel = 15.5
		_turn_rate = 2.05
	else:
		box.size = Vector3(1.28, 1.90, 2.55)
		col.position = Vector3(0.0, 0.98, 0.0)
		_wheel_radius = 0.255
		_max_speed = 21.0
		_accel = 12.0
		_turn_rate = 1.68
	half_size = box.size / 2.0
	col.shape = box
	add_child(col)

	var scene_path := BIKE_SCENE if vehicle_kind == "motorcycle" else AUTO_SCENE
	var packed := load(scene_path) as PackedScene
	model_root = packed.instantiate() as Node3D
	model_root.name = "ModelRoot"
	# Batch 4 glTF vehicles face +Z; controller faces -Z.
	model_root.rotation.y = PI
	add_child(model_root)

	_collect_nodes(model_root)
	seat_driver = _find_node(model_root, "Socket_Seat_Driver") as Node3D
	socket_rear = _find_node(model_root, "Socket_Rear") as Node3D
	steering_node = _find_node(model_root, "Steering") as Node3D
	kickstand_node = _find_node(model_root, "KickstandPivot") as Node3D

	for sn in ["Spin_F", "Spin_R", "Spin_RL", "Spin_RR"]:
		var n := _find_node(model_root, sn) as Node3D
		if n != null:
			spin_nodes.append(n)
	for ds in ["DragSpacer_RL", "DragSpacer_RR"]:
		var n := _find_node(model_root, ds) as Node3D
		if n != null:
			_drag_spacers.append(n)
			n.visible = false
	for mn in ["FrontFork_Monster_LOD0", "FrontFork_Monster_LOD1", "FrontGuard_Monster_LOD0", "FrontGuard_Monster_LOD1"]:
		var n := _find_node(model_root, mn) as Node3D
		if n != null:
			_monster_only_nodes.append(n)
			n.visible = false
	for stn in ["Fork_LOD0", "Fork_LOD1", "FrontGuard_LOD0", "FrontGuard_LOD1"]:
		var n := _find_node(model_root, stn) as Node3D
		if n != null:
			_stock_only_nodes.append(n)

	_build_dust_vfx()
	_set_lod(0)
	set_rocket_booster(rocket_enabled)
	set_monster_tyres(monster_enabled)


func _collect_nodes(node: Node) -> void:
	if node is Node3D:
		var n3 := node as Node3D
		var nm := String(n3.name)
		if nm.ends_with("_LOD0"):
			_lod0_nodes.append(n3)
		elif nm.ends_with("_LOD1"):
			_lod1_nodes.append(n3)
		if nm.begins_with("Wheel_") or nm.begins_with("Spindle_"):
			_stock_wheel_nodes.append(n3)
	for c in node.get_children():
		_collect_nodes(c)


func _find_node(root: Node, target_name: String) -> Node:
	if root.name == target_name:
		return root
	for c in root.get_children():
		var f := _find_node(c, target_name)
		if f != null:
			return f
	return null


func _set_lod(level: int) -> void:
	_lod_level = level
	for n in _lod0_nodes:
		n.visible = (level == 0) and _visible_for_mode(n)
	for n in _lod1_nodes:
		n.visible = (level == 1) and _visible_for_mode(n)


func _visible_for_mode(n: Node3D) -> bool:
	if n in _monster_only_nodes:
		return monster_enabled and vehicle_kind == "auto_rickshaw"
	if n in _stock_only_nodes:
		return not (monster_enabled and vehicle_kind == "auto_rickshaw")
	if monster_enabled and _is_replaced_wheel(n):
		return false
	return true


func _is_replaced_wheel(n: Node3D) -> bool:
	var nm := String(n.name)
	return nm.begins_with("Wheel_") or nm.begins_with("Spindle_")


func get_drive_anim() -> String:
	return "drive_bike" if vehicle_kind == "motorcycle" else "drive_auto"


func get_speed_kmh() -> float:
	return absf(_speed) * 3.6


func set_driver_active(active: bool) -> void:
	has_driver = active
	if kickstand_node != null:
		kickstand_node.rotation.x = deg_to_rad(-65.0) if active else 0.0
	if not active and audio_mgr != null:
		audio_mgr.call("set_vehicle_audio", vehicle_kind, false, 0.0, false, false)


func set_rocket_booster(enabled: bool) -> void:
	rocket_enabled = enabled
	if socket_rear == null:
		return
	if enabled and booster_node == null:
		var packed := load(BOOSTER_SCENE) as PackedScene
		booster_node = packed.instantiate() as Node3D
		booster_node.name = "RocketBooster"
		socket_rear.add_child(booster_node)
		var al := _find_node(booster_node, "Anchor_Flame_L") as Node3D
		var ar := _find_node(booster_node, "Anchor_Flame_R") as Node3D
		if al != null:
			flame_l = _make_flame_emitter()
			al.add_child(flame_l)
		if ar != null:
			flame_r = _make_flame_emitter()
			ar.add_child(flame_r)
	if booster_node != null:
		booster_node.visible = enabled
		if not enabled:
			_set_flames(false)


func _make_flame_emitter() -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 28
	p.lifetime = 0.24
	p.direction = Vector3(0.0, 0.0, -1.0)
	p.spread = 14.0
	p.gravity = Vector3(0.0, 1.5, 0.0)
	p.initial_velocity_min = 6.0
	p.initial_velocity_max = 11.0
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.4
	var sph := SphereMesh.new()
	sph.radius = 0.11
	sph.height = 0.22
	sph.radial_segments = 6
	sph.rings = 4
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.0, 0.52, 0.12, 0.92)
	mat.emission_enabled = true
	mat.emission = Color(1.0, 0.45, 0.08)
	mat.emission_energy_multiplier = 2.5
	sph.material = mat
	p.mesh = sph
	return p


func _build_dust_vfx() -> void:
	dust_particles = CPUParticles3D.new()
	dust_particles.name = "TyreSpray"
	dust_particles.emitting = false
	dust_particles.amount = 20
	dust_particles.lifetime = 0.45
	dust_particles.position = Vector3(0.0, 0.12, 0.95)
	dust_particles.direction = Vector3(0.0, 0.45, 1.0)
	dust_particles.spread = 28.0
	dust_particles.gravity = Vector3(0.0, -3.5, 0.0)
	dust_particles.initial_velocity_min = 1.2
	dust_particles.initial_velocity_max = 3.2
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
	dust_particles.mesh = puff
	add_child(dust_particles)


func _set_flames(active: bool) -> void:
	if flame_l != null:
		flame_l.emitting = active
	if flame_r != null:
		flame_r.emitting = active


func set_monster_tyres(enabled: bool) -> void:
	monster_enabled = enabled
	for n in _monster_nodes:
		if is_instance_valid(n):
			n.get_parent().remove_child(n)
			n.queue_free()
	_monster_nodes.clear()
	monster_spin_nodes.clear()

	for ds in _drag_spacers:
		ds.visible = (enabled and vehicle_kind == "auto_rickshaw")

	if enabled:
		var packed := load(MONSTER_SCENE) as PackedScene
		if vehicle_kind == "motorcycle":
			for sock_name in ["Socket_Wheel_F", "Socket_Wheel_R"]:
				var sock := _find_node(model_root, sock_name) as Node3D
				if sock != null:
					var m := packed.instantiate() as Node3D
					m.position = Vector3(0.0, -0.166, 0.028)
					sock.add_child(m)
					_monster_nodes.append(m)
					var sp := _find_node(m, "Spin") as Node3D
					if sp != null:
						monster_spin_nodes.append(sp)
			model_root.position = Vector3(0.0, 0.241, 0.0)
			model_root.rotation = Vector3(0.0, PI, 0.0)
			_wheel_radius = 0.40
		else:
			# Level 3-wheel Monster auto fit (Astra 1a70e56, 0 deg pitch, +0.311 m lift).
			var auto_mounts := [
				["Socket_Wheel_F", Vector3(0.0, -0.166, 0.320)],
				["Socket_Wheel_RL", Vector3(0.370, -0.166, 0.028)],
				["Socket_Wheel_RR", Vector3(-0.370, -0.166, 0.028)],
			]
			for entry in auto_mounts:
				var sock := _find_node(model_root, str(entry[0])) as Node3D
				if sock != null:
					var m := packed.instantiate() as Node3D
					m.position = entry[1]
					sock.add_child(m)
					_monster_nodes.append(m)
					var sp := _find_node(m, "Spin") as Node3D
					if sp != null:
						monster_spin_nodes.append(sp)
			model_root.position = Vector3(0.0, 0.311, 0.0)
			model_root.rotation = Vector3(0.0, PI, 0.0)
			_wheel_radius = 0.40
	else:
		model_root.position = Vector3.ZERO
		model_root.rotation = Vector3(0.0, PI, 0.0)
		_wheel_radius = 0.325 if vehicle_kind == "motorcycle" else 0.255

	_set_lod(_lod_level)


func honk() -> void:
	if audio_mgr != null:
		var key := "bike_horn" if vehicle_kind == "motorcycle" else "auto_horn"
		audio_mgr.call("play_sfx", key, -4.0)


func _physics_process(delta: float) -> void:
	# Distance-based LOD0 <-> LOD1 switch.
	if camera_ref != null:
		var d := global_position.distance_to(camera_ref.global_position)
		if d > 42.0 and _lod_level == 0:
			_set_lod(1)
		elif d < 36.0 and _lod_level == 1:
			_set_lod(0)

	var thr := 0.0
	var str_in := 0.0
	var brk := false
	var bst := false
	if has_driver:
		thr = throttle_input
		str_in = steer_input
		brk = brake_input
		bst = boost_held
		if absf(thr) < 0.01:
			thr = float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)) - float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))
		if absf(str_in) < 0.01:
			str_in = float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)) - float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))
		brk = brk or Input.is_key_pressed(KEY_SPACE)
		bst = bst or Input.is_key_pressed(KEY_SHIFT)

	var wet: bool = (weather_mgr != null and str(weather_mgr.get("current_mood")) == "monsoon")
	var grip_mult := 0.72 if wet else 1.0
	var offroad_bonus := 1.18 if monster_enabled else 1.0
	var top_speed := _max_speed * offroad_bonus

	# Rocket booster impulse & overheat meter.
	is_boosting = false
	if rocket_enabled and has_driver and bst and not boost_overheated:
		is_boosting = true
		boost_heat = minf(1.0, boost_heat + delta * 0.32)
		if boost_heat >= 1.0:
			boost_overheated = true
		top_speed *= 1.62
		_speed = move_toward(_speed, top_speed, delta * 28.0)
	else:
		boost_heat = maxf(0.0, boost_heat - delta * 0.28)
		if boost_overheated and boost_heat < 0.25:
			boost_overheated = false
	_set_flames(is_boosting)

	if is_on_floor():
		if not is_boosting:
			if brk:
				_speed = move_toward(_speed, 0.0, delta * 26.0 * grip_mult)
			elif absf(thr) > 0.01:
				var target_spd := thr * (top_speed if thr > 0.0 else 9.0)
				_speed = move_toward(_speed, target_spd, delta * _accel * grip_mult)
			else:
				_speed = move_toward(_speed, 0.0, delta * 8.5)
		var speed_factor := clampf(absf(_speed) / 5.5, 0.0, 1.0)
		var dir_sign := 1.0 if _speed >= -0.2 else -1.0
		rotation.y += str_in * _turn_rate * speed_factor * dir_sign * delta

	var forward := -global_transform.basis.z
	if is_on_floor():
		# Align subtle pitch to road/ramp slope when grounded.
		var fn := get_floor_normal()
		var slope_fwd := (forward - fn * forward.dot(fn)).normalized()
		var target_vel := slope_fwd * _speed
		velocity.x = lerpf(velocity.x, target_vel.x, minf(1.0, delta * (9.5 * grip_mult)))
		velocity.z = lerpf(velocity.z, target_vel.z, minf(1.0, delta * (9.5 * grip_mult)))
		if slope_fwd.y > 0.08 and _speed > 4.0:
			velocity.y = maxf(velocity.y, slope_fwd.y * _speed * 1.05)
		if _was_airborne and _air_time > 0.45:
			var dist := Vector2(global_position.x - _launch_pos.x, global_position.z - _launch_pos.z).length()
			stunt_landed.emit(_air_time, dist)
			if audio_mgr != null:
				audio_mgr.call("play_sfx", "stunt", -5.0)
		_was_airborne = false
		_air_time = 0.0
	else:
		if not _was_airborne:
			_was_airborne = true
			_launch_pos = global_position
		_air_time += delta
		velocity.y -= 17.5 * delta

	move_and_slide()
	# Keep inside 300x300 m bounds.
	global_position.x = clampf(global_position.x, -144.0, 144.0)
	global_position.z = clampf(global_position.z, -144.0, 144.0)

	# Break loose stunt crates/barrels on impact.
	for i in range(get_slide_collision_count()):
		var col := get_slide_collision(i)
		var collider := col.get_collider()
		if collider is RigidBody3D and absf(_speed) > 4.5:
			var rb := collider as RigidBody3D
			rb.apply_central_impulse(forward * absf(_speed) * 2.2 + Vector3.UP * 4.5)
			if audio_mgr != null:
				audio_mgr.call("play_sfx", "crate", -7.0, randf_range(0.88, 1.15))

	# Steering fork & wheel spin visuals.
	_steer_angle = lerpf(_steer_angle, str_in * deg_to_rad(26.0), minf(1.0, delta * 10.0))
	if steering_node != null:
		steering_node.rotation.y = _steer_angle
	var spin_delta := (_speed / maxf(0.1, _wheel_radius)) * delta
	for sp in spin_nodes:
		sp.rotation.x += spin_delta
	for msp in monster_spin_nodes:
		msp.rotation.x += spin_delta

	var skidding: bool = has_driver and is_on_floor() and absf(_speed) > 6.5 and (brk or (wet and absf(str_in) > 0.5))
	if dust_particles != null:
		dust_particles.emitting = is_on_floor() and absf(_speed) > 4.5

	if has_driver and audio_mgr != null:
		audio_mgr.call("set_vehicle_audio", vehicle_kind, true, absf(_speed) / maxf(1.0, top_speed), is_boosting, skidding)
