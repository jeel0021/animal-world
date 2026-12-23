extends "res://scripts/character.gd"
## The hero the player controls. Turns stick and buttons into movement and actions.

const SPRINT_SPEED := 6.8
const JUMP_VEL := 6.4
const SEAT_Y_OFFSET := -0.625
const ROAR_REACH := 9.0

var weather_mgr: Node
var camera_ref: Camera3D
var move_input := Vector2.ZERO
var sprint_held := false
var guard_held := false
var _step_timer := 0.0


func set_character(hero: String) -> void:
	super(hero)
	if in_vehicle != null:
		_play_anim(in_vehicle.get_drive_anim())


func mount_vehicle(veh: Node3D, seat_socket: Node3D, drive_anim: String) -> void:
	in_vehicle = veh
	_col.disabled = true
	velocity = Vector3.ZERO
	_walk = Vector3.ZERO
	reactions.stop()
	reactions.push = Vector3.ZERO
	upper.stop()
	get_parent().remove_child(self)
	seat_socket.add_child(self)
	position = Vector3(0.0, SEAT_Y_OFFSET, 0.0)
	rotation = Vector3.ZERO
	reset_physics_interpolation()
	visual_root.rotation = Vector3.ZERO
	anim_player.speed_scale = 1.0
	_play_anim(drive_anim)


func dismount_vehicle(world_parent: Node3D, exit_pos: Vector3, exit_yaw: float) -> void:
	get_parent().remove_child(self)
	world_parent.add_child(self)
	global_position = exit_pos
	global_rotation = Vector3(0.0, exit_yaw, 0.0)
	visual_root.rotation.y = PI
	reset_physics_interpolation()
	_col.disabled = false
	in_vehicle = null
	velocity = Vector3.ZERO
	_play_anim("idle")


func trigger_jump() -> void:
	if in_vehicle != null or reactions.rank > Reactions.Rank.EMOTE or not is_on_floor():
		return
	reactions.stop()
	velocity.y = JUMP_VEL
	_play_anim("jump_start", 0.08)
	sound("jump", -8.0)


func trigger_roar() -> void:
	if in_vehicle != null or reactions.rank > Reactions.Rank.EMOTE:
		return
	reactions.emote("emote_roar")
	sound("roar", -6.0)
	get_tree().call_group("bystanders", "hear", global_position, ROAR_REACH)


func trigger_wave() -> void:
	if in_vehicle == null:
		reactions.emote("emote_wave")


func trigger_attack() -> void:
	if in_vehicle == null:
		reactions.attack()


## Hops where the stick points, or straight back without it.
func trigger_dodge() -> void:
	if in_vehicle == null:
		var way := _stick_way()
		reactions.dodge(way if way != Vector3.ZERO else global_basis.z)


func _stick_way() -> Vector3:
	if move_input.length_squared() < 0.01:
		return Vector3.ZERO
	var view := camera_ref.global_basis
	var way := view.x * move_input.x + view.z * move_input.y
	way.y = 0.0
	return way.normalized()


func _physics_process(delta: float) -> void:
	if in_vehicle != null:
		return
	reactions.guarding = guard_held and reactions.rank == Reactions.Rank.FREE and is_on_floor()
	rest_clip = "block" if reactions.guarding else "idle"
	var way := Vector3.ZERO if reactions.guarding else _stick_way()
	move(delta, way, SPRINT_SPEED if sprint_held else (RUN_SPEED if move_input.length() > 0.6 else WALK_SPEED))
	_footsteps(delta)


func _footsteps(delta: float) -> void:
	var speed := _walk.length()
	if not is_on_floor() or speed < 0.8:
		return
	_step_timer -= delta * (speed / 4.2)
	if _step_timer <= 0.0:
		_step_timer = 0.36
		sound("step_wet" if weather_mgr.current_mood == "monsoon" else "step_dry", -14.0)
