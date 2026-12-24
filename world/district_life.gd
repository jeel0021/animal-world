extends RefCounted
## Short off-road walks beside actual work sites. Longer trips use the street graph.
const Island := preload("res://world/island.gd")
# Landmark names, day clips, night clips, hand props. Walk uses normal locomotion.
const PLACES := {
	"Field": [["VegBed", "WoodenPlough", "Scarecrow", "FieldGate", "farm_barn"],
		["dig", "walk", "sweep"], ["wait", "walk"], ["Sickle", "VegBasket"]],
	"Dock": [["port_crane", "containers", "MooringPost", "Forklift"],
		["repair", "walk", "wait"], ["walk", "phone"], ["ToolBag", "Clipboard"]],
	"Terminal": [["terminal", "QueuePost", "LuggageTrolley", "WaitSeats"],
		["wait", "walk", "walk"], ["walk", "wait"], ["ShoppingBag", "Briefcase"]],
	"Beach": [["DeckChair", "BeachShower", "Surfboard", "StrawUmbrella", "beach_cafe"],
		["walk", "walk", "look_around"], ["walk", "wait"], ["CameraSmall", ""]],
	"Mall": [["mall"], ["walk"], ["walk", "wait"], ["ShoppingBag", ""]],
	"Temple": [["red_temple", "temple_tower"],
		["wait", "walk", "look_around"], ["wait", "walk"], ["", ""]],
}
const STREET := {"Airport":"Terminal", "Beach island":"Beach", "Farmland":"Field", "Port Bandar":"Dock"}
var kinds := {}
var _sites := {}
var _roads := {}


func build(roads: Array) -> void:
	for role: String in PLACES:
		for kind: String in PLACES[role][0]:
			kinds[kind] = role
	# Four-metre road samples. Include the gap between adjacent samples.
	for road: Dictionary in roads:
		var line: Array = road.line
		for k in range(0, line.size(), 5):
			var key := Vector2i(floori(line[k] / 24), floori(line[k+2] / 24))
			if not _roads.has(key):
				_roads[key] = PackedVector3Array()
			_roads[key].append(Vector3(line[k], road.wide * 0.5 + 2.5, line[k+2]))


func add(kind: String, spot: Transform3D) -> void:
	var role: String = kinds[kind]
	var depth := 16.0 if kind == "red_temple" else 3.0
	if kind == "port_crane":
		depth = -16.0  # land side of the quay
	var offsets := [-9, 0, 9] if role == "Temple" or kind == "terminal" else [0]
	if role == "Mall":
		offsets = [-9, 9]
	for x: int in offsets:
		var p := spot * Vector3(x, 0, depth)
		var key := Vector2i(floori(p.x / 52), floori(p.z / 52))
		if not _sites.has(key):
			_sites[key] = []
		var along := spot.basis.x.normalized()
		if role == "Mall":
			_sites[key].append([role, p, -along if x > 0 else along, -spot.basis.z])
		else:
			_sites[key].append([role, p, along])


func _safe(crowd: RefCounted, p: Vector3) -> bool:
	if not crowd._dry(p):
		return false
	var key := Vector2i(floori(p.x / 24), floori(p.z / 24))
	for x in range(-1, 2):
		for z in range(-1, 2):
			for road: Vector3 in _roads.get(key + Vector2i(x, z), PackedVector3Array()):
				if Vector2(road.x - p.x, road.z - p.z).length_squared() < road.y * road.y:
					return false
	return crowd._clear(p)


func _ground(p: Vector3) -> Vector3:
	p.y = Island.height(p.x, p.z)
	return p


func recruit(crowd: RefCounted, body: CharacterBody3D, at: Vector3, planes: Array[Plane]) -> bool:
	var key := Vector2i(floori(at.x / 52), floori(at.z / 52))
	var best := INF
	var site := []
	var start := Vector3.ZERO
	for x in range(-1, 2):
		for z in range(-1, 2):
			for row: Array in _sites.get(key + Vector2i(x, z), []):
				var p: Vector3 = row[1]
				var gap := p.distance_squared_to(at)
				if gap < best and gap <= 2500 and crowd._valid(p, at, planes) and not crowd._occupied(p):
					var ground := _ground(p)
					if not _safe(crowd, ground):
						continue
					start = ground
					best = gap
					site = row
	if site.is_empty():
		return false
	var side: Vector3 = site[2]
	var facing: Vector3 = site[3] if site[0] == "Mall" else side.cross(Vector3.UP)
	crowd._place(body, start, start + facing, "idle")
	body.work = site[0]
	for signum in [1, -1]:
		var a := start
		for i in (2 if body.work == "Mall" else 3):
			var b := _ground(a + side * signum * 3)
			if absf(b.y - a.y) > 0.6 or not _safe(crowd, b) or not crowd.clear_way(a, b):
				break
			if body.route.is_empty():
				body.route.append(start)
			body.route.append(b)
			a = b
		if not body.route.is_empty() or body.work == "Mall":
			break
	body.rounds.assign(body.route)
	shift(body, crowd.night)
	return true


static func shift(body: CharacterBody3D, night: bool) -> void:
	var row: Array = PLACES[body.work]
	var clip: String = row[2 if night else 1].pick_random()
	body.route.clear()
	body._stop = 0
	body.direction = 1
	body.home = body.global_position
	if clip == "walk":
		body.route.assign(body.rounds)
		clip = "wait" if body.route.is_empty() else "idle"
	if body.work == "Mall":
		clip = "look_around"
	body.habit = clip if body.anim_player.has_animation(clip) else "idle"
	body.rest_clip = body.habit
	if body.hand:
		var item: String = row[3].pick_random()
		if body.habit in ["phone", "sweep", "repair"]:
			item = {"phone":"MobilePhone", "sweep":"Broom", "repair":"ToolBag"}[body.habit]
		body.hand.carry(item, body.habit)


## A beach promenade or terminal access road may have no props beside it.
static func carry(body: CharacterBody3D, district: String) -> void:
	if body.hand and STREET.has(district):
		var items: Array = PLACES[STREET[district]][3]
		body.hand.carry(items.pick_random())
