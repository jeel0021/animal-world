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
	["Grass_Mid", -43.7, 45.9, 40, 0, 0.38], ["Slab", -39.4, 47.9, 31, 0.006],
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
	# A garden follows the old, slightly crooked wall in the middle of the loop.
	["Neem", -41.8, 23.0, 19, 0, 0.77], ["Banyan", -39.0, 30.6, -83, 0, 0.74],
	["Gulmohar", -43.6, 33.4, 45, 0, 0.73], ["Neem", -37.6, 36.4, 145, 0, 0.76],
	["Neem", -34.6, 24.6, 11, 0, 0.62],
	["StoneWall", -42.2, 19.3, -33, 0, 0.84], ["StoneWall", -40.9, 18.5, -19, 0, 0.72],
	["StoneWall", -45.7, 28.7, 84, 0, 0.70], ["MudWall", -45.6, 30.1, 68, 0, 0.72],
	["StoneWall", -44, 37.7, 20, 0, 0.82], ["Bench", -42.3, 36.0, 57],
	["BushPot", -40.1, 27.2, 11], ["RoundBush", -39.2, 24.7, -39, 0, 0.6],
	["RoundBush", -42.7, 28.2, 79, 0, 0.76], ["RoundBush", -34.9, 27.1, -74, 0, 0.69],
	["Fern", -44.6, 22.1, 21, 0, 0.8], ["Fern", -44.5, 25.2, -38],
	["Fern", -40.6, 37.8, 16], ["Vine", -44.5, 37.85, -7, 0.04, 0.3],
	# Corners of the market tuck into the garden and the space west of the long ramp.
	["CoconutStall", -56.2, 30.7, 135], ["VegMat", -55.9, 33.2, -22],
	["FruitStand", -59.2, 34.7, -65], ["StrawUmbrella", -60.0, 33.1, -16, 0, 0.79],
	["PaanStall", -38.2, 41.3, -143], ["CoconutStall", -36.2, 44.4, 145],
	["VegMat", -34.2, 46.3, -51], ["HandCart", -33.3, 41.4, 106],
	["FruitStand", -36.1, 41.6, 170], ["StrawUmbrella", -37.5, 43.9, 87, 0, 0.89],
	["ShopAwning", -38.5, 42.05, 164, 2.15, 0.74], ["GrainBasket", -35.0, 43.5, 45],
	["ClayPots", -37.3, 45.3, -42], ["Sacks", -35.6, 42.6, 152, 0, 0.85],
	# Water and offerings beside the shaded market path.
	["PathStones", -56.2, 39.9, -8, 0, 0.8], ["PathStones", -56.2, 40.28, -8, 0.08, 0.67],
	["DrainGrate", -55.5, 39.1, -42, 0.003], ["DrainGrate", -46.9, 20.0, 15, 0.003],
	["DrainGrate", -43.2, 57.4, 89, 0.003], ["Grate", -34.5, 48.8, 15, 0.005],
	["RoadPatch", -22.1, 57.2, -12, 0.004], ["CrackLong", -39.2, 56.8, -77, 0.006],
	["WaterPot", -55.4, 42.0, -18, 0, 0.83], ["Bench", -54.7, 40.1, 64],
	["RuinedPillar", -39.0, 28.9, 20, 0, 0.23], ["TulsiPot", -39.0, 28.9, 20, 0.69, 0.72],
	["MarigoldPot", -39.7, 28.8, -38], ["MarigoldPot", -38.3, 28.8, 43, 0, 0.75],
	# The vehicles face out to the square. Seating faces the landing.
	["CycleRickshaw", -15.7, 59.2, 108], ["Scooter", -13.55, 59.9, 42],
	["CycleRickshaw", -11.9, 60.5, 137], ["Scooter", -9.8, 59.2, -16],
	["BrickPile", -18.0, 60.1, -107], ["SackRice", -17.8, 59.2, -29],
	["Bench", -40.4, 59.2, 150], ["Bench", -40.1, 60.3, -163],
	["Bench", -38.3, 59.3, 171], ["StrawUmbrella", -40.1, 59.6, -38],
	["ClayPots", -39.0, 60.4, 73], ["Bench", -35.8, 59.4, 121],
	["BrickPile", -37.6, 61.2, -25], ["StoneCairn", -36.8, 61.2, 13],
	["Neem", -69.2, 54.3, -34, 0, 0.75], ["BrickPile", -68.5, 59.9, 22],
	["StoneWall", -68.7, 51.6, -66, 0, 0.76], ["Grass", -69.3, 52.7, 21, 0, 0.57],
	["Neem", 8.1, 45.1, 57, 0, 0.66], ["Bench", 9.6, 47.3, -156],
	["VegMat", 5.7, 48.05, 63], ["HandCart", 8.9, 48.8, 128],
	["ClayPots", 10.7, 48.3, 91], ["DrainGrate", 5.4, 50.4, 82, 0.004],
	["BrickPile", 3.0, 60.5, -81], ["SackRice", 4.0, 60.7, -41],
	["Scooter", 6.6, 59.6, -45], ["Bench", 8.3, 60.35, -154],
	["VegMat", -58.6, 60.1, 118], ["HandCart", -61.4, 59.1, 63],
	["Bench", -56.45, 60.1, 150], ["BushPot", -57.1, 61.1, -25],
	["StrawUmbrella", -55.7, 46.1, 71], ["BrickPile", -57.3, 45.6, -36],
	["SackRice", -56.6, 45.8, 27], ["Bench", -55.3, 47.3, 6],
	["Gulmohar", -49.8, 69.2, -45, 0, 0.77], ["StoneWall", -51.8, 68.6, -22, 0, 0.78],
	["Bench", -48.6, 68.0, 137], ["BushPot", -47.5, 68.7, 45],
	["Neem", -48.0, 0.8, 36, 0, 0.67], ["StoneWall", -50.5, 1.8, 35, 0, 0.72],
	["BrickPile", -49.5, 2.9, -19], ["Bench", -51.6, 2.9, 2],
	["Bench", -51.3, 11.7, 157], ["BushPot", -50.3, 11.6, -42],
	["Bench", -19.2, 68.5, 15], ["WaterPot", -20.3, 68.8, 18],
	["Bench", 1.4, 68.7, -18], ["DryLeaves", 2.6, 68.9, 0, 0.006]
]

