extends Node
## An officer who drives a vehicle round a loop of places. Slows in bends, stops for people and vehicles in front.

const CRUISE := 7.5  ## m/s
const LOOK := 7.0  ## metres ahead that must be free

var _users := preload("res://scripts/road_users.gd").new()
var vehicle: CharacterBody3D
var officer: CharacterBody3D
var route: Array[Vector3]
var vehicles: Array[CharacterBody3D]
var listener: Node3D  ## who hears the horn
var signals: RefCounted
var chasing := false
var target := Vector3.INF
var _next := 0
var _pace := 0.0
var _wait := 0.0
var _stuck := 0.0


func _ready() -> void:
	vehicle.patrolled = true
	officer.mount_vehicle(vehicle, vehicle.seat_driver, vehicle.get_drive_anim())


## Somebody takes the vehicle. The officer steps out on the far side and is not happy about it.
func give_up(world: Node3D) -> void:
	vehicle.patrolled = false
	vehicle.pursuit = false
	vehicle.throttle_input = 0.0
	vehicle.steer_input = 0.0
	vehicle.brake_input = false
	var out: Vector3 = vehicle.global_position - vehicle.global_basis.x * (vehicle.half_size.x + 0.8) + Vector3.UP * 0.2
	if officer.in_vehicle != null:
		officer.dismount_vehicle(world, out, vehicle.global_rotation.y)
	officer.home = out
	officer.reactions.struck.emit(vehicle.global_position)
	queue_free()


static func cruise_speed(speed: float, bend: float) -> float:
	return lerpf(speed, 3.0, clampf(absf(bend) / 0.7, 0.0, 1.0))


static func approach(pace: float, goal: float, delta: float) -> float:
	return move_toward(pace, goal, delta * (12.0 if goal < pace else 3.0))


func _physics_process(delta: float) -> void:
	var at := vehicle.global_position
	if officer.in_vehicle == null:
		return
	var following := target != Vector3.INF
	var way := (target if following else route[_next]) - at
	way.y = 0.0
	if not following and way.length() < 4.0:
		_next = (_next + 1) % route.size()
	var bend := wrapf(atan2(-way.x, -way.z) - vehicle.rotation.y, -PI, PI)
	var stop := 4.0 if listener.in_vehicle == null else 4.5
	var blocked := _blocked() or (following and way.length() < stop + _pace*_pace/30.0)
	if signals and not chasing:
		var front: Vector3 = at - vehicle.global_basis.z * vehicle.half_size.z
		var distance: float = signals.distance_to_stop(front,-vehicle.global_basis.z)
		blocked = blocked or distance < 1.1 + _pace*_pace/30.0
	var goal := 0.0 if blocked else cruise_speed(18.0 if chasing else CRUISE, bend)
	_pace = approach(_pace, goal, delta)
	vehicle.steer_input = clampf(bend * 2.2, -1.0, 1.0)
	vehicle.throttle_input = _pace / vehicle.data.top
	vehicle.brake_input = blocked
	_wait = _wait + delta if blocked else 0.0
	if _wait > 3.0:
		_wait = -3.0
		if listener.global_position.distance_to(at) < 25.0:
			vehicle.honk()
	# against a wall or a post: back off for a moment
	_stuck = _stuck + delta if not blocked and vehicle.get_real_velocity().length() < 0.4 else maxf(0.0, _stuck - delta)
	if _stuck > 2.0:
		vehicle.throttle_input = -0.4
		vehicle.steer_input *= -1.0
		if _stuck > 3.5:
			_stuck = 0.0


func _blocked() -> bool:
	for other: CharacterBody3D in _users.members(get_tree(), &"characters", vehicles):
		if (target != Vector3.INF and (other == listener or other == listener.in_vehicle)) or other == vehicle or other == officer or other.get("in_vehicle") != null:
			continue
		var gap := (other.global_position - vehicle.global_position) * vehicle.global_basis
		var wide: float = vehicle.half_size.x + (0.5 if not vehicles.has(other) else 1.0)
		if gap.z < 0.0 and gap.z > -vehicle.half_size.z - LOOK and absf(gap.x) < wide and absf(gap.y) < 2.0:
			return true
	return false
