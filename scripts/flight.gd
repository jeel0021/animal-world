extends RefCounted
## One continuous flight between take-off and touch-down. Body velocity survives
## turns, collisions and landing. Only the model rolls, never the capsule.

const Island := preload("res://world/island.gd")
const STALL := 5.0
const LIMIT := 150.0
const RISING := 9.0  ## seconds of flying ahead until the bird has its full speed
const FULL := 1.8  ## full speed, as a share of the speed it starts with
const SPRINT := 2.2
const DIVE := 2.5
const FASTEST := 46.0
const GRAVITY := 18.0
const WET := 0.3  ## the feet go this deep before a bird closes its wings and swims
const AIR := preload("res://world/overhead.gd").LAYER

var body: CharacterBody3D
var active := false
var bank := 0.0
var strength := 1.0
var pace := 0.0  ## 0 to 1, grows while the bird flies ahead
var _time := 0.0
var _beat := 0.0
var _attack := 0.0
var folded := false
var _tired := false
var _takeoff := false
var _flare := false
var _landing := false
var _mesh: MeshInstance3D
var _wings := -1
var _fan := -1
var _open := 0.0
var _ground := PhysicsRayQueryParameters3D.new()


func bind_body(actor: CharacterBody3D) -> void:
	body = actor
	_mesh = body.char_instance.find_children("*", "MeshInstance3D", true, false)[0]
	_wings = _mesh.find_blend_shape_by_name("Wings")
	_fan = _mesh.find_blend_shape_by_name("Fan")
	_ground.collision_mask = 1
	_open = 0.0


func unfold() -> void:
	if folded:
		toggle()


func toggle() -> void:
	if active and not folded:
		folded = true
		_attack = 0.0
		return
	if not body.reactions.can_move() or (body.is_on_floor() and strength < 0.05):
		return
	_finish_landing()
	if body.swim.active:
		body.swim.leave()
		body.velocity.y = body.swim.START
		body.sound("splash", 4.0)
	body.reactions.stop()
	body._walk = Vector3.ZERO
	body.upper.stop()
	body.reactions.guarding = false
	body.collision_mask |= AIR
	active = true
	folded = false
	pace = 0.0
	_flare = false
	_tired = strength < 0.05
	_takeoff = body.is_on_floor()
	_time = 0.0
	_beat = 0.0
	if _takeoff:
		_time = -6.0 / 24.0
		body.play_once("fly_takeoff", 0.05, 1.0)
		body.velocity.y = 0.0
	else:
		body.velocity.y = maxf(body.velocity.y, -6.0)


func _finish_landing() -> void:
	if _landing:
		_landing = false
		body.gait = ""
		_open = 0.0
		if _wings >= 0:
			_mesh.set_blend_shape_value(_wings, 0.0)


func stop() -> void:
	_finish_landing()
	_display_fan(0.0)
	if not active:
		return
	active = false
	_open = 0.0
	if _wings >= 0:
		_mesh.set_blend_shape_value(_wings, 0.0)
	bank = 0.0
	_attack = 0.0
	body.collision_mask &= ~AIR
	body._walk = body.velocity.slide(Vector3.UP).limit_length(body.SPRINT_SPEED)
	body._was_on_floor = body.is_on_floor()
	body.visual_root.rotation.z = 0.0
	body.anim_player.speed_scale = 1.0
	if body.audio_mgr != null:
		body.audio_mgr.engines.wind(0.0)


func swoop() -> void:
	if not folded and body.velocity.y < -1.0 and _attack <= 0.0:
		_attack = 0.48
		body.sound("wing")


func _feathers(delta: float) -> void:
	var player: AnimationPlayer = body.anim_player
	var frame := player.current_animation_position * 24.0 if player.is_playing() else 0.0
	if _landing and (player.current_animation != "fly_land" or frame >= 21.0):
		_finish_landing()
	if _landing:
		_open = clampf((21.0 - frame) / 5.0, 0.0, 1.0)
	elif active and _takeoff and not folded and _time < 0.0:
		_open = clampf((frame - 1.0) / 3.0, 0.0, 1.0)
	else:
		_open = move_toward(_open, 1.0 if active and (not folded or _flare) else 0.0, delta * 4.0)
	if _wings >= 0:
		_mesh.set_blend_shape_value(_wings, smoothstep(0.0, 1.0, _open))
	if _fan >= 0:
		var fan := 0.0
		if player.current_animation == "fan_show":
			fan = smoothstep(0.0, 18.0, frame) * (1.0 - smoothstep(53.0, 72.0, frame))
		_display_fan(fan)