const TREE_RINGS := [
	[-57.4, 37.3, 1.1, 0.2], [-30.7, 34.2, 1.3, -0.3], [-39.0, 30.6, 1.45, 0.34]
]
const RING_STONES := 6
const DRESSING_CELL := 36.0
const DRESSING_REACH := 28.0
const DRESSING_TREE_REACH := 70.0
const DRESSING_SOLIDS := ["PaanStall", "VegMat", "Bench", "CycleRickshaw", "PostBox", "HandCart",
	"WaterPot", "StoneWell", "NoticeWall", "ShoeRepair", "BarberCorner", "Scooter",
	"MudWall", "StoneWall", "CoconutStall", "FruitStand", "BrickPile"]

# Surface, centre, radii, heading. Flat colour breaks use the existing ground
# textures and fade into the square, leaving the road and every contact unchanged.
const GROUND_PATCHES := [
	["Grass", -39.6, 28.8, 7.1, 10.1, -7],
	["Dirt", -41.8, 28.7, 2.05, 9.6, 17],
	["Grass", -34.0, 35.1, 3.2, 4.5, 29],
	["Dirt", -57.7, 29.2, 2.8, 8.2, 6],
	["Dirt", -36.6, 43.6, 6.0, 3.3, 12],
	["Paving", -57.3, 40.5, 2.4, 3.8, -14],
	["Paving", -37.7, 59.6, 6.5, 2.0, 5],
	["Dirt", -14.1, 59.8, 6.4, 2.2, -3],
	["Grass", -69.0, 55.2, 1.2, 5.7, 8],
	["Dirt", -68.9, 21.5, 1.8, 4.25, 0],
	["Dirt", -58.6, 60.3, 4.8, 2.7, -9],
	["Grass", -56.1, 45.9, 2.8, 1.9, -11],
	["Paving", -50.55, 44.0, 2.25, 13.5, 1],
	["Dirt", -49.5, 1.7, 5.3, 2.6, -5],
	["Paving", -49.7, 7.0, 8.8, 2.15, -2],
	["Grass", -50.2, 12.25, 2.3, 1.45, 17],
	["Grass", -49.2, 68.35, 4.5, 1.6, -14],
	["Grass", -39.1, 15.1, 3.0, 2.4, -27],
	["Dirt", 8.4, 47.4, 5.6, 3.2, 8],
	["Paving", 4.8, 59.8, 5.9, 2.25, -6],
	["Dirt", 4.3, 21.8, 4.0, 4.4, 16],
	["Paving", -25.1, 40.0, 2.1, 7.0, 11]
]
const PATCH_SEGMENTS := 18
const PATCH_LEVELS := ["Grass", "Dirt", "Paving"]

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
	_dress_ground(city)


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
		part.visibility_range_end = DRESSING_TREE_REACH if key[2] else DRESSING_REACH
		city.add_child(part)


