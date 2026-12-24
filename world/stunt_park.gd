extends RefCounted
## Checkpoints use RADIUS in metres. First and last are start and finish.
## Local forward is north. Both courses run in order, including the return to the start.

const Shadows := preload("res://scripts/ground_shadows.gd")
const SET := "res://assets/stunt_park/StuntPark"
const RADIUS := 1.5
const PARKOUR_LAPS := 2
const PARKOUR := [
	Vector3(-14, 0, 9.8), Vector3(-14, 1, 7.5), Vector3(-14, 1, 4.5),
	Vector3(-14, 1, -0.7), Vector3(-14, 0.6, -4.2), Vector3(-14, 1, -7),
	Vector3(-14, 1.4, -9.8), Vector3(-10.65, 2.2, -9.8), Vector3(-7, 2.2, -9.8),
	Vector3(-2.2, 2.2, -9.8), Vector3(2.8, 2.2, -9.8), Vector3(9.8, 0.9375, -10.2),
	Vector3(17, 0, -10.2), Vector3(17, 0, -6.6), Vector3(10.5, 0, -6.6), Vector3(10.5, 1, 5),
	Vector3(10.5, 1, 14), Vector3(10.5, 0, 26), Vector3(-1.5, 1, 26),
	Vector3(-2.5, 2, 26), Vector3(-3.5, 2.9, 26), Vector3(-4.5, 3.8, 26),
	Vector3(-6.5, 2.2, 26), Vector3(-14, 0.9375, 26), Vector3(-20.8, 0, 26),
	Vector3(-20.8, 0, 9.8), Vector3(-14, 0, 9.8)
]
const STUNT_LOOP := [
	Vector3(14, 0, 54), Vector3(3, 0.3, 54), Vector3(-19, 0.9375, 54),
	Vector3(-25, 2.5, 54), Vector3(-30, 3.2, 54), Vector3(-36, 2.2, 54),
	Vector3(-54, 0, 54), Vector3(-61.07, 0.705, 51.07), Vector3(-64, 0, 44),
	Vector3(-64, 0, 17), Vector3(-54, 0, 7), Vector3(-40, 1, 7),
	Vector3(-50.5, 0, 24), Vector3(-50.5, 0, 54), Vector3(-41, 0, 65),
	Vector3(10, 0, 65), Vector3(19, 0, 60), Vector3(14, 0, 54)
]

# Name, x, z, degrees and batch. Each batch shares one material and one surface.
const ITEMS := [
	["VaultBox", -14, 7.5, 0, 0], ["LowWall", -14, 4.5, 0, 0],
	["BeamPlank", -14, -0.7, 90, 0], ["StepPillars", -14, -7, 90, 0],
	["HighWall", -10.65, -9.8, -90, 0], ["RoofBlock", -7, -9.8, 0, 0],
	["GapBridge", 0.3, -9.8, 0, 0], ["LandingRamp", 9.8, -10.2, -90, 0],
	["CrashMat", -3, 23.9, 0, 1], ["RailBar", 10.5, 5, 0, 1],
	["LowWall", 10.5, 14, 0, 1], ["TyreStack", 12.6, 14, 0, 1],
	["Scaffold", -3, 26, 180, 1], ["RoofBlock", -6.5, 26, 0, 1],
	["LandingRamp", -14, 26, 90, 1],
	["KickRamp", 3, 54, 90, 2], ["LongRamp", -19, 54, 90, 2],
	["HoopFire", -30, 54, 90, 2], ["BarrelRow", -28, 54, 90, 2],
	["LandingRamp", -41, 54, 90, 3], ["BankTurn", -60.5, 50.5, 180, 3],
	["QuarterPipe", -39, 7, -90, 4], ["RampSign", -64, 4, 0, 4]
]
# Ground markings, x, z, heading in degrees from north.
const ARROWS := [
	[-14, 9.5, 0], [-14, 6, 0], [-14, 2.9, 0], [-12.4, -9.8, -90],
	[17, -9.6, 180], [17, -6.6, 90], [10.5, -6, 180], [10.5, -1, 180], [10.5, 3, 180],
	[10.5, 9, 180], [10.5, 18, 180], [10.5, 23, 180], [10.5, 26, 90],
	[6, 26, 90], [2, 26, 90], [-20.8, 25, 0], [-20.8, 20, 0],
	[-20.8, 15, 0], [-20.8, 9.8, -90], [-17, 9.8, -90],
	[14, 54, 90], [9, 54, 90], [-6, 54, 90], [-11, 54, 90], [-50.5, 54, 90],
	[-64, 41, 0], [-64, 34, 0], [-64, 27, 0], [-64, 20, 0], [-62, 11, -45],
	[-56, 7, -90], [-49, 7, -90], [-43, 7, -90], [-47, 14, 150], [-50.5, 22, 180],
	[-50.5, 30, 180], [-50.5, 38, 180], [-50.5, 46, 180], [-50.5, 59, -150],
	[-44, 64, -110], [-36, 65, -90], [-28, 65, -90], [-20, 65, -90],
	[-12, 65, -90], [-4, 65, -90], [4, 65, -90], [12, 65, -70], [19, 60, 20], [18, 55, 70]
]

