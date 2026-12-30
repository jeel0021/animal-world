extends "res://scripts/character.gd"
## The hero the player controls. Turns stick and buttons into movement and actions.

const SPRINT_SPEED := 6.8
const JUMP_VEL := 6.4
const ROAR_REACH := 9.0
const LEDGE := 0.1  ## seconds after a ledge in which a jump still works

var weather_mgr: Node
var camera_ref: Camera3D
var seat_camera: Node3D
var seated := false
var _seat_first := false
var move_input := Vector2.ZERO
var sprint_held := false
var jump_held := false
var flight := preload("res://scripts/flight.gd").new()
var guard_held := false
var foe: CharacterBody3D  ## an angry person close by, or null
var climb := preload("res://scripts/climb.gd").new()
var swim := preload("res://scripts/swim.gd").new()
var special := preload("res://scripts/special.gd").new()
var body_weather := preload("res://scripts/body_weather.gd").new()
var _step_timer := 0.0
var _air := 0.0


## Stay on foot beside the cab until the landing is reached. The driving
## parent and collision state change only when the climb succeeds.
signal cab_entered(vehicle: CharacterBody3D)
var cab_vehicle: CharacterBody3D
var _going_up := false
var _seat_blend := 0.0
const SEAT_TIME := .25

func start_cab(vehicle: CharacterBody3D, up: bool) -> void:
	stand_up()
	climb.cancel()
	special.stop()
	reactions.stop()
	upper.stop()
	velocity = Vector3.ZERO
	_walk = Vector3.ZERO
	cab_vehicle = vehicle
	_going_up = up
	_seat_blend = 0.0 if up else SEAT_TIME
	vehicle.stand_still()
	global_transform = vehicle.model.get_node("Cab_Start").global_transform.rotated_local(Vector3.UP,-PI/2)
	reset_physics_interpolation()
	anim_player.speed_scale = 1
	if not up:
		_play_anim(vehicle.get_drive_anim(),0)
		anim_player.advance(0)
		_seat_pose(1)
	_play_anim("cab_up" if up else "cab_down",0 if up else SEAT_TIME)
	anim_player.advance(0)
	contact.rail = vehicle.model.get_node("Cab_Rail")
	contact.active = true


func cancel_cab() -> void:
	if cab_vehicle == null:
		return
	cab_vehicle = null
	visual_root.transform = Transform3D(Basis(Vector3.UP,PI),Vector3.ZERO)
	contact.let_go()
	if reactions.rank < Reactions.Rank.HIT:
		_play_anim("idle")


# Turn from the landing into the seat while the pose changes from standing
# to sitting. The collision body stays outside until the seat takes over.
func _seat_pose(weight: float) -> void:
	var landing := Transform3D(Basis(Vector3.UP,PI),Vector3.ZERO)
	var seat: Transform3D = cab_vehicle.seat_driver.global_transform.translated_local(Vector3.UP*SEAT_Y_OFFSET)
	visual_root.transform = landing.interpolate_with(global_transform.affine_inverse()*seat,weight)


func sit_at(seat: Dictionary) -> void:
	if seated or not is_on_floor() or not reactions.can_move() or not anim_player.has_animation("sit_bench"):
		return
	climb.cancel()
	special.stop()
	reactions.stop()
	var standing: Vector3 = seat.standing
	var front: Vector3 = seat.front
	global_position = standing
	rotation.y = atan2(-front.x, -front.z)
	velocity = Vector3.ZERO
	_walk = Vector3.ZERO
	visual_root.rotation = Vector3(0.0, PI, 0.0)  # the model faces +Z
	# The fitted sit_bench clip puts the underside of every hero's thighs
	# 0.45 m over its root; put that plane on the actual seat surface.
	var seat_at: Vector3 = seat.at
	visual_root.position = global_basis.inverse() * (seat_at - global_position - Vector3.UP * 0.45)
	seated = true
	if seat_camera != null:
		_seat_first = seat_camera.first
		if _seat_first:
			seat_camera.set_first(false)
		seat_camera.set_calm(true)
	_play_anim("sit_bench", 0.18)
	reset_physics_interpolation()


func stand_up() -> void:
	if not seated:
		return
	seated = false
	visual_root.position = Vector3.ZERO
	visual_root.rotation = Vector3(0.0, PI, 0.0)
	if seat_camera != null:
		seat_camera.set_calm(false)
		if _seat_first:
			seat_camera.set_first(true)
		_seat_first = false
	_play_anim("idle", 0.15)
	reset_physics_interpolation()


