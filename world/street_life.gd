extends RefCounted
## Street destinations are indexed once, including props whose tile is not loaded yet.

const Ground := preload("res://world/old_city.gd")
const Things := preload("res://scripts/things.gd")
const Seating := preload("res://world/seating.gd")
const HABITS := {
	"Bench": ["sit_bench"], "ViewBench": ["sit_bench"], "BusStop": ["wait"],
	"ChaiTapri": ["talk"], "PaanStall": ["talk"], "CoconutStall": ["talk"],
	"MarketStall": ["sell", "talk"], "HandCart": ["sell", "talk"], "Telescope": ["look_around"],
	"FruitStand": ["talk"], "NewsStand": ["talk"], "Shop": ["talk"],
	"Port Bandar": ["clap", "wait", "carry"], "Farmland": ["sweep", "stretch"],
	"Hill fort": ["look_around"], "Stadium": ["look_around"],
	"Macaque": ["sell"], "Island road": ["idle", "emote_wave", "phone", "laugh", "look_around"],
}
# Gate, then corners of the pavement. Leave the square, Main road and patrol lane clear.
const STREETS := [
	[Vector3(35, 0, 150), Vector3(35, 0, 144), Vector3(33, 0, 126), Vector3(33, 0, -13)],
	[Vector3(45, 0, 150), Vector3(45, 0, 144), Vector3(47, 0, 126), Vector3(47, 0, -13)],
	[Vector3(35, 0, -150), Vector3(35, 0, -144), Vector3(33, 0, -126), Vector3(33, 0, -27), Vector3(30, 0, -25.3)],
	[Vector3(45, 0, -150), Vector3(45, 0, -144), Vector3(47, 0, -126), Vector3(47, 0, -27)],
	[Vector3(-150, 0, -25.3), Vector3(-6, 0, -25.3)],
	[Vector3(-150, 0, -14.7), Vector3(-34, 0, -14.7)],
	[Vector3(150, 0, -25.3), Vector3(48, 0, -25.3)],
	[Vector3(150, 0, -14.7), Vector3(48, 0, -14.7)],
]

var stops := {}
var districts := preload("res://world/district_life.gd").new()


func build(island: Node3D, ground: Node3D, shops: RefCounted) -> void:
	districts.build(island.data.roads)
	var plants: PackedFloat32Array = island._plants
	for i in int(island.data.things):
		var kind: String = island.data.sorts[int(plants[i * 6])]
		if kind == "OilStain" and island.data.fittings.get(str(i)) != "truck_bay":
			continue
		if HABITS.has(kind) or shops.DATA.has(kind) or districts.kinds.has(kind):
			var at := Vector3(plants[i * 6 + 1], plants[i * 6 + 2], plants[i * 6 + 3])
			var spot := Transform3D(island._plant_basis(i, kind, at), at)
			if districts.kinds.has(kind):
				districts.add(kind, spot)
			elif shops.DATA.has(kind):
				shops.add(kind, spot)
			else:
				_stop(kind, spot)
	for group: Array in ground._cells.values():
		for item: Array in group:
			if shops.DATA.has(item[0]):
				shops.add(item[0], item[1])
			elif HABITS.has(item[0]):
				_stop(item[0], item[1])
	for house: Array in ground.houses:
		if shops.DATA.has(house[0]):
			shops.add(house[0], house[1])
		elif house[0] == "shop_house":
			_stop("Shop", house[1])
	for i in int(island.data.houses):
		var k := i * 5
		var built: PackedFloat32Array = island._built
		var kind: String = island.data.kinds[int(built[k])]
		if kind == "shop_house" or shops.DATA.has(kind) or districts.kinds.has(kind):
			var spot := Transform3D(Basis(Vector3.UP, built[k + 4]), Vector3(built[k + 1], built[k + 2], built[k + 3]))
			if districts.kinds.has(kind):
				districts.add(kind, spot)
			elif kind == "shop_house":
				_stop("Shop", spot)
			else:
				shops.add(kind, spot)


func _stop(kind: String, spot: Transform3D) -> void:
	var seat: bool = "sit_bench" in HABITS[kind]
	var front := spot.basis.z.normalized()
	var depth := 0.0 if kind == "Shop" else Things.mesh(kind).get_aabb().end.z * spot.basis.z.length()
	var p := spot.origin + front * (depth + (0.4 if seat else 0.95))
	var hip := Vector3.ZERO
	if seat:
		var shape: Dictionary = Seating.measure(kind)
		hip = spot * shape.centre
		front = (spot.basis * Vector3(0.0, 0.0, shape.front)).normalized()
		p = hip + front * maxf(0.8, shape.depth * spot.basis.z.length() * 0.5 + 0.4)
		p.y = spot.origin.y
	if inside(p) and not allowed(p):
		return
	var cell := Vector2i(floori(p.x / 32), floori(p.z / 32))
	if not stops.has(cell):
		stops[cell] = []
	# Keep the capsule in front of the solid bench. The seated hips are over its slats.
	var offset := Vector3.ZERO
	if seat:
		var yaw := atan2(-front.x, -front.z)
		offset = Basis(Vector3.UP, yaw).inverse() * (hip - p - Vector3.UP * 0.45)
	stops[cell].append([kind, p, front if seat else -front, offset])


func nearby(p: Vector3) -> Array:
	var cell := Vector2i(floori(p.x / 32), floori(p.z / 32))
	var best := 8.0
	var found := []
	for x in range(-1, 2):
		for z in range(-1, 2):
			for stop: Array in stops.get(cell + Vector2i(x, z), []):
				var gap := p.distance_to(stop[1])
				if gap < best:
					best = gap
					found = stop
	return found


static func clip(place: String, motion: AnimationPlayer) -> String:
	var choices: Array = HABITS.get(place, []).filter(func(name): return motion.has_animation(name))
	return choices.pick_random() if not choices.is_empty() else ""


static func inside(p: Vector3) -> bool:
	return maxf(absf(p.x), absf(p.z)) <= Ground.HALF


static func allowed(p: Vector3) -> bool:
	if p.distance_to(Ground.SPAWN) < 10 or p.distance_to(Ground.PRACTICE) < 8:
		return false
	if absf(p.x - Ground.STUNT.x) <= 5.5 and absf(p.z - Ground.STUNT.z) <= 60:
		return false
	if absf(p.x) < 30 and p.z > -25:
		return false
	for i in Ground.PATROL.size():
		if Geometry3D.get_closest_point_to_segment(p, Ground.PATROL[i - 1], Ground.PATROL[i]).distance_to(p) < 1.8:
			return false
	return true


## Join to the exact bank vertices used in the island graph, not rounded map coordinates.
static func connect_gates(paths: PackedVector3Array) -> void:
	var gates := {}
	for path: Array in STREETS:
		gates[path[0]] = Vector3.INF
	for p in paths:
		if inside(p) or maxf(absf(p.x), absf(p.z)) > 160:
			continue
		for gate: Vector3 in gates:
			if gate.distance_to(p) < minf(9, gate.distance_to(gates[gate])):
				gates[gate] = p
	for path: Array in STREETS:
		var a: Vector3 = gates[path[0]]
		for b: Vector3 in path:
			if a != Vector3.INF:
				var steps := ceili(a.distance_to(b) / 3.0)
				for i in steps:
					for j in range(i, i + 2):
						var p := a.lerp(b, float(j) / steps)
						if inside(p):
							p.y = Ground.Roads.foot(p.x, p.z)
						paths.append(p)
			a = b
