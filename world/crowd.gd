extends RefCounted
## Keep the street cast fixed. Only the people outside the camera can take a new part.

const Island := preload("res://world/island.gd")
const Streets := preload("res://world/street_life.gd")
const Held := preload("res://scripts/held.gd")
const CAST := ["Rhino", "Peahen", "Macaque", "Nilgai", "Fox", "Goat", "Eagle", "LangurNurse", "Wolf",
	"SheWolf", "SheGoat", "BuffaloCow", "Peacock", "Langur", "Buffalo", "Parrot", "Lion", "Fox", "Goat", "Macaque"]
const CARRIED := {0: "ToolBag", 1: "VegBasket", 2: "TeaGlass", 3: "Sickle", 4: "Briefcase", 5: "Newspaper", 7: "TeaGlass", 8: "Briefcase", 9: "MobilePhone",
	10: "Umbrella", 11: "ShoppingBag", 14: "TiffinBox", 13: "ShoppingBag", 17: "CameraSmall", 18: "FishBasket", 19: "Broom"}
# People on Low, chance of starting a pair (two slots), favoured occupations.
const DISTRICTS := {
	"Old City": [8, 0.34, ["Peahen", "Macaque", "Fox", "Langur"]],
	"Market": [8, 0.34, ["Peahen", "Macaque", "Fox", "Langur"]],
	"Suryanagar": [8, 0.27, ["Fox", "Goat", "SheWolf", "SheGoat"]],
	"Stadium": [8, 0.27, ["Langur", "Fox", "Wolf"]],
	"Industrial area": [5, 0.10, ["Goat", "Wolf", "SheWolf"]],
	"Port Bandar": [6, 0.18, ["Rhino", "Goat", "BuffaloCow"]],
	"Farmland": [4, 0.14, ["Nilgai", "Buffalo", "BuffaloCow", "SheGoat"]],
	"Airport": [7, 0.23, ["Fox", "Peahen", "Goat"]],
	"Beach island": [6, 0.25, ["Macaque", "Goat", "Fox"]],
	"Pahadi Hills": [2, 0.05, []],
	"Hill fort": [8, 0.27, ["Macaque", "Peahen", "Fox", "Goat", "Wolf"]],
	"Jungle reserve": [2, 0.05, []],
	"Wetlands": [3, 0.08, []],
}
const DEFAULT := [6, 0.22, []]
const CELL := 72.0
const Hop := preload("res://world/bird_hop.gd")
const HOP_WISH := 0.05  ## chance that a bird takes off when it is asked, once a tick

