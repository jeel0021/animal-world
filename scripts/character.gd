extends CharacterBody3D
## A body on HeroRig that walks, falls and reacts. The player and every other person build on this.
## Clip speed follows ground speed so the feet do not slide.

const Abilities := preload("res://scripts/abilities.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Reactions := preload("res://scripts/reactions.gd")
const UpperBody := preload("res://scripts/upper_body.gd")
const ArmClearance := preload("res://scripts/arm_clearance.gd")
const Contact := preload("res://scripts/contact.gd")
const WALK_SPEED := 1.6
const RUN_SPEED := 4.2
const PICK_UP := 16.0  ## m/s² when speeding up, so walking grows into running
const SLOW_DOWN := 26.0
const STEPS := ["walk", "run", "sprint", "run_scared"]
const GRAVITY := 18.0
const SEAT_Y_OFFSET := -0.625
const STEP := 0.35  ## metres the feet go up by themselves: kerbs, sills, low steps
const HARD_LANDING := 11.0  ## m/s downwards
const ROLL := 8.5  ## a runner rolls when landing faster than this
const ROLL_END := 16.0  ## and falls when landing faster than this

var current_char := "Tiger"
var skin := ""  ## colour costume, see skins.gd
var visual_root: Node3D
var char_instance: Node3D
var anim_player: AnimationPlayer
var upper: UpperBody
var contact: Contact
var reactions := Reactions.new()
var audio_mgr: Node
var in_vehicle: Node3D = null
var rest_clip := "idle"  ## what the body does while it stands
var fleeing := false
var might := 1.0  ## share of its strength it uses
var gifts := Abilities.COMMON  ## what this animal is good at
var gait := ""  ## a clip for running that takes the place of the common one
var agility := 1.0  ## how fast this body picks up speed, stops and turns
var watching := Vector3.ZERO  ## flat way to face while moving another way, or zero

var _walk := Vector3.ZERO  # own speed on the ground, without pushes
var _current_anim := ""
var _was_on_floor := true
var _rise := 0.0  # what the look is still behind after a step up
var _col := CollisionShape3D.new()


func _enter_tree() -> void:
	preload("res://scripts/road_users.gd").revision += 1


func _exit_tree() -> void:
	preload("res://scripts/road_users.gd").revision += 1


func _ready() -> void:
	add_to_group("characters")
	add_to_group("grounded")
	set_meta("patch", Vector2(0.95, 0.95))
	collision_layer = 2
	collision_mask = 1 | 2 | 4
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.34
	capsule.height = 1.72
	_col.shape = capsule
	_col.position = Vector3(0.0, 0.86, 0.0)
	add_child(_col)
	reactions.body = self
	add_child(reactions)
	visual_root = Node3D.new()
	visual_root.name = "VisualRoot"
	visual_root.rotation.y = PI  # models face +Z, bodies face -Z
	add_child(visual_root)
	set_character(current_char)


func _street_model() -> bool:
	return false


func set_character(look: String) -> void:
	var hero := Heroes.Skins.model_of(look)
	current_char = hero if Heroes.size_of(hero) != "" else "Tiger"
	skin = Heroes.Skins.skin_of(look)
	if char_instance != null:
		visual_root.remove_child(char_instance)
		char_instance.queue_free()
	char_instance = Heroes.create(current_char, _street_model(), skin)
	visual_root.add_child(char_instance)
	anim_player = char_instance.get_node("Motion")
	upper = UpperBody.new()
	contact = Contact.new()
	var skeleton := char_instance.find_children("*", "Skeleton3D", true, false)[0]
	skeleton.add_child(upper)
	var gaze := preload("res://scripts/look_at.gd").new()
	gaze.body = self
	skeleton.add_child(gaze)
	var model: String = Heroes.COLOURS.get(current_char, current_char)
	if ArmClearance.TURNS.has(model):
		var clearance := ArmClearance.new()
		clearance.who = model
		clearance.motion = anim_player
		skeleton.add_child(clearance)
	skeleton.add_child(contact)
	if in_vehicle != null:
		position.y = Heroes.seat_height(current_char,in_vehicle.get_drive_anim(),in_vehicle.vehicle_kind)
		contact.hold(in_vehicle.model, in_vehicle.turner_rest)
	reactions.stop()
	gifts = Abilities.of(current_char)
	reactions.strength = gifts.power * might
	reactions.grit = reactions.grit / reactions.tough * gifts.grit
	reactions.tough = gifts.grit
	_current_anim = ""
	_play_anim(rest_clip)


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
	position = Vector3(0.0, Heroes.seat_height(current_char,drive_anim,veh.vehicle_kind), 0.0)
	rotation = Vector3.ZERO
	reset_physics_interpolation()
	visual_root.rotation = Vector3.ZERO
	anim_player.speed_scale = 1.0
	contact.hold(veh.model, veh.turner_rest)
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
	contact.let_go()
	velocity = Vector3.ZERO
	_play_anim("idle")


func is_walking() -> bool:
	return reactions.rank == Reactions.Rank.FREE and _walk.length() > 0.5


## Heard from where this body is. softer: dB less.
func sound(key: String, softer := 0.0) -> void:
	if audio_mgr != null:
		audio_mgr.play(key, global_position, softer)


## Moves for one physics step. dir is flat and one unit long, or zero to stand.
func move(delta: float, dir: Vector3, speed: float) -> void:
	reactions.step(delta)
	if not reactions.can_move() or dir == Vector3.ZERO:
		speed = 0.0
	speed *= gifts.run
	var lean := 0.0
	if speed > 0.0:
		if reactions.rank != Reactions.Rank.FREE:
			reactions.stop()
	var face := watching if watching != Vector3.ZERO and reactions.rank == Reactions.Rank.FREE else dir if speed > 0.0 else Vector3.ZERO
	if face != Vector3.ZERO:
		var turn := wrapf(atan2(-face.x, -face.z) - rotation.y, -PI, PI) * minf(1.0, delta * 10.0 * agility)
		rotation.y += turn
		if watching == Vector3.ZERO:
			lean = clampf(-turn / delta * _walk.length() * 0.012, -0.16, 0.16)  # into the curve
	visual_root.rotation.z = lerpf(visual_root.rotation.z, lean, minf(1.0, delta * 8.0))
	# Sample intent before acceleration, then dress the result after move_and_slide.
	var transition := ""
	if speed > 2.6 and is_on_floor() and not fleeing and watching == Vector3.ZERO and gait == "":
		if _walk.length() < 0.3 and _current_anim == rest_clip:
			transition = "run_start"
		elif _walk.length() > 2.6 and _walk.normalized().dot(dir) < -0.8:
			transition = "turn_180"
	_walk = _walk.move_toward(dir * speed, delta * agility * (PICK_UP if speed > _walk.length() else SLOW_DOWN))
	var push := reactions.shove()
	velocity.x = _walk.x + push.x
	velocity.z = _walk.z + push.z
	if not is_on_floor():
		velocity.y = velocity.y - GRAVITY * delta
	if _rise > 0.0:
		_rise = move_toward(_rise, 0.0, delta * maxf(1.6, _rise * 14.0))
		visual_root.position.y = -_rise
	# Resting on level ground needs no new sweep until the next support
	# check. Animation, reactions and any movement still run every tick.
	if speed == 0.0 and velocity == Vector3.ZERO and is_on_floor() and _was_on_floor and get_platform_velocity() == Vector3.ZERO and (Engine.get_physics_frames() + get_instance_id()) % 6 != 0:
		if reactions.rank == Reactions.Rank.FREE:
			_play_movement(transition, speed)
		return
	var falling := -velocity.y
	var wish := velocity
	move_and_slide()
	if speed > 0.0 and is_on_wall() and falling > -0.1 and falling < 2.0 and _step_up(dir):
		velocity = Vector3(wish.x, 0.0, wish.z)
	_walk = Vector3(velocity.x, 0.0, velocity.z) - push
	if is_on_floor() and not _was_on_floor:
		_land(falling, speed)
	_was_on_floor = is_on_floor()
	if is_on_floor():
		set_meta("ground", Plane(get_floor_normal(), global_position))
	if reactions.rank == Reactions.Rank.FREE:
		_play_movement(transition, speed)


## A foot goes up a low edge by itself, where the round body would stop. The look follows a moment later, without a jerk.
func _step_up(way: Vector3) -> bool:
	var lift := Vector3.UP * STEP
	var ahead := way.normalized() * 0.3
	if test_move(global_transform, lift) or test_move(global_transform.translated(lift), ahead):
		return false  # a wall, or something overhead
	var hit := KinematicCollision3D.new()
	if not test_move(global_transform.translated(lift + ahead), -lift, hit) or hit.get_normal().y < cos(floor_max_angle) or not hit.get_collider() is StaticBody3D:
		return false
	var up := STEP + hit.get_travel().y
	if up < 0.004:
		return false
	global_position.y += up + 0.002
	_rise = minf(_rise + up, STEP)
	visual_root.position.y = -_rise
	return true


func _land(falling: float, speed: float) -> void:
	sound("land")
	if speed > 0.0 and falling > ROLL * gifts.jump and falling < ROLL_END * gifts.jump:
		reactions.roll(-global_basis.z)
	elif falling > HARD_LANDING * gifts.jump:
		reactions.crash(-global_basis.z, falling - HARD_LANDING * gifts.jump)
	elif speed == 0.0:
		reactions.emote("land_hard" if falling > ROLL * gifts.jump else "jump_land")


func landed_from_climb(speed: Vector3) -> void:
	_walk = speed
	_was_on_floor = true
	reactions.stop()
	set_meta("ground", Plane(Vector3.UP, global_position))


func _play_movement(transition: String, requested: float) -> void:
	var speed := _walk.length()
	if gait != "":
		_play_anim(gait)
	elif not is_on_floor():
		if velocity.y < -0.5:
			_play_anim("leap_air" if _walk.length() > 3.0 else "jump_air")
	elif requested > 2.6 and watching == Vector3.ZERO and not fleeing and (transition != "" or
			(_current_anim in ["run_start", "turn_180"] and anim_player.is_playing())):
		if transition != "":
			_play_anim(transition, 0.05)
		anim_player.speed_scale = 1.6
		return
	elif watching != Vector3.ZERO and speed > 0.3 and speed < 2.6:
		_play_anim(_guarded_step())
	elif speed > 5.6:
		_play_anim("sprint")
	elif speed > 2.6:
		_play_anim("run_scared" if fleeing else "run")
	elif speed > 0.3:
		_play_anim("walk")
	else:
		_play_anim(rest_clip, 0.16)
	var stride := Heroes.stride(current_char, _current_anim)
	anim_player.speed_scale = minf(speed / stride, 2.2) if stride > 0.0 else 1.0


## The step that fits moving one way while looking another.
func _guarded_step() -> String:
	var local := _walk * global_basis
	if absf(local.x) > absf(local.z):
		return "fight_left" if local.x < 0.0 else "fight_right"
	return "fight_forward" if local.z < 0.0 else "fight_back"


func _play_anim(clip: String, blend := 0.12) -> void:
	if _current_anim == clip:
		return
	var phase := -1.0
	if clip in STEPS and _current_anim in STEPS:  # keep the same foot in front
		phase = anim_player.current_animation_position / anim_player.current_animation_length
	anim_player.play(clip, blend)
	if phase >= 0.0:
		anim_player.seek(phase * anim_player.current_animation_length)
	_current_anim = clip


## Plays a clip from its first frame even if it is already playing. Only reactions.gd calls this.
func play_once(clip: String, blend: float, speed: float, from := 0.0) -> void:
	anim_player.speed_scale = speed
	anim_player.play(clip, blend / speed)
	anim_player.seek(from)
	_current_anim = clip
