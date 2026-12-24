extends RefCounted
## Parkour: finds an edge in front of a body and takes the body over it or up onto it.
## Up to STEP a runner hops, up to LOW it is a vault or a low climb, up to the reach of the animal the hands pull the body up.

const WALLS := 1
const STEP := 0.5
const LOW := 1.25
const PAST := 0.46  ## the climbing clips end with the feet this far behind the edge
const HANG := 0.75  ## and begin with the feet this far in front of where they end
const RAIL := 1.0  ## edge height the vault clip is made for
const THIN := 0.95  ## an edge with free ground this far behind it can be vaulted

var body: CharacterBody3D
var _from := Vector3.ZERO
var _to := Vector3.ZERO
var _top := 0.0
var _way := Vector3.ZERO
var _time := 0.0
var _length := 0.0
var _speed := 0.0  # carried on after a vault
var _over := false
var _room := PhysicsShapeQueryParameters3D.new()


func _init() -> void:
	var shape := CapsuleShape3D.new()
	shape.radius = 0.3
	shape.height = 1.6
	_room.shape = shape
	_room.collision_mask = WALLS


func active() -> bool:
	return _length > 0.0


func cancel() -> void:
	_length = 0.0
	body.visual_root.position = Vector3.ZERO


## way is flat and one unit long. high also allows pulling up by the hands. Returns false when there is nothing to climb.
func start(way: Vector3, speed: float, high: bool) -> bool:
	var feet := body.global_position
	var wall := _wall(feet, way, 0.75 + speed * 0.1)
	if wall.is_empty():
		return false
	_way = -Vector3(wall.normal.x, 0.0, wall.normal.z).normalized()
	var edge: Vector3 = wall.position + _way * 0.2
	var most: float = body.gifts.climb
	var over := _ray(Vector3(feet.x, feet.y + most + 0.2, feet.z), Vector3(edge.x, feet.y + most + 0.2, edge.z))
	var top := _ray(Vector3(edge.x, feet.y + most + 0.2, edge.z), Vector3(edge.x, feet.y + 0.2, edge.z))
	if not over.is_empty() or top.is_empty() or top.normal.y < 0.8:
		return false
	_top = top.position.y
	var height := _top - feet.y
	if height > (most if high else LOW) or not _ray(feet + Vector3.UP, Vector3(feet.x, _top + 1.0, feet.z)).is_empty():
		return false
	if height <= STEP:
		if speed > 2.0 and body.is_on_floor():
			body.velocity.y = sqrt(2.0 * body.GRAVITY * (height + 0.12))
		return false
	var behind := Vector3(edge.x, 0.0, edge.z) + _way * THIN
	var ground := _ray(Vector3(behind.x, _top + 0.4, behind.z), Vector3(behind.x, feet.y - 1.2, behind.z))
	_over = height <= LOW and speed > 2.6 and not ground.is_empty() and ground.position.y < _top - 0.4 and _free(ground.position)
	_to = ground.position if _over else Vector3(edge.x, _top, edge.z) + _way * (PAST - 0.2)
	if not _over and not _free(_to):
		return false
	_from = feet
	_speed = speed if _over else 0.0
	_time = 0.0
	_length = clampf(2.1 / maxf(speed, 1.0), 0.32, 0.5) if _over else 0.45 if height <= LOW else 0.85
	body.rotation.y = atan2(-_way.x, -_way.z)
	body.sound("grab")
	body.reactions.climb("vault" if _over else "climb_low" if height <= LOW else "climb_up", _length)
	return true


## Moves the body for one physics step.
func step(delta: float) -> void:
	_time += delta
	var t := minf(1.0, _time / _length)
	var at := _from.lerp(_to, t)
	if _over:
		at.y += (_top - _from.y - RAIL) * 4.0 * t * (1.0 - t)  # the clip itself lifts the body over a rail of 1 m
	else:  # first up along the wall, then onto it
		at = _from.lerp(_to, smoothstep(0.55, 1.0, t))
		at.y = lerpf(_from.y, _to.y, smoothstep(0.0, 0.75, t))
	body.velocity = (at - body.global_position) / delta
	body.global_position = at
	if not _over:  # the clip holds the hands on the edge while the body moves up
		var seen := (_from + _way * HANG).lerp(_to, smoothstep(0.0, 0.2, t))
		seen.y = _to.y
		body.visual_root.position = (seen - at) * body.global_basis
	if t >= 1.0:
		cancel()
		body.velocity = _way * _speed
		body.landed_from_climb(_way * _speed)


func _ray(from: Vector3, to: Vector3) -> Dictionary:
	return body.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, WALLS))


## The nearest steep face ahead, felt at four heights.
func _wall(feet: Vector3, way: Vector3, reach: float) -> Dictionary:
	var best := {}
	var near := INF
	for height: float in [0.3, 0.85, 1.45, 2.0]:
		var from := feet + Vector3.UP * height
		var found := _ray(from, from + way * reach)
		if not found.is_empty() and absf(found.normal.y) < 0.35 and way.dot(found.normal) < -0.5 and from.distance_to(found.position) < near:
			best = found
			near = from.distance_to(found.position)
	return best


func _free(at: Vector3) -> bool:
	_room.transform = Transform3D(Basis.IDENTITY, at + Vector3.UP * 0.9)
	return body.get_world_3d().direct_space_state.intersect_shape(_room, 1).is_empty()