class Walker extends "res://scripts/bystander.gd":
	var crossings: Dictionary
	var signals: RefCounted
	var work := ""
	var rounds: Array[Vector3] = []
	var crossing := false
	var pace := randf_range(0.85, 1.15)
	var partner: Walker
	var direction := 1
	var assigned := false
	var rain := false
	var pause := 0.0
	var dodge := Vector3.ZERO
	var hand: Held
	var seat_offset := Vector3.ZERO
	var air: RefCounted  # its flight, while it is in one

	func prepare(colours: Dictionary) -> void:
		if current_char in ["Fox", "Goat", "Langur", "Buffalo"]:
			var mesh: MeshInstance3D = char_instance.find_children("*", "MeshInstance3D", true, false)[0]
			var key := "%s_%d" % [current_char, randi_range(1, 2)]
			if not colours.has(key):
				var paint := mesh.get_surface_override_material(0).duplicate() as StandardMaterial3D
				paint.albedo_texture = load("res://assets/people/colours/%s.webp" % key)
				colours[key] = paint
			mesh.set_surface_override_material(0, colours[key])

	func free_to_move() -> bool:
		return not assigned and free_for_job()

	## Empty hands, both feet on the ground and wings to use.
	func can_fly() -> bool:
		return gifts.move == "Fly" and air == null and not assigned and partner == null and work == "" and not crossing and hand == null and is_on_floor() and reactions.can_move()

	func reset() -> void:
		if air != null:
			air.stop()
		super()

	func _physics_process(delta: float) -> void:
		if air == null or air.step(delta):
			if air == null:
				super(delta)
			return
		if reactions.rank < Reactions.Rank.HIT:
			_feel(Mood.CALM, 0.0)

	func take_off(hop: RefCounted) -> void:
		_feel(Mood.CALM, 0.0)
		watching = Vector3.ZERO
		air = hop
		home = hop.goal
		route = hop.path
		habit = "idle"
		rest_clip = "idle"
		_stop = 0
		_rest = 0.0
		_stuck = 0.0
		direction = 1
		pause = 0.0
		hop.start()

	func free_for_job() -> bool:
		return air == null and mood == Mood.CALM and reactions.rank == Reactions.Rank.FREE

	func move(delta: float, dir: Vector3, speed: float) -> void:
		if mood == Mood.CALM:
			speed *= 1.48 if rain else pace
		super(delta, dir, speed)
		if not assigned:
			visual_root.position = seat_offset if _current_anim == "sit_bench" else Vector3.ZERO

	# Follow each bend without resting at every four-metre road sample.
	func _stroll(delta: float) -> Vector3:
		watching = Vector3.ZERO
		var gap := global_position - player.global_position
		pause -= delta
		if not assigned and not crossing and gap.length_squared() < 225 and player.in_vehicle == null:
			if player.reactions.winding_up() or player.reactions.rank == Reactions.Rank.HIT:
				pause = 1.4
				dodge = Vector3.ZERO
			elif pause <= 0 and gap.length_squared() < 16 and player.velocity.length_squared() > 10:
				var way := player.velocity.normalized()
				if way.dot(gap.normalized()) > 0.94 and habit != "sit_bench":
					var side := way.cross(Vector3.UP).normalized()
					if gap.dot(side) < 0:
						side = -side
					var target := global_position + side * 0.85
					if (not Streets.inside(target) or Streets.allowed(target)) and not test_move(global_transform, side * 0.85):
						dodge = target
						pause = 0.48
		if pause > 0:
			if dodge != Vector3.ZERO:
				return dodge
			watching = -gap.normalized()
			return global_position
		if route.is_empty():
			if global_position.distance_to(home) < 0.15:
				watching = Vector3.FORWARD.rotated(Vector3.UP, home_yaw)
				return global_position
			return home
		if assigned and _stop == route.size() - 1 and global_position.distance_to(route[_stop]) < 0.3:
			return global_position
		if rain and not crossing:
			if direction > 0:
				_stop = maxi(0, _stop - 1)
			direction = -1
			if _stop == 0 and global_position.distance_to(home) < 0.25:
				return global_position
			_rest = 0.0
		_rest -= delta
		if _rest > 0.0:
			if work == "Mall":
				watching = Vector3.FORWARD.rotated(Vector3.UP, home_yaw)
			return global_position
		_stuck = _stuck + delta if _walk.length() < 0.4 else 0.0
		if global_position.distance_to(route[_stop]) < 0.25 or (_stuck > 1.2 and not crossing):
			crossing = false
			if _stuck > 1.2:
				direction *= -1
			if _stop + direction < 0 or _stop + direction >= route.size():
				direction *= -1
				_rest = randf_range(1.0, 3.0)
			_stop += direction
			_stuck = 0.0
		var prev := _stop - direction
		if not crossing and prev >= 0 and prev < route.size() and crossings.has(route[_stop]):
			var arm = crossings[route[_stop]]
			if route[prev] in arm.ends:
				_rest = 0.0
				_stuck = 0
				if global_position.distance_to(route[prev]) > 0.35:
					return route[prev]
				if not signals.may_cross(arm):
					rest_clip = "wait"
					return global_position
				rest_clip = habit
				crossing = true
		return route[_stop]


var night := false
var streets := Streets.new()
var shops := preload("res://world/shops.gd").new()
var pool: Array[Walker] = []
var _cells := {}
var _links := {}
var _cost := {}
var _last := Vector3.ZERO
var _waiting: Walker
var _seat := Vector3.ZERO
var _ticks := 0
var _reserve := false
var _arriving := false  # the player has just travelled, so people may appear in view
var _space: PhysicsDirectSpaceState3D
var _floor := PhysicsRayQueryParameters3D.new()
var _room := PhysicsShapeQueryParameters3D.new()