func _display_fan(amount: float) -> void:
	if _fan >= 0:
		_mesh.set_blend_shape_value(_fan, amount)


## Start the turn more than a full dive turn radius before the edge.
func _steer(way: Vector3, speed: float, dt: float) -> void:
	var at := body.global_position
	var low := Island.origin
	var high := low + Vector2(Island.wide - 1, Island.deep - 1) * Island.step
	if Island.wide > 0:
		var safe := Vector3(clampf(at.x, low.x + 85.0, high.x - 85.0), at.y, clampf(at.z, low.y + 85.0, high.y - 85.0))
		if safe != at:
			way = (way + (safe - at) * 0.15).normalized()
	var turn := 0.0
	if way != Vector3.ZERO:
		var error := angle_difference(body.rotation.y, atan2(-way.x, -way.z))
		var rate := minf(2.8, 26.0 / maxf(speed, 1.0))
		turn = clampf(error * 4.0, -rate, rate)
		body.rotation.y += turn * dt
	bank = lerpf(bank, -atan(turn * speed / GRAVITY), 1.0 - exp(-6.0 * dt))
	# The bank clips already roll the torso by 28 degrees.
	body.visual_root.rotation.z = bank * 0.42


## Lift grows with airspeed squared. Below stall, beating the wings supplies
## the missing lift. A tired bird trades height for speed until it recovers.
func _fly(dt: float, pitch: float, throttle: float, speed: float, height: float) -> void:
	var cruise: float = body.gifts.get("cruise", 14.0)
	var climb: bool = body.jump_held or (_takeoff and _time < 0.42)
	var dive := 0.0 if climb else clampf(-pitch * 1.5, 0.0, 1.0)
	if throttle < 0.5 or folded or _tired:
		pace = maxf(0.0, pace - dt / 6.0)
	elif absf(bank) > 0.6:
		pace = maxf(0.0, pace - dt / 20.0)
	else:
		pace = minf(1.0, pace + dt / RISING)
	var target := cruise * (SPRINT if body.sprint_held else lerpf(1.0, FULL, pace)) * throttle
	if _tired:
		target = cruise
		climb = false
	var rise := 7.0 if climb else pitch * 14.0
	if _tired:
		rise = minf(rise, -0.85)
	if dive > 0.0:
		rise = -18.0 * dive
		target = lerpf(target, maxf(target, cruise * DIVE), dive * throttle)
	# With the stick free the wings carry on and lose speed slowly.
	speed = maxf(0.0, speed + clampf((target - speed) * 1.5, -2.5 if throttle < 0.1 else -8.0, 9.0) * dt)
	var lift := GRAVITY * minf(1.0, speed * speed / (STALL * STALL))
	var stroke := fmod(_time, body.gifts.get("glide", 3.0) + 0.75) < 0.75
	var needs_lift: bool = climb or rise > 0.3 or speed < STALL or target - speed > 0.6 or body.sprint_held
	var powered := not folded and not _tired and dive == 0.0 and (needs_lift or (stroke and absf(bank) < 0.26))
	if powered:
		strength = maxf(0.0, strength - dt / 75.0)
		_tired = strength <= 0.0
	else:
		strength = minf(1.0, strength + dt / 40.0)
		_tired = _tired and strength < 0.2
	var correction := clampf((rise - body.velocity.y) * 5.0, -18.0, 16.0)
	var flap := GRAVITY - lift if powered else 0.0
	var vertical := body.velocity.y + (lift + flap + correction - GRAVITY) * dt
	if _tired:
		vertical = maxf(-1.5, vertical)
	if folded:
		vertical = body.velocity.y - GRAVITY * dt
		speed = maxf(0.0, speed - 5.0 * dt)
	var room := LIMIT - height
	vertical = minf(vertical, maxf(-10.0, room * 2.5))
	_flare = false
	if vertical < 0.0:
		_ground.from = body.global_position + Vector3.UP * 0.05
		_ground.to = body.global_position + Vector3.DOWN * 12.0
		var hit := body.get_world_3d().direct_space_state.intersect_ray(_ground)
		var under := Island.water(body.global_position) - WET
		if hit:
			under = maxf(under, hit.position.y)
		if body.global_position.y - under < 12.0:
			var gap := body.global_position.y - under
			vertical = maxf(vertical, -1.1 - maxf(0.0, gap) * 2.5)
			# Integrate dh/dt = -(1.1 + 2.5h) back from frame 11 at contact.
			_flare = gap <= 0.44 * (exp(2.5 * 11.0 / 24.0) - 1.0) and vertical < -0.5
			if gap < 8.0:
				speed = move_toward(speed, minf(speed, 7.0 + gap * 3.5), 40.0 * dt)
	body.velocity = (-body.global_basis.z * speed + Vector3.UP * vertical).limit_length(FASTEST)
	_pose(powered, dt)


