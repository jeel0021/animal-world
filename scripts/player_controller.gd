extends "res://scripts/character.gd"
## The hero the player controls. Turns stick and buttons into movement and actions.

const SPRINT_SPEED := 6.8
const JUMP_VEL := 6.4
const ROAR_REACH := 9.0
const LEDGE := 0.1  ## seconds after a ledge in which a jump still works

var weather_mgr: Node
var camera_ref: Camera3D
var move_input := Vector2.ZERO
var sprint_held := false
var jump_held := false
var flight := preload("res://scripts/flight.gd").new()
var guard_held := false
var foe: CharacterBody3D  ## an angry person close by, or null
var climb := preload("res://scripts/climb.gd").new()
var special := preload("res://scripts/special.gd").new()
var _step_timer := 0.0
var _air := 0.0


func _ready() -> void:
	super()
	agility = 1.8
	reactions.quick = true
	reactions.pace = 1.45
	climb.body = self
	special.body = self
	reactions.struck.connect(func(_from: Vector3): flight.stop())


func set_character(hero: String) -> void:
	flight.stop()
	jump_held = false
	super(hero)
	flight.bind_body(self)
	if special.body != null:
		special.stop()
		special.rested()
	if in_vehicle != null:
		_play_anim(in_vehicle.get_drive_anim())


func trigger_jump() -> void:
	if flight.active:
		flight.unfold()
		return
	if in_vehicle == null and not climb.active() and not is_on_floor() and _air > LEDGE and gifts.move == "Fly":
		flight.toggle()
	elif in_vehicle == null:
		reactions.ask(_jump)


func _jump() -> bool:
	if flight.active or climb.active() or not reactions.can_move() or _air > LEDGE:
		return false
	if climb.start(reactions.aim if reactions.aim != Vector3.ZERO else -global_basis.z, _walk.length(), true):
		return true
	spring(JUMP_VEL * gifts.jump, "jump_run" if _walk.length() > 3.0 else "jump_start")
	sound("jump", -8.0)
	return true


func spring(speed: float, clip: String) -> void:
	reactions.stop()
	_air = 1.0
	velocity.y = speed
	_play_anim(clip, 0.05)


func trigger_special() -> void:
	if in_vehicle == null:
		special.use()


func roar() -> void:
	reactions.emote("emote_roar")
	sound("roar", -6.0)
	get_tree().call_group("bystanders", "hear", global_position, ROAR_REACH)


func trigger_wave() -> void:
	if in_vehicle == null and not flight.active:
		var clip: String = gifts.get("wave", "emote_wave")
		if clip == "fan_show" and anim_player.has_animation(clip) and is_on_floor() and reactions.can_move():
			reactions.act(clip, 1.0, 0.2)
		else:
			reactions.emote("emote_wave")


func trigger_attack() -> void:
	if flight.active:
		flight.swoop()
	elif in_vehicle == null:
		reactions.ask(reactions.attack)


## Hops where the stick points, or straight back without it.
func trigger_dodge() -> void:
	if in_vehicle == null and not flight.active:
		var way := _stick_way()
		reactions.ask(reactions.dodge.bind(way if way != Vector3.ZERO else global_basis.z))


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
	if gifts.move == "Fly" and flight.step(delta):
		_air = 0.0 if is_on_floor() else _air + delta
		return
	if climb.active():
		reactions.step(delta)
		climb.step(delta)
		_air = 0.0
		return
	_air = 0.0 if is_on_floor() and velocity.y <= 0.0 else _air + delta
	if guard_held and reactions.rank != Reactions.Rank.FREE and reactions.can_move():
		reactions.stop()
	reactions.guarding = guard_held and reactions.rank == Reactions.Rank.FREE and is_on_floor()
	reactions.aim = _stick_way()
	if reactions.aim != Vector3.ZERO and reactions.can_move() and not guard_held:
		# Running into something low goes over it. In the air the hands catch an edge.
		var falling := not is_on_floor() and velocity.y < 1.5
		if (falling or (sprint_held and _walk.length() > 4.0)) and climb.start(reactions.aim, _walk.length(), falling):
			return
	rest_clip = "block" if reactions.guarding else "fight_idle" if foe != null else "idle"
	var way := Vector3.ZERO if reactions.guarding else reactions.aim
	var rush: Vector3 = special.step(delta)
	if rush != Vector3.ZERO:
		if way != Vector3.ZERO:
			rush = rush.slerp(way, minf(1.0, delta * 2.0)).normalized() if rush.dot(way) > -0.9 else rush
		move(delta, rush, special.CHARGE)
		return
	watching = (foe.global_position - global_position).slide(Vector3.UP).normalized() if foe != null and way == Vector3.ZERO else Vector3.ZERO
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