func build(game: Node3D) -> void:
	game.add_child(shops.service)
	var shape := SphereShape3D.new()
	shape.radius = 0.39
	_floor.collision_mask = 1
	_room.shape = shape
	_room.collision_mask = 1
	var paths: PackedVector3Array = game.island.footpaths
	streets.build(game.island, game.get_node("OldCity"), shops)
	Streets.connect_gates(paths)
	for i in range(0, paths.size(), 2):
		var a := paths[i]
		var b := paths[i + 1]
		if a.distance_to(b) > 10 or a.distance_to(b) < 0.4 or absf(a.y - b.y) > a.distance_to(b) * 0.32:
			continue
		if _dry(a) and _dry(b):
			_link(a, b)
			_link(b, a)
	# Add only painted crossings. Keep the ends as separate route points so
	# walkers can wait at either kerb without blocking the pavement.
	var crossings := {}
	for arms: Array in game.island.signals.junctions.values():
		for arm in arms:
			if not arm.marked or arm.control != "Light":
				continue
			var near := PackedVector3Array()
			for end: Vector3 in arm.ends:
				var best := 3.0
				var match_at := Vector3.INF
				var low := _cell(end-Vector3.ONE*3)
				var high := _cell(end+Vector3.ONE*3)
				for x in range(low.x,high.x+1):
					for z in range(low.y,high.y+1):
						for p: Vector3 in _cells.get(Vector2i(x,z),PackedVector3Array()):
							if p.distance_to(end)<best:
								best=p.distance_to(end)
								match_at=p
				near.append(match_at)
			if Vector3.INF in near:
				continue
			for i in 2:
				var curb: Vector3 = arm.ends[i]
				_link(near[i],curb)
				_link(curb,near[i])
				_link(curb,arm.ends[1-i])
				crossings[curb]=arm
	game.island.footpaths.clear()
	_last = game.player.global_position
	var colours := {}
	for i in 12 + 4 * game.weather_mgr.current_quality:
		var body := Walker.new()
		body.signals = game.island.signals
		body.crossings = crossings
		var who: String = CAST[i]
		game._add_person("Street%d" % i, who, who in ["Lion", "Lioness", "Wolf"], Vector3.DOWN * 100, 0.0, "idle", null, body)
		body.prepare(colours)
		if i in CARRIED:
			var fit: String = {"SheWolf": "Fox", "SheGoat": "Fox", "BuffaloCow": "Buffalo", "LangurNurse": "Fox"}.get(who, who)
			Held.attach(body.char_instance, fit, CARRIED[i])
			body.hand = body.char_instance.find_child("Held", true, false)
			if body.hand:
				body.hand.contact = body.contact
		pool.append(body)
		_awake(body, false)
	for body: CharacterBody3D in game.people + game.bystanders + pool + [game.patrol.officer]:
		register_cost(body)


func register_cost(body: CharacterBody3D) -> void:
	var mesh: Mesh = body.char_instance.find_children("*", "MeshInstance3D", true, false)[0].mesh
	_cost[body] = mesh.surface_get_array_index_len(0) / 3


func _dry(p: Vector3) -> bool:
	if Streets.inside(p):
		return Streets.allowed(p)
	return not Island.drowning(p - Vector3.UP * 1.4) and Island.height(p.x, p.z) <= p.y + 0.12


func _cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / CELL), floori(p.z / CELL))


func _link(a: Vector3, b: Vector3) -> void:
	var key := a.snapped(Vector3.ONE * 0.1)
	if not _links.has(key):
		_links[key] = PackedVector3Array()
		var cell := _cell(a)
		if not _cells.has(cell):
			_cells[cell] = PackedVector3Array()
		_cells[cell].append(a)
	_links[key].append(b)


func _awake(body: CharacterBody3D, on: bool) -> void:
	preload("res://scripts/road_users.gd").revision += 1
	body.visible = on
	body.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	for group: StringName in [&"characters", &"grounded", &"bystanders"]:
		if on and not body.is_in_group(group):
			body.add_to_group(group)
		elif not on and body.is_in_group(group):
			body.remove_from_group(group)


