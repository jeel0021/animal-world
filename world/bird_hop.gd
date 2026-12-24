extends RefCounted
## A bird in the street spreads its wings, flies over the roofs to another pavement and walks on.
## It leaves because it wants to, or because something frightened it. Its tail only shows while the wings are open.

const SPEED := 10.0
const REST := 6.0 / 24.0  ## the crouch before the feet leave the ground
const TOUCH := 11.0 / 24.0  ## the feet meet the ground at this moment of the landing clip
const FOLD := 21.0 / 24.0  ## and here the wings are closed again
const HEIGHTS := [9.0, 15.0, 24.0]  ## metres over the higher end, the first free one is taken

var body: CharacterBody3D
var goal: Vector3
var path: Array[Vector3]
var _from: Vector3
var _top := 0.0
var _long := 1.0  # seconds in the air
var _time := -REST
var _down := -1.0  # seconds since the feet touched, or -1
var _beat := 0.0
var _mesh: MeshInstance3D
var _wings := -1


## The way over the roofs, or null when every height is blocked.
static func plan(who: CharacterBody3D, route: Array[Vector3], space: PhysicsDirectSpaceState3D) -> RefCounted:
	var hop: RefCounted = new()
	hop.body = who
	hop.path = route
	hop.goal = route[0]
	hop._from = who.global_position
	hop._long = 2.6 + hop._from.distance_to(hop.goal) / SPEED
	var probe := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = 0.9
	probe.shape = ball
	probe.collision_mask = 1 | preload("res://world/overhead.gd").LAYER
	for top: float in HEIGHTS:
		hop._top = top
		if hop._free(probe, space):
			return hop
	return null


func _free(probe: PhysicsShapeQueryParameters3D, space: PhysicsDirectSpaceState3D) -> bool:
	var last := _at(0.0) + Vector3.UP * 1.5
	for i in range(1, 17):
		var next := _at(i / 16.0) + Vector3.UP * 1.5
		probe.transform.origin = last
		probe.motion = next - last
		if space.cast_motion(probe)[0] < 1.0:
			return false
		last = next
	return true


func _at(u: float) -> Vector3:
	var at := _from.lerp(goal, smoothstep(0.0, 1.0, u))
	at.y += _top * smoothstep(0.0, 0.4, u) * (1.0 - smoothstep(0.5, 1.0, u))
	return at


func start() -> void:
	_mesh = body.char_instance.find_children("*", "MeshInstance3D", true, false)[0]
	_wings = _mesh.find_blend_shape_by_name("Wings")
	body.reactions.stop()
	body.upper.stop()
	body._walk = Vector3.ZERO
	body.velocity = Vector3.ZERO
	body.play_once("fly_takeoff", 0.1, 1.0)
	body.sound("wing", 4.0)


func _open(amount: float) -> void:
	if _wings >= 0:
		_mesh.set_blend_shape_value(_wings, smoothstep(0.0, 1.0, amount))


## Moves the bird. False when it stands on its feet again.
func step(delta: float) -> bool:
	if body.reactions.rank >= body.Reactions.Rank.HIT:
		stop()
		return false
	if _down >= 0.0:
		_down += delta
		_open((FOLD - TOUCH - _down) * 24.0 / 5.0)
		if _down < FOLD - TOUCH:
			return true
		stop()
		return false
	_time += delta
	_open((_time + REST) * 8.0)
	var way := goal - _from
	var turn := wrapf(atan2(-way.x, -way.z) - body.rotation.y, -PI, PI)
	body.rotation.y += turn * minf(1.0, delta * 5.0)
	if _time < 0.0:
		return true
	body._col.disabled = true
	var before := body.global_position
	body.global_position = _at(minf(_time / _long, 1.0))
	body.velocity = (body.global_position - before) / delta
	var clip := "fly_glide"
	if _long - _time < TOUCH:
		clip = "fly_land"
	elif _time < 0.08:
		clip = "fly_takeoff"
	elif body.velocity.y > 1.0:
		clip = "fly_climb"
	elif body.velocity.y > -1.5 or _long - _time < 1.6:
		clip = "fly_flap"
	if clip != body._current_anim:
		body._play_anim(clip, 0.18)
	var beats: bool = clip in ["fly_flap", "fly_climb"]
	body.anim_player.speed_scale = body.gifts.get("beat", 1.0) if beats else 1.0
	_beat -= delta
	if beats and _beat <= 0.0:
		body.sound("wing", 9.0)
		_beat = body.anim_player.current_animation_length / body.anim_player.speed_scale
	if _time >= _long:
		_down = 0.0
		body._col.disabled = false
		body.velocity = Vector3.ZERO
		body.landed_from_climb(Vector3.ZERO)
		body.sound("land", 6.0)
	return true


## Also in the middle of the air, when a blow or the game itself ends the flight.
func stop() -> void:
	_open(0.0)
	body._col.disabled = false
	body.velocity = Vector3.ZERO
	body.anim_player.speed_scale = 1.0
	body._current_anim = ""
	body.air = null
