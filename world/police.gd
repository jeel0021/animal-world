extends RefCounted
## Police respond only to witnessed incidents. A lost target leaves a last
## known position, never a live position through buildings.
const Patrol := preload("res://scripts/patrol.gd")
const Island := preload("res://world/island.gd")
const Ground := preload("res://world/old_city.gd")
const FADE := 12.0
const INTERVAL := .2
var level := 0
var _game: Node3D
var _backup: Node
var _foot: Array[CharacterBody3D] = []
var _dispatch_in := 0.0
var _posts: Array[Vector3] = []
var _lost := 0.0
var _held := 0.0
var _cooldown := 0.0
var _next := 0.0
var _known := Vector3.INF
var _returning := false

func build(game: Node3D, bumps: Node) -> void:
	_game = game
	game.witnessed_red_light.connect(report)
	game.player.reactions.landed_blow.connect(_fight)
	bumps.person_hit.connect(_impact)
	# No station markers in the current map. Use the patrol base and the
	# city's road arrival until the map supplies named police posts.
	for place: Array in game.island.data.places:
		if "police" in str(place[0]).to_lower():
			_posts.append(Vector3(place[4],0,place[5]))
	if _posts.is_empty():
		_posts.append(Ground.PATROL[0])
		for place: Array in game.island.data.places:
			if place[0]=="Suryanagar":
				_posts.append(Vector3(place[4],0,place[5]))

func units() -> Array:
	var active := []
	if _game.patrol != null:
		active.append(_game.patrol)
	if _backup != null:
		active.append(_backup)
	return active

func _clear(observer: CharacterBody3D, at: Vector3, reach: float) -> bool:
	var eye := observer.global_position + Vector3.UP*1.45
	if eye.distance_squared_to(at)>reach*reach:
		return false
	var ignore: Array[RID] = [observer.get_rid()]
	if _game.active_vehicle != null:
		ignore.append(_game.active_vehicle.get_rid())
	var sight := PhysicsRayQueryParameters3D.create(eye,at+Vector3.UP,1|4,ignore)
	return _game.get_world_3d().direct_space_state.intersect_ray(sight).is_empty()

func sees(at: Vector3, reach := 55.0) -> bool:
	for unit in units():
		if _clear(unit.vehicle if unit.officer.in_vehicle else unit.officer,at,reach):
			return true
	for cop in _foot:
		if cop.visible and _clear(cop,at,reach):
			return true
	return false

func _impact(vehicle: CharacterBody3D, _at: Vector3) -> void:
	if vehicle == _game.active_vehicle:
		incident(vehicle.global_position)

func _fight(at: Vector3) -> void:
	if _cooldown<=0 and sees(at,24):
		report(at)

func incident(_at: Vector3) -> void:
	if _cooldown<=0 and _game.active_vehicle != null and sees(_game.active_vehicle.global_position):
		report(_game.active_vehicle.global_position)

func report(at: Vector3) -> void:
	if _returning or _cooldown>0:
		return
	level = mini(3,level+1)
	_cooldown = .85
	_lost = 0
	_held = 0
	_next = 0
	_known = at

func taken(car: CharacterBody3D) -> void:
	for unit in units():
		if unit.vehicle != car:
			continue
		var cop: CharacterBody3D = unit.officer
		_game.people.append(cop)
		_dispatch_in = 5.0
		_foot.append(cop)
		unit.give_up(_game)
		if unit == _backup:
			_backup = null
		else:
			_game.patrol = null
		return

func _dispatch(at: Vector3) -> Node:
	if _dispatch_in>0:
		return null
	_dispatch_in = 2.0
	var ahead: Vector3 = -_game.cam_rig.camera.global_basis.z
	ahead.y = 0
	# Prefer an approach behind the camera. The hand-built Old City
	# block has its own patrol route instead of baked traffic lanes.
	var origin := Vector3.INF
	var best := INF
	var desired := at-ahead.normalized()*36
	var key: Vector2i = _game.traffic._cell(at)
	for x in range(-1,2):
		for z in range(-1,2):
			for sample: Array in _game.traffic._cells.get(key+Vector2i(x,z),[]):
				var p: Vector3 = sample[0].points[sample[1]]
				if p.distance_squared_to(at)<24*24 or p.distance_squared_to(at)>65*65:
					continue
				if p.distance_squared_to(desired)<best:
					origin = p
					best = p.distance_squared_to(desired)
	for p in Ground.PATROL:
		if p.distance_squared_to(at)>=24*24 and p.distance_squared_to(at)<65*65 and p.distance_squared_to(desired)<best:
			origin = p
			best = p.distance_squared_to(desired)
	if origin==Vector3.INF:
		origin = desired
	var turn := atan2(origin.x-at.x,origin.z-at.z)
	var pos: Vector3 = _game._free_place(origin,turn,Vector3(1.75,1.85,3.9),null)
	pos.y = _game._ground_at(pos,at.y)+.18
	if Island.drowning(pos) or absf(pos.y-at.y)>6:
		return null
	var unit := Patrol.new()
	unit.vehicle = _game._create_vehicle("police_car",pos,turn)
	unit.officer = _game._add_person("Relief","Lion",true,pos,turn)
	_game.crowd.register_cost(unit.officer)
	unit.listener = _game.player
	unit.vehicles = _game.vehicles
	unit.signals = _game.island.signals
	unit.route = Ground.PATROL
	_game.add_child(unit)
	return unit