# Some districts, including the stadium, have their access road outside the landmark.
func _district(at: Vector3) -> String:
	var district := Island.place(at)
	var nearest := 100.0
	for place: Array in Island.places:
		var gap := Vector2(at.x - place[4], at.z - place[5]).length()
		if gap < nearest and DISTRICTS.has(place[0]):
			nearest = gap
			district = place[0]
	return district


## The street is already busy when the player arrives somewhere.
func arrive(game: Node3D, ahead: Vector3) -> void:
	_waiting = null
	for body in pool:
		if body.visible and body.free_to_move() and body.global_position.distance_to(game.player.global_position) > 30:
			_leave(body)
			_awake(body, false)
	_arriving = true
	for i in 12:
		_last = game.player.global_position - ahead
		tick(game)
	_arriving = false


func tick(game: Node3D) -> void:
	_ticks += 1
	_space = game.get_world_3d().direct_space_state
	var at: Vector3 = game.player.global_position
	var forward := (at - _last).normalized()
	_last = at
	var planes: Array[Plane] = game.cam_rig.camera.get_frustum()
	var level: int = game.weather_mgr.current_quality
	var style: Array = DISTRICTS.get(_district(at), DEFAULT)
	var target: int = style[0] + level * 3
	var changed: bool = night != (game.weather_mgr.current_mood == "night")
	night = game.weather_mgr.current_mood == "night"
	if night:
		target = ceili(target * 0.5)
	var left := 8 + 4 * level - int(_reserve)
	var triangles := (24999 if level == 0 else 100000) - (3400 if _reserve else 0)
	shops.tick(game, left, triangles)
	# A reaction must finish even if the player leaves or changes quality.
	for body in pool:
		if body.visible and not body.free_to_move():
			left -= 1
			triangles -= _cost[body]
	# Reserve room for the block, practice and the patrol first.
	for unit in game.police.units():
		var cop: CharacterBody3D = unit.officer
		var near: bool = left > 0 and triangles >= _cost[cop] and cop.global_position.distance_to(at) < game.PEOPLE_SEEN
		if cop.visible != near:
			_awake(cop, near)
		if near:
			left -= 1
			triangles -= _cost[cop]
	var locals: Array = game.bystanders + game.people
	locals.sort_custom(func(a, b): return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	for body: CharacterBody3D in locals:
		var on: bool = body.global_position.distance_to(at) < game.AWAKE_REACH and left > 0 and triangles >= _cost[body]
		if on != body.visible:
			_awake(body, on)
		if on:
			left -= 1
			triangles -= _cost[body]
	_let_fly()
	var available: Array[Walker] = []
	var count := 0
	pool.sort_custom(func(a, b): return a.global_position.distance_squared_to(at) < b.global_position.distance_squared_to(at))
	for body in pool:
		if changed and body.visible and body.work != "" and body.free_to_move():
			streets.districts.shift(body, night)
		body.rain = not body.assigned and game.weather_mgr.current_mood == "monsoon"
		var far := body.global_position.distance_to(at)
		if body.visible and body.free_to_move() and (count >= target or far > 95.0 or (far > 52.0 and _hidden(body.global_position, planes)) or left <= 0 or triangles < _cost[body]):
			_leave(body)
			_awake(body, false)
		if body.visible:
			count += 1
			if body.free_to_move():
				left -= 1
				triangles -= _cost[body]
			if body.partner != null and _ticks % 4 == 0 and body.free_to_move() and body.partner.free_to_move():
				body.habit = "talk" if body.habit == "idle" else "idle"
				body.rest_clip = body.habit
			elif body.work == "" and not body.anim_player.is_playing() and body.free_to_move():
				body.rest_clip = "idle"
		else:
			available.append(body)
	if _reserve or left <= 0 or count >= target:
		_waiting = null
		return
	_recruit(available, style, triangles, mini(left, target - count), at, forward, planes)


## One bird at a time asks for a new place. A frightened one goes at once, away from what it fears.
func _let_fly() -> void:
	for body in pool:
		if not body.visible or not body.can_fly():
			continue
		var scared: bool = body.mood == body.Mood.FLEE
		if not scared and (body.mood != body.Mood.CALM or randf() > HOP_WISH):
			continue
		var from := body.global_position
		var choice: Array[Vector3] = []
		for x in range(-1, 2):
			for z in range(-1, 2):
				for p: Vector3 in _cells.get(_cell(from) + Vector2i(x, z), PackedVector3Array()):
					var gap := p.distance_to(from)
					if gap > 24.0 and gap < 62.0 and p.distance_to(_last) < 80.0 and not body.crossings.has(p):
						if not scared or (p - from).dot(from - body._fear) > 0.0:
							choice.append(p)
		choice.shuffle()
		for p: Vector3 in choice.slice(0, 4):
			if _occupied(p) or not _clear(p):
				continue
			var path := _route(p)
			if path.size() < 2:
				continue
			var hop: RefCounted = Hop.plan(body, path, _space)
			if hop != null:
				body.take_off(hop)
				return


func _recruit(available: Array[Walker], style: Array, triangles: int, slots: int, at: Vector3, forward: Vector3, planes: Array[Plane]) -> void:
	var body := _choose(available, style[2], triangles)
	if body == null:
		return
	if _waiting != null:
		var friend := _waiting
		_waiting = null
		if friend.visible and friend.free_to_move() and _valid(_seat, at, planes) and _clear(_seat):
			_place(body, _seat, friend.home, "talk")
			streets.districts.carry(body, _district(_seat))
			body.partner = friend
			friend.partner = body
			return
	if body.hand and body.current_char not in ["Lion", "Lioness", "Wolf", "Langur"] and _ticks % 3 != 0:
		if streets.districts.recruit(self, body, at, planes):
			return
	var start := _find(at, forward, planes)
	if start == Vector3.INF:
		return
	var path := _route(start)
	if path.size() < 2:
		return
	# Stand inside a segment. A downward ray can miss both triangles on a shared seam.
	if body.crossings.has(start):
		return
	start = start.move_toward(path[1], 0.15)
	if not _valid(start, at, planes) or not _clear(start):
		return
	path[0] = start
	var district := _district(start)
	var roll := randf()
	if roll < style[1] and slots >= 2 and start.distance_to(path[1]) > 1.6:
		_seat = start.move_toward(path[1], 1.45)
		_waiting = body
		_place(body, start, _seat, "idle")
	elif (body.current_char == "Macaque" and not streets.districts.STREET.has(district)) or (roll >= style[1] and roll < style[1] + 0.16):
		var stop := streets.nearby(start)
		if not stop.is_empty():
			var clip := Streets.clip(stop[0], body.anim_player)
			if clip == "talk" and body.current_char == "Macaque" and body.anim_player.has_animation("sell"):
				clip = "sell"
			var p: Vector3 = stop[1]
			if clip != "" and _valid(p, at, planes) and _clear(p) and not _occupied(p):
				_place(body, p, p + stop[2], clip)
				body.seat_offset = stop[3]
				streets.districts.carry(body, district)
				return
		var habit := Streets.clip("Macaque" if body.current_char == "Macaque" and district == "Market" else district, body.anim_player)
		if habit.is_empty():
			habit = Streets.clip("Island road", body.anim_player)
		_place(body, start, start + (path[1] - start).cross(Vector3.UP), habit)
	else:
		_place(body, start, path[1], "idle")
		body.route = path
		body._rest = randf_range(0.0, 1.5)
	streets.districts.carry(body, district)


func _choose(available: Array[Walker], favoured: Array, budget: int) -> Walker:
	var best: Walker
	var score := 0.0
	for body in available:
		if body.current_char == "LangurNurse":
			continue
		var weight := 3.0 if body.current_char in favoured else 1.0
		if body.current_char in ["Lion", "Lioness"]:
			weight = 0.12
		var draw := pow(randf(), 1.0 / weight)
		if draw > score and _cost[body] <= budget:
			score = draw
			best = body
	return best


func _hidden(p: Vector3, planes: Array[Plane]) -> bool:
	for plane in planes:
		if plane.distance_to(p + Vector3.UP) > 1.6:
			return true
	return false


func _valid(p: Vector3, at: Vector3, planes: Array[Plane]) -> bool:
	var gap := p.distance_to(at)
	if _arriving:
		return gap >= 9.0 and gap <= 45.0
	return (gap >= 30.0 and gap <= 50.0 and _hidden(p, planes)) or (gap >= 74.0 and gap <= 86.0)  # that far away a person is a dot


func _occupied(p: Vector3) -> bool:
	return pool.any(func(other): return other.visible and other.global_position.distance_to(p) < 4.0)


func _find(at: Vector3, forward: Vector3, planes: Array[Plane]) -> Vector3:
	var result := Vector3.INF
	var best := -INF
	for x in range(-1, 2):
		for z in range(-1, 2):
			for p: Vector3 in _cells.get(_cell(at) + Vector2i(x, z), PackedVector3Array()):
				if not _valid(p, at, planes):
					continue
				var score := forward.dot((p - at).normalized()) + randf() * 0.5 - absf(p.distance_to(at) - (22.0 if _arriving else 56.0)) * 0.025
				if score <= best or _occupied(p):
					continue
				if _clear(p):
					result = p
					best = score
	return result


func _clear(p: Vector3) -> bool:
	_room.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 0.75)
	_floor.from = p + Vector3.UP * 0.5
	_floor.to = p - Vector3.UP * 0.15
	var floor_hit := _space.intersect_ray(_floor)
	return not floor_hit.is_empty() and absf(floor_hit.position.y - p.y) < 0.15 and _space.intersect_shape(_room, 1).is_empty()


