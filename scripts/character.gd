extends CharacterBody3D
## A body on HeroRig that walks, falls and reacts. The player and every other person build on this.
## Clip speed follows ground speed so the feet do not slide.

const Heroes := preload("res://scripts/heroes.gd")
const Reactions := preload("res://scripts/reactions.gd")
const UpperBody := preload("res://scripts/upper_body.gd")
const WALK_SPEED := 1.6
const RUN_SPEED := 4.2
const PICK_UP := 16.0  ## m/s² when speeding up, so walking grows into running
const SLOW_DOWN := 26.0
const STEPS := ["walk", "run", "sprint", "run_scared"]
const GRAVITY := 18.0
const EDGE := 145.0  ## the ground ends at 150 m
const HARD_LANDING := 11.0  ## m/s downwards

var current_char := "Tiger"
var visual_root: Node3D
var char_instance: Node3D
var anim_player: AnimationPlayer
var upper: UpperBody
var reactions := Reactions.new()
var audio_mgr: Node
var in_vehicle: Node3D = null
var rest_clip := "idle"  ## what the body does while it stands
var fleeing := false

var _walk := Vector3.ZERO  # own speed on the ground, without pushes
var _current_anim := ""
var _was_on_floor := true
var _col := CollisionShape3D.new()


func _ready() -> void:
	add_to_group("characters")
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


func set_character(hero: String) -> void:
	current_char = hero if Heroes.size_of(hero) != "" else "Tiger"
	if char_instance != null:
		visual_root.remove_child(char_instance)
		char_instance.queue_free()
	char_instance = Heroes.create(current_char)
	visual_root.add_child(char_instance)
	anim_player = char_instance.get_node("Motion")
	upper = UpperBody.new()
	char_instance.find_children("*", "Skeleton3D", true, false)[0].add_child(upper)
	reactions.stop()
	_current_anim = ""
	_play_anim(rest_clip)


func is_walking() -> bool:
	return reactions.rank == Reactions.Rank.FREE and _walk.length() > 0.5


func sound(key: String, volume: float) -> void:
	if audio_mgr != null:
		audio_mgr.play_sfx(key, volume, randf_range(0.92, 1.08))


## Moves for one physics step. dir is flat and one unit long, or zero to stand.
func move(delta: float, dir: Vector3, speed: float) -> void:
	reactions.step(delta)
	if reactions.rank >= Reactions.Rank.ACTION or dir == Vector3.ZERO:
		speed = 0.0
	var lean := 0.0
	if speed > 0.0:
		if reactions.rank == Reactions.Rank.EMOTE:
			reactions.stop()
		var turn := wrapf(atan2(-dir.x, -dir.z) - rotation.y, -PI, PI) * minf(1.0, delta * 10.0)
		rotation.y += turn
		lean = clampf(-turn / delta * _walk.length() * 0.012, -0.16, 0.16)  # into the curve
	visual_root.rotation.z = lerpf(visual_root.rotation.z, lean, minf(1.0, delta * 8.0))
	_walk = _walk.move_toward(dir * speed, delta * (PICK_UP if speed > _walk.length() else SLOW_DOWN))
	velocity.x = _walk.x + reactions.push.x
	velocity.z = _walk.z + reactions.push.z
	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	var falling := -velocity.y
	move_and_slide()
	_walk = Vector3(velocity.x, 0.0, velocity.z) - reactions.push
	global_position.x = clampf(global_position.x, -EDGE, EDGE)
	global_position.z = clampf(global_position.z, -EDGE, EDGE)
	if is_on_floor() and not _was_on_floor:
		_land(falling, speed)
	_was_on_floor = is_on_floor()
	if reactions.rank == Reactions.Rank.FREE:
		_play_movement()


func _land(falling: float, speed: float) -> void:
	sound("land", -8.0)
	if falling > HARD_LANDING:
		reactions.crash(-global_basis.z, falling - HARD_LANDING)
	elif speed == 0.0:
		reactions.emote("jump_land")


func _play_movement() -> void:
	var speed := _walk.length()
	if not is_on_floor():
		if velocity.y < -0.5:
			_play_anim("jump_air")
	elif speed > 5.6:
		_play_anim("sprint")
	elif speed > 2.6:
		_play_anim("run_scared" if fleeing else "run")
	elif speed > 0.3:
		_play_anim("walk")
	else:
		_play_anim(rest_clip, 0.16)
	var stride := Heroes.stride(current_char, _current_anim)
	anim_player.speed_scale = speed / stride if stride > 0.0 else 1.0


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
func play_once(clip: String, blend: float, speed: float) -> void:
	anim_player.speed_scale = speed
	anim_player.play(clip, blend / speed)
	anim_player.seek(0.0)
	_current_anim = clip
