extends CharacterBody3D
## Playable character on HeroRig. Clip speed follows ground speed so the feet do not slide.

signal character_changed(char_name: String)

const Heroes := preload("res://scripts/heroes.gd")
const WALK_SPEED := 1.8
const RUN_SPEED := 4.5
const SPRINT_SPEED := 7.2
const JUMP_VEL := 6.4
const GRAVITY := 18.0
const SEAT_Y_OFFSET := -0.625


var current_char := "Tiger"

var visual_root: Node3D
var char_instance: Node3D
var anim_player: AnimationPlayer
var audio_mgr: Node
var weather_mgr: Node
var camera_ref: Camera3D

var move_input := Vector2.ZERO
var sprint_held := false
var in_vehicle: Node3D = null
var _emote_timer := 0.0  # holds a one-shot clip until it ends or the player moves
var _attack_timer := 0.0  # the hero stands still until a punch ends
var _step_timer := 0.0
var _was_on_floor := true
var _current_anim := ""
var _col: CollisionShape3D


func _ready() -> void:
	collision_layer = 2
	collision_mask = 1 | 4
	_col = CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.72
	_col.shape = cap
	_col.position = Vector3(0.0, 0.86, 0.0)
	add_child(_col)

	visual_root = Node3D.new()
	visual_root.name = "VisualRoot"
	# glTF characters face +Z; controller faces -Z -> rotate visual 180 deg.
	visual_root.rotation.y = PI
	add_child(visual_root)

	set_character(current_char)


func set_character(hero: String) -> void:
	if not Heroes.HEROES.has(hero):
		hero = "Tiger"
	current_char = hero
	if char_instance != null:
		visual_root.remove_child(char_instance)
		char_instance.queue_free()
	char_instance = Heroes.create(hero)
	visual_root.add_child(char_instance)
	anim_player = char_instance.get_node("Motion")
	_current_anim = ""
	_play_anim(in_vehicle.call("get_drive_anim") if in_vehicle != null else "idle")
	character_changed.emit(hero)


func mount_vehicle(veh: Node3D, seat_socket: Node3D, drive_anim: String) -> void:
	in_vehicle = veh
	_col.disabled = true
	velocity = Vector3.ZERO
	_emote_timer = 0.0
	_attack_timer = 0.0
	if get_parent() != null:
		get_parent().remove_child(self)
	seat_socket.add_child(self)
	position = Vector3(0.0, SEAT_Y_OFFSET, 0.0)
	rotation = Vector3.ZERO
	reset_physics_interpolation()
	visual_root.rotation.y = 0.0
	anim_player.speed_scale = 1.0
	_play_anim(drive_anim, 0.12)


func dismount_vehicle(world_parent: Node3D, exit_pos: Vector3, exit_yaw: float) -> void:
	if get_parent() != null:
		get_parent().remove_child(self)
	world_parent.add_child(self)
	global_position = exit_pos
	global_rotation = Vector3(0.0, exit_yaw, 0.0)
	visual_root.rotation.y = PI
	reset_physics_interpolation()
	_col.disabled = false
	in_vehicle = null
	velocity = Vector3.ZERO
	_play_anim("idle", 0.12)


func trigger_jump() -> void:
	if in_vehicle != null:
		return
	if is_on_floor():
		velocity.y = JUMP_VEL
		_emote_timer = 0.0
		_attack_timer = 0.0
		_play_anim("jump_start", 0.08)
		if audio_mgr != null:
			audio_mgr.call("play_sfx", "jump", -8.0, randf_range(0.95, 1.08))


func trigger_emote(clip: String = "emote_roar") -> void:
	if in_vehicle != null:
		return
	_emote_timer = 1.9
	_play_anim(clip, 0.1)
	if clip == "emote_roar" and audio_mgr != null:
		audio_mgr.call("play_sfx", "roar", -6.0, randf_range(0.92, 1.08))


func trigger_attack() -> void:
	if in_vehicle != null or _attack_timer > 0.0 or not is_on_floor():
		return
	_attack_timer = anim_player.get_animation("punch").length
	_emote_timer = _attack_timer
	_play_anim("punch", 0.08)


func _physics_process(delta: float) -> void:
	if in_vehicle != null:
		return

	var input_vec := move_input
	if input_vec.length_squared() < 0.01:
		var kb_x := float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
		var kb_y := float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP))
		input_vec = Vector2(kb_x, kb_y)
	if input_vec.length() > 1.0:
		input_vec = input_vec.normalized()

	var is_sprinting := sprint_held or Input.is_key_pressed(KEY_SHIFT)
	var cam_basis := camera_ref.global_transform.basis if camera_ref != null else global_transform.basis
	var fwd := Vector3(cam_basis.z.x, 0.0, cam_basis.z.z).normalized()
	var right := Vector3(cam_basis.x.x, 0.0, cam_basis.x.z).normalized()
	var move_dir := (right * input_vec.x + fwd * input_vec.y)
	if move_dir.length_squared() > 0.001:
		move_dir = move_dir.normalized()

	_attack_timer -= delta
	var target_speed := 0.0
	if move_dir.length_squared() > 0.001 and _attack_timer <= 0.0:
		target_speed = SPRINT_SPEED if is_sprinting else (RUN_SPEED if input_vec.length() > 0.6 else WALK_SPEED)
		_emote_timer = 0.0
		var target_yaw := atan2(-move_dir.x, -move_dir.z)
		rotation.y = lerp_angle(rotation.y, target_yaw, minf(1.0, delta * 12.0))

	velocity.x = move_toward(velocity.x, move_dir.x * target_speed, delta * 34.0)
	velocity.z = move_toward(velocity.z, move_dir.z * target_speed, delta * 34.0)

	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	elif not _was_on_floor:
		if input_vec.length_squared() < 0.01:
			_emote_timer = 0.4
			_play_anim("jump_land", 0.06)
		if audio_mgr != null:
			audio_mgr.call("play_sfx", "land", -8.0)

	move_and_slide()
	# Keep inside 300x300 m bounds.
	global_position.x = clampf(global_position.x, -145.0, 145.0)
	global_position.z = clampf(global_position.z, -145.0, 145.0)

	var h_speed := Vector2(velocity.x, velocity.z).length()
	if not is_on_floor():
		if velocity.y < -0.5:
			_play_anim("jump_air", 0.12)
	elif _emote_timer > 0.0:
		_emote_timer -= delta
	elif h_speed > 5.6:
		_play_anim("sprint", 0.12)
	elif h_speed > 2.6:
		_play_anim("run", 0.12)
	elif h_speed > 0.3:
		_play_anim("walk", 0.12)
	else:
		_play_anim("idle", 0.16)
	var stride := Heroes.stride(current_char, _current_anim)
	anim_player.speed_scale = h_speed / stride if stride > 0.0 else 1.0

	if is_on_floor() and h_speed > 0.8:
		_step_timer -= delta * (h_speed / 4.2)
		if _step_timer <= 0.0:
			_step_timer = 0.36
			if audio_mgr != null:
				var wet: bool = (weather_mgr != null and str(weather_mgr.get("current_mood")) == "monsoon")
				audio_mgr.call("play_sfx", "step_wet" if wet else "step_dry", -14.0, randf_range(0.92, 1.10))

	_was_on_floor = is_on_floor()


func _play_anim(anim_name: String, blend: float = 0.12) -> void:
	if anim_player == null or _current_anim == anim_name:
		return
	if anim_player.has_animation(anim_name):
		anim_player.play(anim_name, blend)
		_current_anim = anim_name
