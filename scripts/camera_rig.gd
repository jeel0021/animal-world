extends Node3D
## Third-person camera. The player turns it by dragging. It goes back behind the target by itself after a rest,
## moves in front of walls, and pulls back at speed.

const WALLS := 1  ## collision layer that blocks the view
const RADIUS := 0.3
const PITCH_MIN := -1.0
const PITCH_MAX := 0.25
const PITCH_HOME := -0.24
const SWIPE := Vector2(0.0075, 0.005)  ## radians for each dp of finger travel
const REST := 1.6  ## seconds without a drag before the camera moves by itself

var target: CharacterBody3D
var camera: Camera3D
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
var _probe := PhysicsShapeQueryParameters3D.new()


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
	camera.v_offset = -0.4 if driving else 0.0  # the wheels stay clear of the status strip


func reset_behind_target() -> void:
	_yaw_goal = target.global_rotation.y
	_pitch_goal = PITCH_HOME
	_rest = 0.0


## Turns the view by a finger movement in dp.
func look(swipe: Vector2) -> void:
	_yaw_goal -= swipe.x * SWIPE.x
	_pitch_goal = clampf(_pitch_goal - swipe.y * SWIPE.y, PITCH_MIN, PITCH_MAX)
	_rest = REST


func _back() -> Vector3:
	return Vector3(sin(yaw) * cos(pitch), -sin(pitch), cos(yaw) * cos(pitch))


func _physics_process(_delta: float) -> void:
	if target == null:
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

	_rest -= delta
	if _rest <= 0.0:
		if not _driving:
			# Drift towards where the hero walks. Walking straight at the camera does not turn it.
			_yaw_goal += sin(heading - _yaw_goal) * speed * 0.12 * delta
		elif speed > 1.0:
			_yaw_goal = lerp_angle(_yaw_goal, heading, _ease(3.0, delta))
			_pitch_goal = lerpf(_pitch_goal, PITCH_HOME, _ease(1.5, delta))
	yaw = lerp_angle(yaw, _yaw_goal, _ease(22.0, delta))
	pitch = lerpf(pitch, _pitch_goal, _ease(22.0, delta))

	_zoom = lerpf(_zoom, _distance + minf(speed * 0.07, 2.4), _ease(3.0, delta))
	camera.fov = 66.0 + (_zoom - _distance) * 4.0
	# Step in quickly in front of a wall, step back out slowly.
	arm = lerpf(arm, minf(_zoom, _room), _ease(30.0 if _room < arm else 4.0, delta))

	var focus := place.origin + Vector3.UP * _height
	if absf(focus.y - _focus.y) < 2.0:
		focus.y = lerpf(_focus.y, focus.y, _ease(12.0, delta))  # stairs and landings without a jolt
	_focus = focus
	global_position = focus + _back() * arm
	global_rotation = Vector3(pitch, yaw, 0.0)
	_hide_target(arm < 0.9)


func _hide_target(inside: bool) -> void:
	if inside != _inside:
		_inside = inside
		target.visible = not inside


## How far to move towards a goal this frame. The same at any frame rate.
func _ease(rate: float, delta: float) -> float:
	return 1.0 - exp(-rate * delta)