# Market pockets and spectators' seats outside the swept width of both routes.
# Name, x, z, yaw in degrees, optional elevation, optional scale.
const DRESSING := [
	["PaanStall", -59.0, 28.5, -81], ["VegMat", -55.3, 25.5, 141],
	["Bench", -58.8, 25.1, -103], ["CycleRickshaw", -57.4, 21.1, -43],
	["PostBox", -59.6, 26.6, -104], ["HandCart", -58.3, 32.0, -64],
	["StreetLamp", -59.0, 23.0, -72], ["ClayPots", -57.3, 29.0, -26],
	["Neem", -57.4, 37.3, 19, 0, 0.73], ["Bench", -56.2, 38.9, -158],
	["Bench", -59.0, 36.7, -68], ["WaterPot", -59.1, 38.7, -15],
	["StoneWell", -56.2, 41.1, 30], ["Bucket", -55.3, 41.2, 3],
	["NoticeWall", -59.1, 42.0, -68], ["ShoeRepair", -57.3, 43.9, -120],
	["MarigoldPot", -56.2, 44.4, 12],
	["BarberCorner", -41.2, 45.4, 170], ["Scooter", -39.4, 43.8, 125],
	["Bench", -41.2, 47.0, 166], ["LeafPot", -42.9, 46.0, -20],
	["StreetLamp", -42.4, 48.2, 134], ["VegMat", -30.3, 43.9, -35],
	["Crack", -38.2, 47.0, -31, 0.006], ["DryLeaves", -43, 43.5, -27, 0.006],
	["Grass", -43.7, 45.9, 40, 0, 0.38], ["Slab", -39.4, 47.9, 31, 0.006],
	["Banyan", -30.7, 34.2, -24, 0, 0.68], ["Bench", -32.2, 35.5, 140],
	["RuinedPillar", -33.1, 32.0, -29, 0, 0.24],
	["TulsiPot", -33.1, 32.0, -29, 0.72, 0.82],
	["MarigoldPot", -33.7, 32.3, 3, 0, 0.75],
	["DryLeaves", -33.4, 34.4, 45, 0.006], ["Grass", -29.6, 35.5, 72, 0, 0.38],
	["Bench", -67.6, 15.9, 74], ["Bench", -68.0, 18.6, 88],
	["StrawUmbrella", -68.3, 21.2, 23], ["Fern", -68.1, 23.9, -26, 0, 0.54],
	["Bench", -39.0, 14.6, 7], ["Bench", -37.7, 15.7, -19],
	["BushPot", -38.7, 16.8, -21], ["Crack", -40.3, 10.3, 67, 0.006],
	["PaanStall", 4.7, 21.9, 74], ["Stool", 5.4, 23.7, 5],
	["ClayPots", 3.2, 22.4, -28], ["Scooter", 5.8, 19.3, 91],
	["LeafPot", 3.6, 23.8, -23], ["DryLeaves", 4.0, 25.0, 40, 0.006],
	["MudWall", -20.3, 0.8, 63], ["Bench", -18.5, 2.6, 85],
	["DryLeaves", -17.8, 1.0, 24, 0.006], ["Grass", -21.3, 1.8, -31, 0, 0.4],
	["ShopAwning", 4.2, 22.4, 74, 2.24, 0.74],
	["ClothesLine", -59.12, 41.55, -68, 1.1, 0.83],
	["BushPot", -8.8, 28.8, 45], ["Slab", -7.2, 28.55, -11, 0.006],
	["StreetLamp", -69.7, 52.6, -102], ["NoticeWall", -69.5, 55.9, -99],
	["Bench", -69.4, 58.2, -95], ["MarigoldPot", -69.8, 57.0, 21],
	["Bench", -19.2, 68.5, 15], ["WaterPot", -20.3, 68.8, 18],
	["Bench", 1.4, 68.7, -18], ["DryLeaves", 2.6, 68.9, 0, 0.006]
]

