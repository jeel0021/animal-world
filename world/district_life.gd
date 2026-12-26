extends RefCounted
## Short off-road walks beside actual work sites. Longer trips use the street graph.
const Island := preload("res://world/island.gd")
# Landmark names, day clips, night clips, hand props. Walk uses normal locomotion.
const PLACES := {
	"Fishing": [["Jetty", "FishingBoat", "Canoe"], ["throw_fish", "wait"], ["wait"], [""]],
	"Net": [["FishingNet"], ["repair", "carry_box"], ["wait"], ["FishBasket"]],
	"Camp": [["CampTent", "TeaBasket"], ["drink_tea", "talk"], ["drink_tea"], ["TeaGlass"]],
	"Village": [["ClayStove", "GrainBasket", "WoodenGate"], ["dig", "carry_box", "sweep"], ["wait"], ["VegBasket"]],
	"Fountain": [["Fountain"], ["look_around", "take_photo"], ["look_around"], ["CameraSmall"]],
	"Truck": [["OilStain"], ["repair", "carry_box", "drink_tea"], ["repair", "wait"], ["ToolBag"]],
	"Seat": [[], ["sit_bench"], ["sit_bench"], [""]],
	"Bus": [["BusStop"], ["wait", "phone", "talk"], ["wait", "phone"], ["Briefcase", "ShoppingBag"]],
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
var _standing := PhysicsShapeQueryParameters3D.new()


func build(roads: Array) -> void:
	_standing.collision_mask = 7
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
	if role in ["Fishing", "Net", "Camp", "Village", "Fountain", "Truck", "Bus"]:
		_visitors(kind, role, spot)
		return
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


# Use the land end of a jetty, a dry bank beside a boat, and the pavement
# outside the fountain roundabout. At truck bays stand between parking lanes.
func _visitors(kind: String, role: String, spot: Transform3D) -> void:
	var offsets := [Vector3(0, 0, 1.4)]
	match kind:
		"Jetty": offsets = [Vector3(3, 0, 0), Vector3(5, 0, 0), Vector3(4, 0, 2), Vector3(4, 0, -2)]
		"FishingNet": offsets = [Vector3(0, 0, 1.4), Vector3(0, 0, -1.4), Vector3(2, 0, 0)]
		"FishingBoat", "Canoe":
			offsets.clear()
			for radius in range(4, 49, 2):
				for i in 24:
					var offset := Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 24) * radius
					var bank := _ground(spot * offset)
					if bank.y > spot.origin.y + 0.65 and absf(_ground(bank + Vector3.RIGHT).y - bank.y) < 0.2 and absf(_ground(bank + Vector3.FORWARD).y - bank.y) < 0.2:
						offsets.append(offset)
				if offsets.size() >= 3:
					break
		"Fountain":
			offsets.clear()
			for i in 8:
				offsets.append(Vector3.RIGHT.rotated(Vector3.UP, (i + 0.5) * TAU / 8) * 21.0)
		"BusStop": offsets = [Vector3(-0.3, 0, 0.15), Vector3(2.65, 0, 0.6)]
		"OilStain": offsets = [Vector3(1.8, 0, 0), Vector3(-2.6, 0, 0)]
		"CampTent": offsets = [Vector3(0, 0, 2.0)]
	if kind in ["Jetty", "FishingNet"]:
		for i in 8:
			offsets.append(Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 8) * 8.0)
	for offset: Vector3 in offsets:
		var p := _ground(spot * offset)
		var facing := (spot.origin - p).slide(Vector3.UP).normalized()
		if role == "Bus":
			facing = spot.basis.z.normalized()
		var key := Vector2i(floori(p.x / 52), floori(p.z / 52))
		if not _sites.has(key):
			_sites[key] = []
		if role == "Bus" and offset.x < 0:
			# The capsule stays in front of the solid bench, the seated hips are over its slats.
			_sites[key].append(["Seat", p, Vector3.ZERO, facing, spot * Vector3(-0.3, 0.45, -0.5)])
		else:
			_sites[key].append([role, p, Vector3.ZERO, facing])


func _room(crowd: RefCounted, p: Vector3) -> bool:
	_standing.shape = crowd.pool[0]._col.shape
	_standing.transform.origin = p + Vector3.UP * 0.88
	return crowd._space.intersect_shape(_standing, 1).is_empty()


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
				var score := gap * (0.15 if row[2] == Vector3.ZERO else 1.0)
				if score < best and gap <= 2500 and crowd._valid(p, at, planes) and not crowd._occupied(p):
					var ground := _ground(p)
					if row[2] == Vector3.ZERO:
						ground = crowd.shops._feet(crowd, ground)
						if not crowd._valid(ground, at, planes) or not _room(crowd, ground):
							continue
					if not _safe(crowd, ground):
						continue
					start = ground
					best = score
					site = row
	if site.is_empty():
		return false
	var side: Vector3 = site[2]
	var facing: Vector3 = site[3] if site.size() > 3 else side.cross(Vector3.UP)
	crowd._place(body, start, start + facing, "idle")
	body.work = site[0]
	if body.work == "Seat":
		body.seat_offset = body.to_local(site[4]) - Vector3.UP * 0.45
	if side == Vector3.ZERO:
		shift(body, crowd.night)
		return true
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
		if body.habit == "carry_box":
			item = "CrateFish" if body.work == "Net" else "CrateWood"
		elif body.habit in ["dig", "throw_fish", "talk"]:
			item = ""
		elif body.habit in ["phone", "sweep", "repair"]:
			item = {"phone":"MobilePhone", "sweep":"Broom", "repair":"ToolBag"}[body.habit]
		body.hand.carry(item, body.habit)


## A beach promenade or terminal access road may have no props beside it.
static func carry(body: CharacterBody3D, district: String) -> void:
	if body.hand and STREET.has(district):
		var items: Array = PLACES[STREET[district]][3]
		body.hand.carry(items.pick_random())
