extends Node3D
## Camera behind the target, or in the eyes of the hero (first person). The player turns it by dragging. It goes back
## behind the target by itself after a rest, moves in front of walls, and pulls back a little at speed.

const Island := preload("res://world/island.gd")
const WALLS := 1  ## collision layer that blocks the view
const RADIUS := 0.3
const PITCH_MIN := -1.0
const PITCH_MAX := 0.25
const PITCH_HOME := -0.24
const SWIPE := Vector2(0.0075, 0.005)  ## radians for each dp of finger travel
const LENS := 46.0  ## degrees from top to bottom. A phone is long, so this is already 85 degrees from side to side
const EYE_LENS := 54.0
const EYE_PITCH := 1.1
const REST := 1.6  ## seconds without a drag before the camera moves by itself

var target: CharacterBody3D
var camera: Camera3D
var rider: CharacterBody3D  ## whose eyes the first person view uses
var first := false
var yaw := 0.0
var pitch := PITCH_HOME
var arm := 4.8  ## metres from focus to camera now
var _distance := 4.8
var _height := 1.45
var _driving := false
var _yaw_goal := 0.0
var _pitch_goal := PITCH_HOME
var _zoom := 4.8  ## wanted arm length with no wall in the way
var _room := 100.0  ## free length found by the last wall check
var _rest := 0.0
var _focus := Vector3.ZERO
var _inside := false  ## a wall pushed the camera so close that the target is hidden
var fight := false  ## step aside and up, so the hero does not hide the opponent
var calm := false  ## a seated player controls the view without automatic recentering
var _aside := 0.0  ## 0 to 1
var _roll := 0.0
var _spread := 0.0
var _shake := 0.0  ## metres
var _probe := PhysicsShapeQueryParameters3D.new()


func set_first(on: bool) -> void:
	first = on
	camera.v_offset = 0.0 if first or not _driving else -0.4  # the wheels stay clear of the status strip
	_hide_target(false)
	rider.visible = not first
	reset_behind_target()


func set_calm(on: bool) -> void:
	calm = on
	_distance = 6.2 if on else 4.8


## The place of the eyes: above the feet on foot, above the seat in a vehicle.
func _eyes() -> Vector3:
	if _driving:
		return rider.get_global_transform_interpolated() * Vector3(0.0, 1.42, -0.12)
	return target.get_global_transform_interpolated() * Vector3(0.0, 1.56, -0.12)


func _look_out(delta: float) -> void:
	yaw = lerp_angle(yaw, _yaw_goal, _ease(30.0, delta))
	pitch = lerpf(pitch, _pitch_goal, _ease(30.0, delta))
	camera.fov = EYE_LENS + _spread * 5.0
	arm = 0.0
	global_position = _eyes()
	global_rotation = Vector3(pitch, yaw, _roll)


func _ready() -> void:
	# This rig moves every drawn frame, so the engine must not smooth it a second time.
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera = Camera3D.new()
	camera.near = 0.15
	camera.far = 260.0
	add_child(camera)
	camera.make_current()
	var ball := SphereShape3D.new()
	ball.radius = RADIUS
	_probe.shape = ball
	_probe.collision_mask = WALLS


func set_target(node: CharacterBody3D, distance: float, height: float, driving: bool) -> void:
	_hide_target(false)
	target = node
	_distance = distance
	_height = height
	_driving = driving
	camera.v_offset = -0.4 if driving and not first else 0.0  # the wheels stay clear of the status strip


func reset_behind_target() -> void:
	_yaw_goal = target.global_rotation.y
	_pitch_goal = 0.0 if first else PITCH_HOME
	_rest = 0.0


## A short shake when a blow lands.
func jolt(power: float) -> void:
	_shake = maxf(_shake, 0.025 + 0.02 * power)


## Turns the view by a finger movement in dp.
func look(swipe: Vector2) -> void:
	_yaw_goal -= swipe.x * SWIPE.x
	_pitch_goal = clampf(_pitch_goal - swipe.y * SWIPE.y, -EYE_PITCH if first else PITCH_MIN, EYE_PITCH if first else PITCH_MAX)
	_rest = REST


