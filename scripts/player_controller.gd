extends CharacterBody3D
## Playable character controller sharing JungleRig + single JungleMotion library.

signal character_changed(char_name: String)

const WALK_SPEED := 3.6
const RUN_SPEED := 6.6
const SPRINT_SPEED := 9.2
const JUMP_VEL := 6.4
const GRAVITY := 18.0
const SEAT_Y_OFFSET := -0.625

const CHAR_LIST := ["Tiger", "Tigress", "Bear", "SheBear", "Stag", "Doe"]
const CHAR_SCENES := {
	"Tiger": "res://assets/baked_chars/Tiger.tscn",
	"Tigress": "res://assets/baked_chars/Tigress.tscn",
	"Bear": "res://assets/baked_chars/Bear.tscn",
	"SheBear": "res://assets/baked_chars/SheBear.tscn",
	"Stag": "res://assets/baked_chars/Stag.tscn",
	"Doe": "res://assets/baked_chars/Doe.tscn",
}
const SHARED_ANIM_PATH := "res://assets/char_anims/jungle_motion.res"

var current_char := "Tiger"
var current_palette := "default"
var current_eyes := "default"
var show_antlers := true

var visual_root: Node3D
var char_instance: Node3D
var anim_player: AnimationPlayer
var audio_mgr: Node
var weather_mgr: Node
var camera_ref: Camera3D

var move_input := Vector2.ZERO
var sprint_held := false
var in_vehicle: Node3D = null
var _emote_timer := 0.0
var _step_timer := 0.0
var _was_on_floor := true
var _current_anim := ""
var _shared_lib: AnimationLibrary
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

	_shared_lib = load(SHARED_ANIM_PATH) as AnimationLibrary
	set_character(current_char)


func set_character(cname: String, palette: String = "default", eyes: String = "default", antlers: bool = true) -> void:
	if not CHAR_SCENES.has(cname):
		cname = "Tiger"
	current_char = cname
	current_palette = palette
	current_eyes = eyes
	show_antlers = antlers

	if char_instance != null:
		char_instance.get_parent().remove_child(char_instance)
		char_instance.queue_free()
		char_instance = null
		anim_player = null

	var packed: PackedScene = load(CHAR_SCENES[cname]) as PackedScene
	if packed == null:
		printerr("Failed to load character scene: ", CHAR_SCENES[cname])
		return
	char_instance = packed.instantiate() as Node3D
	visual_root.add_child(char_instance)

	anim_player = AnimationPlayer.new()
	anim_player.name = "SharedAnimPlayer"
	char_instance.add_child(anim_player)
	anim_player.root_node = NodePath("..")
	if _shared_lib != null:
		anim_player.add_animation_library("", _shared_lib)

	_apply_customization(char_instance, cname, palette, eyes, antlers)
	_current_anim = ""
	if in_vehicle != null:
		_play_anim(in_vehicle.call("get_drive_anim"))
	else:
		_play_anim("idle")
	character_changed.emit(cname)


static func _apply_customization(root: Node, cname: String, palette: String, eyes: String, antlers: bool) -> void:
	# Toggle Stag antlers cleanly.
	var ant: Node = _find_named(root, "Antlers")
	if ant is Node3D:
		(ant as Node3D).visible = antlers

	# Optional palette swap for Tiger/Tigress using baked shared materials.
	if palette == "alt" and cname in ["Tiger", "Tigress"]:
		var is_tiger := cname == "Tiger"
		var prefix := "Bengal_Jade" if is_tiger else "Bengal_Workshop"
		var swap_map := {
			"Fur": load("res://assets/baked_shared/%s_Fur.tres" % prefix) as Material,
			"Cloth": load("res://assets/baked_shared/%s_Cloth.tres" % prefix) as Material,
			"Leather": load("res://assets/baked_shared/%s_Leather.tres" % prefix) as Material,
			"Hardware": load("res://assets/baked_shared/%s_Hardware.tres" % prefix) as Material,
		}
		_swap_materials_by_suffix(root, swap_map)

	if eyes in ["amber", "jade"]:
		var eye_mat_path := "res://assets/baked_shared/%s_Iris.tres" % ("Amber" if eyes == "amber" else "Jade")
		var eye_mat := load(eye_mat_path) as Material
		if eye_mat != null:
			_swap_eye_material(root, eye_mat)


static func _swap_materials_by_suffix(node: Node, swap_map: Dictionary) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for s in range(mi.mesh.get_surface_count()):
				var mat := mi.get_active_material(s)
				if mat == null:
					continue
				for suffix in swap_map.keys():
					if mat.resource_name.ends_with("_" + suffix) and swap_map[suffix] != null:
						mi.set_surface_override_material(s, swap_map[suffix])
	for c in node.get_children():
		_swap_materials_by_suffix(c, swap_map)


static func _swap_eye_material(node: Node, eye_mat: Material) -> void:
	if node is MeshInstance3D and (node.name == "EyeL" or node.name == "EyeR"):
		var mi := node as MeshInstance3D
		mi.set_surface_override_material(0, eye_mat)
	for c in node.get_children():
		_swap_eye_material(c, eye_mat)


static func _find_named(node: Node, target_name: String) -> Node:
	if node.name == target_name:
		return node
	for c in node.get_children():
		var found := _find_named(c, target_name)
		if found != null:
			return found
	return null


func mount_vehicle(veh: Node3D, seat_socket: Node3D, drive_anim: String) -> void:
	in_vehicle = veh
	_col.disabled = true
	velocity = Vector3.ZERO
	_emote_timer = 0.0
	if get_parent() != null:
		get_parent().remove_child(self)
	seat_socket.add_child(self)
	position = Vector3(0.0, SEAT_Y_OFFSET, 0.0)
	rotation = Vector3.ZERO
	visual_root.rotation.y = 0.0
	_play_anim(drive_anim, 0.12)


func dismount_vehicle(world_parent: Node3D, exit_pos: Vector3, exit_yaw: float) -> void:
	if get_parent() != null:
		get_parent().remove_child(self)
	world_parent.add_child(self)
	global_position = exit_pos
	global_rotation = Vector3(0.0, exit_yaw, 0.0)
	visual_root.rotation.y = PI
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

	var target_speed := 0.0
	if move_dir.length_squared() > 0.001:
		target_speed = SPRINT_SPEED if is_sprinting else (RUN_SPEED if input_vec.length() > 0.6 else WALK_SPEED)
		_emote_timer = 0.0
		var target_yaw := atan2(-move_dir.x, -move_dir.z)
		rotation.y = lerp_angle(rotation.y, target_yaw, minf(1.0, delta * 12.0))

	velocity.x = move_toward(velocity.x, move_dir.x * target_speed, delta * 34.0)
	velocity.z = move_toward(velocity.z, move_dir.z * target_speed, delta * 34.0)

	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	elif _was_on_floor == false:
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
	elif h_speed > 7.5:
		_play_anim("sprint", 0.12)
	elif h_speed > 4.2:
		_play_anim("run", 0.12)
	elif h_speed > 0.3:
		_play_anim("walk", 0.12)
	else:
		_play_anim("idle", 0.16)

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