func _dress_spot(city: Node3D, patches: SurfaceTool, groups: Dictionary, row: Array) -> void:
	var kind: String = row[0]
	var yaw := deg_to_rad(row[3])
	var y: float = row[4] if row.size() > 4 else 0.0
	var scale: float = row[5] if row.size() > 5 else 1.0
	var at := Vector3(row[1], y, row[2])
	var basis := Basis(Vector3.UP, yaw)
	var place := Transform3D(basis.scaled(Vector3.ONE * scale), at)
	var tree := kind in ["Neem", "Banyan", "Gulmohar"]
	var cell := Vector2i.ZERO if tree else Vector2i(floori(at.x / DRESSING_CELL), floori(at.z / DRESSING_CELL))
	var key := [Things.set_of(kind), cell, tree]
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
		city.trees.append([kind, place])
	elif kind == "StreetLamp":
		_box(Vector3(0, 2.0, -0.79), Vector3(0.3, 4.0, 0.3))
		city.lamps.append(place * Vector3(0, 5.49, 0.72))
	elif kind == "StrawUmbrella":
		_box(Vector3.UP * 0.9, Vector3(0.15, 1.8, 0.15))
	if y == 0.0 and bounds.size.y > 0.45 and not kind.begins_with("Grass"):
		var size := Vector2(bounds.size.x, bounds.size.z) * scale
		Shadows.patch(patches, at, size * (0.22 if tree else 1.15), yaw, 0.44)


func _dress_ground(city: Node3D) -> void:
	for layer in PATCH_LEVELS.size():
		var kind: String = PATCH_LEVELS[layer]
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for row: Array in GROUND_PATCHES:
			if row[0] == kind:
				_ground_patch(tool, row, 0.003 + layer * 0.0012)
		var material := (load("res://assets/surfaces/%s.tres" % kind) as StandardMaterial3D).duplicate() as StandardMaterial3D
		material.vertex_color_use_as_albedo = true
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.render_priority = -5 + layer
		var part := MeshInstance3D.new()
		part.name = "Park_%s" % kind
		part.mesh = tool.commit()
		part.material_override = material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		city.add_child(part)


func _ground_patch(tool: SurfaceTool, row: Array, height: float) -> void:
	var centre := Vector2(row[1], row[2])
	var radii := Vector2(row[3], row[4])
	var angle := deg_to_rad(row[5])
	var ring := PackedVector2Array()
	for i in PATCH_SEGMENTS:
		var t := TAU * i / PATCH_SEGMENTS
		var variation := 1.0 + 0.10 * sin(3.0 * t + angle) + 0.075 * cos(7.0 * t - angle)
		ring.append((Vector2(cos(t), sin(t)) * radii * variation).rotated(angle))
	var cobble: bool = row[0] == "Paving"
	var tone := Color(0.82, 0.77, 0.68) if cobble else Color.WHITE
	for i in PATCH_SEGMENTS:
		var a := ring[i]
		var b := ring[(i + 1) % PATCH_SEGMENTS]
		for point: Vector2 in [Vector2.ZERO, a * 0.74, b * 0.74,
			a * 0.74, a, b, a * 0.74, b, b * 0.74]:
			var edge := point == a or point == b
			var at := centre + point
			tool.set_color(Color(tone, 0.0 if edge else 0.96))
			tool.set_normal(Vector3.UP)
			tool.set_uv(at.rotated(0.2) / 2.4 if cobble else at / 4.0)
			tool.add_vertex(Vector3(at.x, height, at.y))


func _arrow(tool: SurfaceTool, row: Array, scale: float) -> void:
	var at := Transform3D(Basis(Vector3.UP, deg_to_rad(row[2])), Vector3(row[0], 0.006, row[1]))
	for p: Vector2 in [Vector2(-0.44, 0.1), Vector2(0, -0.5), Vector2(0.44, 0.1),
			Vector2(-0.14, 0.1), Vector2(0.14, 0.1), Vector2(0.14, 0.5),
			Vector2(-0.14, 0.1), Vector2(0.14, 0.5), Vector2(-0.14, 0.5)]:
		tool.set_normal(Vector3.UP)
		tool.set_uv(Vector2(0.55957, 0.17570) + p * Vector2(0.024, 0.029))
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