func clear_way(p: Vector3, q: Vector3) -> bool:
	_room.transform.origin = p + Vector3.UP * 0.75
	_room.motion = q - p
	var safe := _space.cast_motion(_room)[0] == 1.0
	_room.motion = Vector3.ZERO
	return safe


func _route(start: Vector3) -> Array[Vector3]:
	var path: Array[Vector3] = [start]
	for i in 12:
		var p: Vector3 = path.back()
		var next: PackedVector3Array = _links[p.snapped(Vector3.ONE * 0.1)]
		var q := next[randi() % next.size()]
		if i > 0 and q.distance_to(path[i - 1]) < 0.3:
			q = next[0] if q != next[0] else next[-1]
		if q in path or not _clear(q):
			break
		if not clear_way(p, q):
			break
		path.append(q)
	return path


func _leave(body: Walker) -> void:
	if body.partner != null:
		body.partner.partner = null
		body.partner.habit = "idle"
		body.partner.rest_clip = "idle"
		body.partner = null


func _place(body: Walker, p: Vector3, facing: Vector3, habit: String) -> void:
	if body.hand and not body.assigned:
		body.hand.restore()
	body.work = ""
	body.rounds.clear()
	body.crossing = false
	body.seat_offset = Vector3.ZERO
	body.visual_root.position = Vector3.ZERO
	body.home = p
	body.home_yaw = atan2(p.x - facing.x, p.z - facing.z)
	body.habit = habit
	body.route.clear()
	body._walk = Vector3.ZERO
	body._rest = 0.0
	body._stuck = 0.0
	body._stop = 0
	body.direction = 1
	body.pause = 0.0
	body.reset()
	body._play_anim(habit, 0.0)
	body.anim_player.seek(randf() * body.anim_player.current_animation_length, true)
	_awake(body, true)


## Borrow a sleeping walker. Leave its slot and triangle budget free before waking it.
func contact(game: Node3D, at: Vector3, facing: Vector3, kind: String) -> Walker:
	_reserve = true
	tick(game)
	_reserve = false
	for body in pool:
		if body.visible or body.current_char == "LangurNurse":
			continue
		body.assigned = true
		body.alone = true
		body.rain = false
		body.brave = kind == "fight"
		_place(body, at, facing, "idle")
		return body
	return null


func release_contact(body: Walker) -> void:
	body.reset()
	body.assigned = false
	body.alone = false
	body.brave = body.current_char in ["Lion", "Lioness", "Wolf"]
	body.route.clear()
	_awake(body, false)