func _cab_step(delta: float) -> void:
	var clip := "cab_up" if _going_up else "cab_down"
	if _going_up and _seat_blend>0:
		clip = cab_vehicle.get_drive_anim()
	if reactions.rank >= Reactions.Rank.HIT or (anim_player.is_playing() and anim_player.current_animation != clip):
		cancel_cab()
		return
	global_transform = cab_vehicle.model.get_node("Cab_Start").global_transform.rotated_local(Vector3.UP,-PI/2)
	if not _going_up and _seat_blend>0:
		_seat_blend = maxf(0,_seat_blend-delta)
		_seat_pose(_seat_blend/SEAT_TIME)
	if _going_up and (_seat_blend>0 or not anim_player.is_playing()):
		if _seat_blend==0:
			contact.let_go()
			_play_anim(cab_vehicle.get_drive_anim(),SEAT_TIME)
		_seat_blend = minf(SEAT_TIME,_seat_blend+delta)
		_seat_pose(_seat_blend/SEAT_TIME)
		if _seat_blend==SEAT_TIME:
			var vehicle := cab_vehicle
			cab_vehicle = null
			visual_root.transform = Transform3D.IDENTITY
			cab_entered.emit(vehicle)
		return
	var frame := anim_player.current_animation_position*24
	contact.rail_frame = frame if _going_up else 34-frame
	if not anim_player.is_playing():
		cancel_cab()


func _ready() -> void:
	super()
	reactions.struck.connect(func(_from: Vector3): cancel_cab())
	reactions.struck.connect(func(_from: Vector3): stand_up())
	agility = 1.8
	reactions.quick = true
	reactions.pace = 1.45
	climb.body = self
	special.body = self
	add_child(body_weather)
	reactions.struck.connect(func(_from: Vector3): flight.stop())


func set_character(hero: String) -> void:
	stand_up()
	flight.stop()
	jump_held = false
	cancel_cab()
	super(hero)
	flight.bind_body(self)
	swim.bind_body(self)
	body_weather.bind_body(self)
	if special.body != null:
		special.stop()
		special.rested()
	if in_vehicle != null:
		_play_anim(in_vehicle.get_drive_anim())


func trigger_jump() -> void:
	if seated:
		stand_up()
		return
	if flight.active:
		flight.unfold()
		return
	if swim.active and in_vehicle == null:
		if gifts.move == "Fly":
			flight.toggle()
		else:
			swim.jump()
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
	sound("jump")
	return true


func spring(speed: float, clip: String) -> void:
	reactions.stop()
	_air = 1.0
	velocity.y = speed
	_play_anim(clip, 0.05)


func trigger_special() -> void:
	if in_vehicle == null and (not swim.active or gifts.move == "Fly"):
		special.use()


func roar() -> void:
	reactions.emote("emote_roar")
	sound("power")
	get_tree().call_group("bystanders", "hear", global_position, ROAR_REACH)


func trigger_wave() -> void:
	if in_vehicle == null and not flight.active and not swim.active:
		var clip: String = gifts.get("wave", "emote_wave")
		if clip == "fan_show" and anim_player.has_animation(clip) and is_on_floor() and reactions.can_move():
			reactions.act(clip, 1.0, 0.2)
		else:
			reactions.emote("emote_wave")


func trigger_attack() -> void:
	if flight.active:
		flight.swoop()
	elif in_vehicle == null and not swim.active:
		reactions.ask(reactions.attack)


## Hops where the stick points, or straight back without it.
func trigger_dodge() -> void:
	if in_vehicle == null and not flight.active and not swim.active:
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
	if cab_vehicle != null:
		_cab_step(delta)
		return
	if in_vehicle != null:
		swim.active = false
		return
	if seated:
		if move_input.length_squared() > 0.025 or reactions.rank >= Reactions.Rank.HIT:
			stand_up()
		else:
			velocity = Vector3.ZERO
			_walk = Vector3.ZERO
			_play_anim("sit_bench", 0.15)
			return
	if gifts.move == "Fly" and flight.step(delta):
		_air = 0.0 if is_on_floor() else _air + delta
		return
	if climb.active():
		reactions.step(delta)
		climb.step(delta)
		_air = 0.0
		return
	if swim.step(delta):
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
	if gait in ["", "wade"]:  # up to the hips in water the arms come up
		gait = "wade" if swim.wade > 0.45 and _walk.length() > 0.4 and is_on_floor() else ""
	rest_clip = "block" if reactions.guarding else "fight_idle" if foe != null else "idle"
	var way := Vector3.ZERO if reactions.guarding else reactions.aim
	var rush: Vector3 = special.step(delta)
	if rush != Vector3.ZERO:
		if way != Vector3.ZERO:
			rush = rush.slerp(way, minf(1.0, delta * 2.0)).normalized() if rush.dot(way) > -0.9 else rush
		move(delta, rush, special.CHARGE)
		return
	watching = (foe.global_position - global_position).slide(Vector3.UP).normalized() if foe != null and way == Vector3.ZERO else Vector3.ZERO
	move(delta, way, (SPRINT_SPEED if sprint_held else (RUN_SPEED if move_input.length() > 0.6 else WALK_SPEED)) * (1.0 - 0.5 * swim.wade))
	_footsteps(delta)


func _footsteps(delta: float) -> void:
	var speed := _walk.length()
	if not is_on_floor() or speed < 0.8:
		return
	_step_timer -= delta * (speed / 4.2)
	if _step_timer <= 0.0:
		_step_timer = 0.36
		if swim.wade > 0.04:
			sound("step_wet", clampf(4.0 - speed, 0.0, 3.0))
		else:
			audio_mgr.step(global_position, speed)