const TREE_RINGS := [
	[-57.4, 37.3, 1.1, 0.2], [-30.7, 34.2, 1.3, -0.3]
]
const RING_STONES := 6
const DRESSING_CELL := 32.0
const DRESSING_REACH := 32.0
const DRESSING_TREE_REACH := 50.0
const DRESSING_SOLIDS := ["PaanStall", "VegMat", "Bench", "CycleRickshaw", "PostBox", "HandCart",
	"WaterPot", "StoneWell", "NoticeWall", "ShoeRepair", "BarberCorner", "Scooter", "MudWall"]

const Things := preload("res://scripts/things.gd")


var _body: StaticBody3D
var _place: Transform3D


func build(city: Node3D, body: StaticBody3D, patches: SurfaceTool) -> void:
	_body = body
	var scene := (load(SET + ".glb") as PackedScene).instantiate()
	var meshes := {}
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		meshes[String(part.name)] = part.mesh
	var paint := load(SET + ".tres") as Material
	for batch in 5:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for row: Array in ITEMS:
			if row[4] != batch:
				continue
			var yaw := deg_to_rad(row[3])
			_place = Transform3D(Basis(Vector3.UP, yaw), Vector3(row[1], 0, row[2]))
			var mesh: Mesh = meshes[row[0]]
			tool.append_from(mesh, 0, _place)
			var size := mesh.get_aabb().size
			_solid(row[0], mesh)
			Shadows.patch(patches, _place.origin, Vector2(size.x, size.z) * 1.25, yaw, 0.48)
		for arrow: Array in ARROWS:
			var group := 0 if arrow[1] < 1 else 1
			if arrow[0] < -32 or arrow[1] > 35:
				group = 2 if arrow[0] > -33 else (3 if arrow[1] > 32 else 4)
			if group == batch:
				_arrow(tool, arrow, 1.7 if batch > 1 else 0.9)
		var part := MeshInstance3D.new()
		part.mesh = tool.commit()
		part.material_override = paint
		part.visibility_range_end = 40.0 + part.mesh.get_aabb().size.length() / 2.0
		city.add_child(part)
	scene.free()
	_dress(city, patches)


func _dress(city: Node3D, patches: SurfaceTool) -> void:
	var groups := {}
	for row: Array in DRESSING:
		_dress_spot(city, patches, groups, row)
	for ring: Array in TREE_RINGS:
		for i in RING_STONES:
			var angle: float = ring[3] + TAU * i / RING_STONES
			var x: float = ring[0] + sin(angle) * ring[2]
			var z: float = ring[1] + cos(angle) * ring[2]
			_dress_spot(city, patches, groups, ["PathStones", x, z, rad_to_deg(angle), 0, ring[2] * 0.75])
	for key: Array in groups:
		var part := Things.merge(groups[key], key[0])
		part.visibility_range_end = DRESSING_TREE_REACH if key[3] else DRESSING_REACH
		city.add_child(part)