func _release() -> void:
	if _backup == null:
		return
	var unit := _backup
	_backup = null
	unit.set_physics_process(false)
	_game._forget_vehicle(unit.vehicle)
	if _game.player.foe == unit.officer:
		_game.player.foe = null
	_game.crowd._cost.erase(unit.officer)
	unit.officer.queue_free()
	unit.vehicle.queue_free()
	unit.queue_free()

func _follow(unit: Node, at: Vector3, walking: bool) -> void:
	var car: CharacterBody3D = unit.vehicle
	var cop: CharacterBody3D = unit.officer
	unit.chasing = level>=2
	car.pursuit = unit.chasing
	unit.target = _known if level else Vector3.INF
	if cop.in_vehicle and walking and level and car.global_position.distance_to(at)<6 and car.velocity.length()<1:
		var exit: Vector3 = car.global_position + car.global_basis.x*(car.half_size.x+.75)
		cop.dismount_vehicle(_game,_game._free_place(exit,car.rotation.y,Vector3(.7,1.7,.7),cop),car.rotation.y)
		car.stand_still()
		car.throttle_input = 0
		car.brake_input = true
	if cop.in_vehicle == null:
		cop.watching = (_known-cop.global_position).normalized() if level else Vector3.ZERO
		var return_to_car := not walking or level==0 or cop.global_position.distance_to(at)>14
		cop.home = car.global_position if return_to_car else _known
		if return_to_car and cop.global_position.distance_to(car.global_position)<3.5:
			cop.mount_vehicle(car,car.seat_driver,car.get_drive_anim())

func _boxed(car: CharacterBody3D) -> bool:
	var way := car.global_basis.z * 1.6
	return car.test_move(car.global_transform,way) and car.test_move(car.global_transform,-way)

func _caught(at: Vector3, car: CharacterBody3D) -> bool:
	if car != null:
		if car.velocity.length_squared()>.36:
			return false
		for unit in units():
			if unit.vehicle.global_position.distance_to(at)<7 and _boxed(car):
				return true
		return false
	if _game.player.velocity.length_squared()>.16:
		return false
	for unit in units():
		if not unit.officer.in_vehicle and unit.officer.global_position.distance_to(at)<2.0:
			return true
	for cop in _foot:
		if cop.global_position.distance_to(at)<2.0:
			return true
	return false

func nearest_post(at: Vector3) -> Vector3:
	at.y = 0
	var best := _posts[0]
	for post in _posts:
		if post.distance_squared_to(at)<best.distance_squared_to(at):
			best = post
	return best

func _restart(at: Vector3) -> void:
	_returning = true
	level = 0
	_held = 0
	_game._enter_until = 0
	_game.commands.say("Warning. Take care out there.")
	if _game.active_vehicle:
		_game._on_enter_exit()
	var health = _game.player.reactions
	health.stop()
	health.grit = health.tough
	health.push = Vector3.ZERO
	await _game._teleport_actor(nearest_post(at),0)
	_cooldown = 3
	_returning = false

func advance(dt: float, seen: bool, detained: bool) -> bool:
	_lost = 0.0 if seen else _lost+dt
	_held = _held+dt if seen and detained else 0.0
	if _lost>=FADE:
		level = maxi(0,level-1)
		_lost = 0
	return level>0 and _held>=1.2

func tick(dt: float) -> void:
	_dispatch_in = maxf(0,_dispatch_in-dt)
	_cooldown = maxf(0,_cooldown-dt)
	_next -= dt
	if _next>0 or _returning:
		return
	_next = INTERVAL
	var car: CharacterBody3D = _game.active_vehicle
	var at: Vector3 = car.global_position if car else _game.player.global_position
	if level:
		var seen := sees(at,65)
		if seen:
			_known = at
		if advance(INTERVAL,seen,seen and _caught(at,car)):
			_restart(at)
		if level>=2 and _game.patrol==null:
			_game.patrol = _dispatch(at)
		if level==3 and _backup==null and _game.patrol!=null:
			_backup = _dispatch(at)
	if level<3:
		_release()
	for unit in units():
		_follow(unit,at,car==null)
	for cop in _foot:
		if level:
			cop.home = _known
