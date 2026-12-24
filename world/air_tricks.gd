extends RefCounted
## Only sample the driven vehicle, and only probe the wheels during a jump.
var launch := Vector3.ZERO
var flying := false
var _armed := false
var _seconds := 0.0
var _peak := 0.0
var _trick := false
var _free := false
var _clean := true
var _clock := 0.0
var _recent := {}
var _ray := PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.DOWN, 1)


func reset(player: CharacterBody3D) -> void:
	_grip(player)
	_armed = false
	flying = false
	_seconds = 0.0
	_trick = false
	_clean = true


func _grip(player: CharacterBody3D) -> void:
	if _free:
		_free = false
		var bike: CharacterBody3D = player.in_vehicle
		if bike != null:
			player.contact.hold(bike.model, bike.turner_rest)
			player._play_anim(bike.get_drive_anim(), 0.06)


func _clearance(v: CharacterBody3D) -> float:
	var radius: float = v.data.wheel * (v.Upgrades.GROW if v.upgrades.monster else 1.0)
	var gap := INF
	var space := v.get_world_3d().direct_space_state
	for wheel: Node3D in v._wheels:
		var hub := wheel.global_position
		_ray.from = hub + Vector3.UP * 0.4
		_ray.to = hub + Vector3.DOWN * 6
		var hit := space.intersect_ray(_ray)
		if hit and hit.normal.y > 0.6:
			gap = minf(gap, hub.y - radius - hit.position.y)
	return gap


func update(player: CharacterBody3D, v: CharacterBody3D, delta: float) -> Dictionary:
	_clock += delta
	if v == null:
		return {}
	if v.is_on_floor() and not flying:
		_armed = true
		launch = v.global_position
		return {}
	if not _armed:
		return {}
	var gap := _clearance(v)
	if v.is_on_floor() or gap <= 0.04:
		if not flying:
			launch = v.global_position
			return {}
		var clean: bool = _clean and not v.is_on_wall() and not v.is_on_ceiling() and gap < 0.35
		clean = clean and v.model.global_basis.y.y > 0.7 and (v.is_on_floor() or v.velocity.y <= 0)
		var result := _landing(v.global_position) if clean else {}
		reset(player)
		return result
	if not flying:
		flying = true
		_peak = launch.y
	_peak = maxf(_peak, v.global_position.y)
	_seconds += delta
	_clean = _clean and not v.is_on_wall() and not v.is_on_ceiling()
	if v.vehicle_kind == "motorcycle":
		if gap < 0.35 + maxf(0, -v.velocity.y) * 0.15:
			_grip(player)
		elif not _trick and _seconds >= 0.12 and v.velocity.y > -2.5:
			var clip := "bike_trick_up"
			if absf(v.steer_input) > 0.25:
				clip = "bike_trick_side" if v.steer_input < 0 else "bike_cheer"
			_trick = true
			_free = true
			player.contact.let_go()
			player._play_anim(clip, 0.06)
	return {}


func _landing(at: Vector3) -> Dictionary:
	var length := Vector2(at.x - launch.x, at.z - launch.z).length()
	var points := (10 if _seconds > 1.00001 else 0) + (5 if _trick and _seconds > 0.35 else 0)
	for ramp: Vector3 in _recent.keys():
		if _clock - _recent[ramp] >= 20.0 - 0.00001:
			_recent.erase(ramp)
		elif launch.distance_squared_to(ramp) < 100:
			points = 0
	if points:
		_recent[launch] = _clock
	return {"points": points, "length": length, "height": _peak - launch.y, "trick": _trick}