func _dress_spot(city: Node3D, patches: SurfaceTool, groups: Dictionary, row: Array) -> void:
	var kind: String = row[0]
	var yaw := deg_to_rad(row[3])
	var y: float = row[4] if row.size() > 4 else 0.0
	var scale: float = row[5] if row.size() > 5 else 1.0
	var at := Vector3(row[1], y, row[2])
	var basis := Basis(Vector3.UP, yaw)
	var place := Transform3D(basis.scaled(Vector3.ONE * scale), at)
	var tree := kind in ["Neem", "Banyan"]
	var key := [Things.set_of(kind), floori(at.x / DRESSING_CELL), floori(at.z / DRESSING_CELL), tree]
	if not groups.has(key):
		groups[key] = []
	groups[key].append([kind, place])
	var bounds := Things.mesh(kind).get_aabb()
	_place = Transform3D(basis, at)
	if kind in DRESSING_SOLIDS:
		_box(bounds.get_center() * scale, bounds.size * scale)
	elif tree:
		var trunk := 1.7 if kind == "Banyan" else 0.6
		_box(Vector3.UP * 2.0 * scale, Vector3(trunk, 4.0, trunk) * scale)
		city._air.crown(kind, bounds, place)
	elif kind == "StreetLamp":
		_box(Vector3(0, 2.0, -0.79), Vector3(0.3, 4.0, 0.3))
		city.lamps.append(place * Vector3(0, 5.49, 0.72))
	elif kind == "StrawUmbrella":
		_box(Vector3.UP * 0.9, Vector3(0.15, 1.8, 0.15))
	if y == 0.0 and bounds.size.y > 0.45 and kind != "Grass":
		var size := Vector2(bounds.size.x, bounds.size.z) * scale
		Shadows.patch(patches, at, size * (0.22 if tree else 1.15), yaw, 0.44)


func _arrow(tool: SurfaceTool, row: Array, scale: float) -> void:
	var at := Transform3D(Basis(Vector3.UP, deg_to_rad(row[2])), Vector3(row[0], 0.006, row[1]))
	for p: Vector2 in [Vector2(-0.44, 0.1), Vector2(0, -0.5), Vector2(0.44, 0.1),
			Vector2(-0.14, 0.1), Vector2(0.14, 0.1), Vector2(0.14, 0.5),
			Vector2(-0.14, 0.1), Vector2(0.14, 0.5), Vector2(-0.14, 0.5)]:
		tool.set_normal(Vector3.UP)
		tool.set_uv(Vector2(0.9570, 0.1190) + p * Vector2(0.024, 0.029))
		tool.add_vertex(at * (Vector3(p.x, 0, p.y) * scale))


func _shape(solid: Shape3D, at := Vector3.ZERO) -> void:
	var owner := _body.create_shape_owner(_body)
	_body.shape_owner_set_transform(owner, _place.translated_local(at))
	_body.shape_owner_add_shape(owner, solid)


func _box(at: Vector3, size: Vector3) -> void:
	var box := BoxShape3D.new()
	box.size = size
	_shape(box, at)


func _hull(points: PackedVector3Array) -> void:
	var hull := ConvexPolygonShape3D.new()
	hull.margin = 0.001
	hull.points = points
	_shape(hull)