func _back() -> Vector3:
	return Vector3(sin(yaw) * cos(pitch), -sin(pitch), cos(yaw) * cos(pitch))


func _physics_process(_delta: float) -> void:
	if target == null:
		return
	if first:
		if not _driving and Vector2(target.velocity.x, target.velocity.z).length() < 0.3:
			target.rotation.y = yaw  # a standing hero faces where the player looks, so blows go there
		return
	_probe.transform = Transform3D(Basis.IDENTITY, target.global_position + Vector3.UP * _height)
	_probe.motion = _back() * _zoom
	_room = _zoom * get_world_3d().direct_space_state.cast_motion(_probe)[0]


func _process(delta: float) -> void:
	if target == null:
		return
	var place := target.get_global_transform_interpolated()
	var heading := place.basis.get_euler().y
	var speed := Vector2(target.velocity.x, target.velocity.z).length()

	var flying: bool = not _driving and rider != null and rider.flight.active
	var roll: float = clampf(-rider.flight.bank * 0.16, -deg_to_rad(8.0), deg_to_rad(8.0)) if flying else 0.0
	_roll = lerpf(_roll, roll, _ease(5.0, delta))
	_spread = lerpf(_spread, target.velocity.length() / 30.0 if flying else 0.0, _ease(3.0, delta))
	_rest -= delta
	if _rest <= 0.0:
		if calm:
			pass
		elif not _driving and first:
			pass  # only the finger turns the eyes
		elif flying:
			_yaw_goal = lerp_angle(_yaw_goal, heading, _ease(3.0, delta))
		elif not _driving:
			# Drift towards where the hero walks. Walking straight at the camera does not turn it.
			_yaw_goal += sin(heading - _yaw_goal) * speed * 0.12 * delta
		elif speed > 1.0:
			_yaw_goal = lerp_angle(_yaw_goal, heading, _ease(3.0, delta))
			_pitch_goal = lerpf(_pitch_goal, 0.0 if first else PITCH_HOME, _ease(1.5, delta))
	if first:
		_look_out(delta)
		return
	yaw = lerp_angle(yaw, _yaw_goal, _ease(22.0, delta))
	pitch = lerpf(pitch, _pitch_goal, _ease(22.0, delta))

	_aside = lerpf(_aside, 1.0 if fight and not _driving else 0.0, _ease(4.0, delta))
	if not _driving:
		camera.v_offset = -0.45 * _aside  # the feet stay clear of the status strip
	_zoom = lerpf(_zoom, _distance + minf(speed * 0.05, 1.2) + 2.0 * _spread, _ease(3.0, delta))
	camera.fov = LENS + (_zoom - _distance) * 3.0
	# Step in quickly in front of a wall, step back out slowly.
	arm = lerpf(arm, minf(_zoom, _room), _ease(30.0 if _room < arm else 4.0, delta))

	var focus := place.origin + Vector3.UP * _height
	if absf(focus.y - _focus.y) < 2.0:
		focus.y = lerpf(_focus.y, focus.y, _ease(12.0, delta))  # stairs and landings without a jolt
	_focus = focus
	_shake *= exp(-14.0 * delta)
	var time := Time.get_ticks_msec() * 0.001
	focus += Vector3(cos(yaw) * 0.95, 0.3, -sin(yaw) * 0.95) * _aside * minf(1.0, arm / _distance)
	global_position = focus + _back() * arm + Vector3(sin(time * 71.0), sin(time * 93.0), 0.0) * _shake
	global_position.y = maxf(global_position.y, Island.water(global_position) + 0.4)  # never under the surface
	global_rotation = Vector3(pitch, yaw, _roll)
	_hide_target(arm < 0.9)


func _hide_target(inside: bool) -> void:
	if inside != _inside:
		_inside = inside
		target.visible = not inside


## How far to move towards a goal this frame. The same at any frame rate.
func _ease(rate: float, delta: float) -> float:
	return 1.0 - exp(-rate * delta)