func _pose(powered: bool, dt: float) -> void:
	var speed := body.velocity.length()
	var player: AnimationPlayer = body.anim_player
	var clip := "fly_flap" if powered else "fly_glide"
	if _flare:
		clip = "fly_land"
	elif folded:
		clip = "leap_air"
	elif _takeoff and _time < 8.0 / 24.0:
		clip = "fly_takeoff"
	elif body.velocity.y < -4.0:
		clip = "fly_dive"
	elif absf(bank) > 0.26:
		clip = "fly_bank_l" if bank < 0.0 else "fly_bank_r"
	elif body.velocity.y > 1.0:
		clip = "fly_climb"
	elif speed < STALL:
		clip = "fly_hover"
	body._play_anim(clip, 0.16)
	var beat: float = body.gifts.get("beat", 1.0)
	player.speed_scale = beat if clip in ["fly_flap", "fly_climb", "fly_hover"] else 1.0
	_beat -= dt
	if clip in ["fly_flap", "fly_climb", "fly_hover", "fly_takeoff"] and _beat <= 0.0:
		body.sound("wing", 5.0)
		_beat = player.get_animation(clip).length / player.speed_scale
	if body.audio_mgr != null:
		body.audio_mgr.engines.wind(speed)


func step(delta: float) -> bool:
	_feathers(delta)
	if not active:
		if body.is_on_floor() or body.swim.active:
			strength = minf(1.0, strength + delta / 12.0)
		return false
	if body.reactions.rank >= body.Reactions.Rank.HIT:
		stop()
		return false
	body.reactions.step(delta)
	var crouching := _time < 0.0
	_time += delta
	if crouching and not folded:
		if _time < 0.0:
			return true
		body.velocity.y = body.gifts.get("launch", 6.0)
	var rig: Node = body.camera_ref.get_parent()
	var pitch: float = rig.pitch - (0.0 if rig.first else rig.PITCH_HOME)
	pitch = signf(pitch) * maxf(0.0, absf(pitch) - 0.06)
	var speed := body.velocity.slide(Vector3.UP).length()
	var at := body.global_position
	_steer(body._stick_way(), speed, delta)
	_fly(delta, pitch, minf(body.move_input.length(), 1.0), speed, at.y - Island.height(at.x, at.z))
	if _attack > 0.0:
		_attack -= delta
		if body.velocity.y < 0.0 and body.reactions.swoop():
			_attack = 0.0
	body.move_and_slide()
	if body.velocity.y <= 0.0 and body.global_position.y < Island.water(body.global_position) - WET:
		stop()
		_open = 1.0  # the wings close in the water
		body.swim.start()
		return true
	if body.is_on_floor():
		stop()
		body.landed_from_climb(body._walk)
		body.sound("land", 3.0)
		_landing = true
		_open = 1.0
		body.gait = "fly_land"
		body.play_once("fly_land", 0.04, 1.0, 11.0 / 24.0)
		_feathers(0.0)
	return true