func _solid(kind: String, mesh: Mesh) -> void:
	var size := mesh.get_aabb().size
	match kind:
		"KickRamp", "LongRamp", "LandingRamp", "QuarterPipe":
			_track(kind, size)
		"BankTurn":
			# The first centimetre of the visual shell is a raised base.
			# Take only its ride surface and set the ends flush with the square.
			var faces := mesh.get_faces()
			var ride := PackedVector3Array()
			for j in range(0, faces.size(), 3):
				var normal := (faces[j + 2] - faces[j]).cross(faces[j + 1] - faces[j])
				if normal.y <= 0.0:
					continue
				for k in range(j, j + 3):
					ride.append(faces[k] - Vector3.UP * 0.01)
			var bank := ConcavePolygonShape3D.new()
			bank.set_faces(ride)
			_shape(bank)
		"RoofBlock":
			_box(Vector3(0, 1.1, 0), Vector3(3, 2.2, 3))
			_round(Vector3(0.9, 2.6, -0.9), 0.4, 0.8)
		"GapBridge":
			for x: float in [-2.5, 2.5]:
				_box(Vector3(x, 1.1, 0), Vector3(2, 2.2, 2))
		"StepPillars":
			for j in 3:
				var h := 0.6 + j * 0.4
				_box(Vector3((j - 1) * 2.8, h / 2, 0), Vector3(0.8, h, 0.8))
		"Scaffold":
			for j in 4:
				var h: float = [1, 2, 2.9, 3.8][j]
				_box(Vector3(j - 1.5, h - 0.12, 0), Vector3(1, 0.24, 2))
				# Cross rails keep the vault landing probe out from under the next deck.
				if j > 0:
					_box(Vector3(j - 1.85, h - 0.62, 0), Vector3(0.12, 0.14, 1.6))
				for x: float in [-0.4, 0.4]:
					for z: float in [-0.85, 0.85]:
						_box(Vector3(j - 1.5 + x, (h - 0.24) / 2, z), Vector3(0.1, h - 0.24, 0.1))
		"BeamPlank":
			_box(Vector3(0, 0.915, 0), Vector3(5, 0.17, 0.4))
			for x: float in [-1.8, 1.8]:
				_box(Vector3(x, 0.415, 0), Vector3(0.16, 0.83, 0.8))
		"RailBar":
			_box(Vector3(0, 0.94, 0), Vector3(2.5, 0.12, 0.12))
			for x: float in [-1.1, 1.1]:
				_box(Vector3(x, 0.44, 0), Vector3(0.12, 0.88, 0.12))
		"BarrelRow":
			for x: float in [-0.76, 0, 0.76]:
				_round(Vector3(x, 0.475, 0), 0.34, 0.95)
		"TyreStack":
			_round(Vector3(0, 0.39, 0), 0.45, 0.78)
		"RampSign":
			for x: float in [-0.67, 0.4]:
				_box(Vector3(x, 0.05, 0), Vector3(0.34, 0.1, 0.4))
				_box(Vector3(x, 0.5, 0), Vector3(0.1, 0.8, 0.1))
			_box(Vector3(-0.32, 1.2, 0), Vector3(1.36, 0.6, 0.14))
			var tip := PackedVector3Array()
			for z: float in [-0.07, 0.07]:
				tip.append_array([Vector3(0.36, 0.7, z), Vector3(1, 1.2, z), Vector3(0.36, 1.7, z)])
			_hull(tip)
		"HoopFire":
			for x: float in [-1.7, 1.7]:
				_box(Vector3(x, 0.825, 0), Vector3(0.6, 1.65, 0.8))
			for j in 36:
				var points := PackedVector3Array()
				for i in [j, j + 1]:
					var a: float = i * TAU / 36
					for r: float in [2.25, 2.5]:
						for z: float in [-0.15, 0.15]:
							points.append(Vector3(r * sin(a), 3.2 + r * cos(a), z))
				_hull(points)
		_:
			_box(Vector3.UP * size.y / 2, size)


func _round(at: Vector3, radius: float, height: float) -> void:
	var drum := CylinderShape3D.new()
	drum.radius = radius
	drum.height = height
	_shape(drum, at)


## Adjacent convex slices share their entire end section. No raised lip at ground level.
func _track(kind: String, size: Vector3) -> void:
	var steps := 32
	var previous := PackedVector3Array()
	for i in range(steps + 1):
		var t := float(i) / steps
		var a := t * PI / 2
		var section := PackedVector3Array()
		var rise := t * t if kind == "KickRamp" else t * (1 + t) / 2
		var run := t
		if kind == "QuarterPipe":
			rise = 1 - cos(a)
			run = sin(a)
		for side in 2:
			var top := Vector3((side - 0.5) * size.x, rise * size.y, (0.5 - run) * size.z)
			if kind == "LandingRamp":
				top.z *= -1
			section.append(top)
			section.append(Vector3(top.x, 0, top.z))
		if i > 0:
			_hull(previous + section)
		previous = section
