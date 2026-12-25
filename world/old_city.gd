extends Node3D
## The first finished block: a square to start in, a bazaar street going north, a main road and a ring of trees.
## Everything stands on a table of places. Things that never move are merged per 32 m cell, so a street costs few draws.
## North is -Z. A house stands at the middle of its front wall and looks along its yaw (0 is south, PI / 2 is east).

const Island := preload("res://world/island.gd")
const Users := preload("res://scripts/road_users.gd")
const Roads := preload("res://world/old_roads.gd")
const StuntPark := preload("res://world/stunt_park.gd")
const Things := preload("res://scripts/things.gd")
const Shadows := preload("res://scripts/ground_shadows.gd")

const SPAWN := Vector3(0.0, 0.1, 6.0)
const PRACTICE := Vector3(-14.0, 0.1, 16.0)
const STUNT := Vector3(14.0, 0.1, 54.0)  ## first gate of the park's vehicle loop, facing west
## who, brave, place, yaw (0 looks north), what they do, and where they walk to and back
const PEOPLE := [
	["Langur", false, Vector3(16.0, 0.1, 0.8), PI, "talk"],
	["Goat", false, Vector3(13.2, 0.1, 2.9), -0.8, "idle"],
	["Fox", false, Vector3(3.9, 0.1, -31.0), PI / 2.0, "talk"],
	["Buffalo", false, Vector3(2.3, 0.1, -31.3), -PI / 2.0, "idle"],
	["Wolf", true, Vector3(-3.6, 0.1, -58.0), -PI / 2.0, "idle"],
	["Lion", true, Vector3(-11.0, 0.1, -12.6), 0.0, "idle", Vector3(20.0, 0.1, -12.6)],
	["Lioness", true, Vector3(-1.2, 0.1, -29.0), 0.0, "idle", Vector3(-1.2, 0.1, -74.0)],
	["Fox", false, Vector3(3.0, 0.1, -112.0), 0.0, "idle", Vector3(3.0, 0.1, -36.0)],
	["Goat", false, Vector3(-3.0, 0.1, -42.0), 0.0, "idle", Vector3(-3.0, 0.1, -110.0)],
	["Buffalo", false, Vector3(1.0, 0.1, -84.0), 0.0, "idle", Vector3(1.0, 0.1, 24.0)],
]
## The police drive this loop, on the left side of the road.
const PATROL: Array[Vector3] = [
	Vector3(20.0, 0.1, -17.2), Vector3(-20.0, 0.1, -17.2), Vector3(-58.0, 0.1, -17.0), Vector3(-63.0, 0.1, -20.2), Vector3(-58.0, 0.1, -23.0),
	Vector3(-20.0, 0.1, -22.6), Vector3(28.0, 0.1, -22.6), Vector3(32.6, 0.1, -26.9), Vector3(36.5, 0.1, -31.0),
	Vector3(36.5, 0.1, -60.0), Vector3(36.5, 0.1, -100.0), Vector3(40.0, 0.1, -106.0),
	Vector3(44.0, 0.1, -100.0), Vector3(43.0, 0.1, -60.0), Vector3(43.0, 0.1, -32.0),
	Vector3(46.9, 0.1, -26.9), Vector3(49.8, 0.1, -20.0), Vector3(46.9, 0.1, -13.1),
	Vector3(40.0, 0.1, -10.2), Vector3(33.1, 0.1, -13.1), Vector3(28.0, 0.1, -17.2)]
const HALF := 150.0  ## the block ends here
const CELL := 32.0
const FAR := 330.0  ## the tea shop has no skyline substitute
const TALL := 74.0  ## poles, lamps and signs
const SMALL := 34.0  ## things lower than a person are smaller than a few points further away
const TILE := 2.0  ## ground squares
const SOUTH := 0.0
const EAST := PI / 2.0
const NORTH := PI
const WEST := -PI / 2.0

## name: width along the street
const Cover := preload("res://world/cover.gd")
const HOUSES := {"shop_house/ShopHouse": 5.4, "sweet_shop/SweetShop": 7.2, "garage/Garage": 8.8, "apartment/Apartment": 9.0, "haveli/Haveli": 9.4}
const SURFACES := {"Paving": 4.0, "Dirt": 6.0, "Grass": 5.0}  ## metres one picture covers
const SOLID := ["CoconutStall", "Planter", "NewsStand", "Barrier", "Bench", "FruitStand", "HandCart", "WaterPot", "OilDrum", "TyreStack", "FoldingTable", "Transformer", "Charpoy", "Bin", "Drum", "AirCooler", "HandPump", "TulsiPot", "LeafPot", "BushPot", "Rocks", "Sacks", "VegCrate"]
const POLES := {"PowerPole": 0.35, "StreetLamp": 0.3, "Palm": 0.5, "Neem": 0.6, "Gulmohar": 0.6, "Banyan": 1.7}

var lamps := PackedVector3Array()

var _boxes := {}
var _body := StaticBody3D.new()
var _air := preload("res://world/overhead.gd").new()
var trees := []  ## [kind, place], the island shows them with every twig near the camera
var _cells := {}
var _wall_mats := {}
var houses := []  ## kind, place and look of every building, for the skyline and for hiding what stands behind them
var _patches := SurfaceTool.new()  # ground shadows
var _wires := PackedVector3Array()
var _rnd := RandomNumberGenerator.new()


func _ready() -> void:
	name = "OldCity"
	_rnd.seed = 7
	add_child(_body)
	add_child(_air)
	_patches.begin(Mesh.PRIMITIVE_TRIANGLES)
	if not Island.old_city_terrain:
		_ground()
	_square()
	StuntPark.new().build(self, _body, _patches)
	_bazaar()
	_main_road()
	_green()
	_loose()
	_commit()
	var cover := Cover.new()
	cover.build_few(houses)
	add_child(cover)


# ---------- ground

static func surface_at(x: float, z: float) -> String:
	if x >= 34.0 and x < 46.0 or z >= -24.0 and z < -16.0:
		return ""  # the island road mesh fills this opening
	if absf(x) < 22.0 and z >= -16.0 and z < 30.0 or absf(x) < 6.0 and z < -24.0 and z >= -118.0:
		return "Paving"
	if x >= -70.0 and x < 22.0 and z >= 42.0 and z < 70.0 or x >= -70.0 and x < -34.0 and z >= 0.0 and z < 42.0:
		return "Paving"
	if x > 6.0 and x < 34.0 and z < -24.0 and z > -120.0 or x < -6.0 and x > -16.0 and z < -24.0 and z > -120.0 or absf(x) < 32.0 and z >= -30.0 and z < 40.0 or x >= 46.0 and x < 58.0:
		return "Dirt"
	if x < -34.0 or x > 60.0 or z < -130.0 or z > 44.0:
		return "Paving"  # the lanes of the island's Old City
	return "Grass"


## The name of a place in this block, for the app. Empty outside it.
static func place(at: Vector3) -> String:
	if maxf(absf(at.x), absf(at.z)) > HALF:
		return ""
	if at.x >= 30.0 and at.x < 50.0:
		return "Main road"
	if at.z >= -26.0 and at.z < -15.0:
		return "Cross road"
	if absf(at.x) < 22.0 and at.z >= -15.0 and at.z < 32.0:
		return "Old square"
	if absf(at.x) < 8.0 and at.z < -26.0 and at.z > -120.0:
		return "Bazaar"
	return "Old City"


## Squares of the same surface in a row become one strip, so the ground has no overlaps and few triangles.
func _ground() -> void:
	var tools := {}
	for surface: String in SURFACES:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		tool.set_normal(Vector3.UP)
		tools[surface] = tool
	var z := -HALF
	while z < HALF:
		var from := -HALF
		var kind := surface_at(from + 1.0, z + 1.0)
		var x := -HALF + TILE
		while x <= HALF:
			var next := surface_at(x + 1.0, z + 1.0) if x < HALF else ""
			if next != kind or x - from >= 20.0:
				if not kind.is_empty():
					_strip(tools[kind], from, x, z, SURFACES[kind])
				from = x
				kind = next
			x += TILE
		z += TILE
	for surface: String in tools:
		var part := MeshInstance3D.new()
		part.mesh = tools[surface].commit()
		part.material_override = load("res://assets/surfaces/%s.tres" % surface) as Material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(part)
	_wall(Vector3(0.0, -0.5, 0.0), Vector3(HALF * 2.0, 1.0, HALF * 2.0))


func _strip(tool: SurfaceTool, x0: float, x1: float, z: float, size: float) -> void:
	for corner: Vector2 in [Vector2(x0, z), Vector2(x1, z), Vector2(x1, z + TILE), Vector2(x0, z), Vector2(x1, z + TILE), Vector2(x0, z + TILE)]:
		if corner.x == 34.0 or corner.x == 46.0:
			corner.x += (2.0 if corner.x == 34.0 else -2.0) * Roads.taper(corner.y)
		tool.set_uv(corner / size)
		tool.add_vertex(Vector3(corner.x, 0.0, corner.y))


# ---------- places

func _square() -> void:
	# Original camera wall.
	_block(Vector3(12.0, 1.25, -8.0), Vector3(8.0, 2.5, 0.4), "Brick")
	_row(Vector3(-24.0, 0.0, 28.0), Vector3.FORWARD, EAST, ["haveli/Haveli", "sweet_shop/SweetShop", "shop_house/ShopHouse", "apartment/Apartment"])
	_row(Vector3(-20.0, 0.0, 34.0), Vector3.RIGHT, NORTH, ["shop_house/ShopHouse", "apartment/Apartment", "haveli/Haveli", "shop_house/ShopHouse", "sweet_shop/SweetShop"])
	_row(Vector3(25.0, 0.0, 28.0), Vector3.FORWARD, WEST, ["garage/Garage", "shop_house/ShopHouse", "haveli/Haveli"])
	_house("chai_tapri/ChaiTapri", Vector3(16.0, 0.0, -2.0), SOUTH)
	for spot in [["Bench", 13.0, 1.2, 0.0], ["Bench", 18.6, 1.4, 0.4], ["PlasticChair", 12.0, -1.0, 1.4], ["Stool", 14.0, 0.0, 0.0], ["GlassTray", 13.0, 1.2, 0.0, 0.5],
			["Bin", 19.4, -2.5, 0.0], ["WaterPot", 18.6, -2.8, 0.2], ["Banyan", -19.0, -6.0, 0.6],
			["StreetLamp", -7.0, 2.0, EAST], ["StreetLamp", 7.0, 2.0, WEST], ["StreetLamp", -7.0, 20.0, EAST], ["StreetLamp", 7.0, 20.0, WEST],
			["LeafPot", -8.0, -14.5, 0.0], ["BushPot", 8.0, -14.5, 0.0], ["LeafPot", -20.0, 29.0, 0.0], ["BushPot", 20.6, 29.0, 0.0], ["MarigoldPot", 9.0, 29.3, 0.0], ["TulsiPot", -10.6, 29.4, 0.0],
			["Puddle", -4.0, 13.0, 0.7], ["DryLeaves", -19.0, -12.0, 2.0], ["Slab", 9.0, 9.0, 0.2], ["Crack", 1.0, 24.0, 1.0],
			["HandCart", 18.5, 12.0, -0.5], ["TyreStack", 23.4, 19.0, 0.0], ["TyreStack", 23.3, 20.0, 0.4], ["OilDrum", 23.6, 17.7, 0.0], ["ToolBox", 23.2, 25.4, WEST], ["Jack", 22.6, 21.6, 0.7], ["JerryCan", 23.4, 26.2, WEST]]:
		_put(spot)


func _bazaar() -> void:
	var west := ["shop_house/ShopHouse", "haveli/Haveli", "sweet_shop/SweetShop", "apartment/Apartment", "shop_house/ShopHouse", "sweet_shop/SweetShop", "haveli/Haveli", "shop_house/ShopHouse", "apartment/Apartment", "shop_house/ShopHouse"]
	var east := ["sweet_shop/SweetShop", "shop_house/ShopHouse", "apartment/Apartment", "shop_house/ShopHouse", "haveli/Haveli", "garage/Garage", "shop_house/ShopHouse", "haveli/Haveli", "sweet_shop/SweetShop", "apartment/Apartment"]
	_row(Vector3(-6.4, 0.0, -27.0), Vector3.FORWARD, EAST, west)
	_row(Vector3(6.4, 0.0, -27.0), Vector3.FORWARD, WEST, east)
	_row(Vector3(-9.0, 0.0, -121.0), Vector3.RIGHT, SOUTH, ["apartment/Apartment", "haveli/Haveli"])
	# street life in front of the houses, on both sides
	var stalls := ["FruitStand", "Sacks", "VegCrate", "TulsiPot", "Bench", "Drum", "MarigoldPot", "AirCooler", "WaterPot", "BushPot", "FoldingTable", "ClayPots", "LeafPot", "Charpoy"]
	for i in 26:
		var side := -1.0 if i % 2 == 0 else 1.0
		var facing := EAST if side < 0.0 else WEST
		_put([stalls[(i * 5) % stalls.size()], side * _rnd.randf_range(4.7, 5.2), -29.0 - i * 3.3, facing + _rnd.randf_range(-0.12, 0.12)])
	for i in 4:
		_put(["StreetLamp", -5.4 if i % 2 else 5.4, -36.0 - i * 22.0, EAST if i % 2 else WEST])
	for i in 5:
		_pole(Vector3(-5.6, 0.0, -26.0 - i * 21.0), 0.0)
	for spot in [["Manhole", 0.6, -40.0, 0.0], ["Grate", 3.2, -61.0, 0.0], ["Puddle", -1.6, -54.0, 0.5], ["Crack", 1.4, -73.0, 0.9], ["DryLeaves", -2.4, -83.0, 0.4], ["Slab", 2.0, -95.0, 0.3], ["DryLeaves", 2.6, -47.0, 1.7],
			["Transformer", -5.4, -47.6, EAST, 3.6], ["Garlands", 6.2, -30.6, WEST, 2.0], ["SignBoard", -6.1, -44.8, EAST, 2.9], ["SignBoard", 6.1, -39.0, WEST, 2.9], ["ClothesLine", 6.2, -54.0, WEST, 5.0], ["Scales", -5.0, -30.6, EAST, 0.0],
			["Bougainvillea", -6.35, -51.5, EAST, 4.2], ["Bougainvillea", 6.35, -66.0, WEST, 4.4], ["Vine", 6.35, -85.0, WEST, 5.2], ["Vine", -6.35, -77.5, EAST, 5.0], ["MeterBox", 6.38, -47.0, WEST, 1.3], ["MeterBox", -6.38, -61.2, EAST, 1.3], ["Dish", 9.0, -35.0, 0.6, 8.0]]:
		_put(spot)


func _main_road() -> void:
	_row(Vector3(47.6, 0.0, 30.0), Vector3.FORWARD, WEST, ["apartment/Apartment", "shop_house/ShopHouse", "garage/Garage", "sweet_shop/SweetShop"])
	_row(Vector3(47.6, 0.0, -30.0), Vector3.FORWARD, WEST, ["haveli/Haveli", "shop_house/ShopHouse", "sweet_shop/SweetShop", "apartment/Apartment", "garage/Garage", "shop_house/ShopHouse"])
	_row(Vector3(32.4, 0.0, -34.0), Vector3.FORWARD, EAST, ["garage/Garage", "apartment/Apartment", "shop_house/ShopHouse", "haveli/Haveli", "sweet_shop/SweetShop"])
	for i in 7:
		_put(["StreetLamp", 33.85, 60.0 - i * 30.0, EAST])
		_pole(Vector3(47.0, 0.0, 55.0 - i * 28.0), 0.0)
	for spot in [["StreetLamp", 22.0, -10.0, EAST], ["StreetLamp", 60.0, -9.0, WEST],
			["StreetLamp", 26.0, -127.0, EAST], ["StreetLamp", 54.0, -120.0, WEST]]:
		_put(spot)
	# Keep Main road clear, including loose props.
	for spot in [["Barrier", 33.4, 44.0, EAST], ["Barrier", 33.4, 41.6, EAST], ["HandPump", 31.4, -28.4, 0.0], ["Bucket", 30.8, -27.8, 0.0], ["RoofTank", 28.0, -88.0, 0.0], ["BambooFrame", 31.6, -83.0, EAST]]:
		_put(spot)


	# The two 2 m pavements narrow at the shops. Keep the doors open.
	for side: float in [-1.0, 1.0]:
		var facing := EAST if side < 0.0 else WEST
		for spot in (WEST_STREET if side < 0 else EAST_STREET):
			_put([spot[0], 40.0 + side * spot[1], spot[2], facing])
		for z in [-114,-104,-94,-84,-72,-64,-52,-39,-31]:
			_put(["DryLeaves" if z % 4 else "Crack", 40.0 + side * 6.65, z, facing])
		for z in [-147.0, -142.0, -137.0, -131.0, -125.0]:
			_put(["Bollard", 40.0 + side * (Roads.half_width(true, z) + 1.0), z, facing])
		for x in [-38,-29,-19,18,27,55,63]:
			_put(["DryLeaves" if x % 2 else "Crack", x, -20.0 + side * 5.0, facing])
		for x in [-146,-137,-128,-119,-110,-101,-92,-83,-74,-65,-54,-44,70,80,90,100,110,120,130,140,148]:
			_put([["Planter", "BushPot", "LeafPot", "Bollard", "MarigoldPot", "TulsiPot"][posmod(floori(x / 9.0) + (3 if side > 0 else 0), 6)], x, -20.0 + side * 7.0, NORTH if side > 0 else SOUTH])


const WEST_STREET := [
	["MudWall", 10, 36], ["BushPot", 9, 39], ["FruitStand", 10, 48], ["WaterPot", 9, 50],
	["Bench", 9, 54], ["CycleRickshaw", 10, 57], ["Neem", 10, 64], ["Bin", 9, 68],
	["ShoeRepair", 10, 72], ["Stool", 9, 74], ["NoticeWall", 10, 78], ["Scooter", 10, 81],
	["StreetLamp", 9, 89], ["PaanStall", 10, 92], ["Bench", 10, 95], ["Bicycle", 10, 98],
	["Gulmohar", 10, 103], ["WaterPot", 9, 106], ["PostBox", 9, 112], ["StreetLamp", 9, 119],
	["Neem", 10, 128], ["NewsStand", 10, 137], ["BushPot", 9, 141], ["StreetLamp", 9, 148]
]

const EAST_STREET := [
	["StreetLamp", 9, 39], ["HandCart", 10, 42], ["Planter", 9, 46], ["PostBox", 9, 54],
	["Gulmohar", 10, 61], ["PaanStall", 10, 66], ["Bench", 10, 70], ["Bicycle", 10, 73],
	["WaterPot", 9, 77], ["Neem", 10, 81], ["VegMat", 10, 85], ["Bucket", 9, 87],
	["StreetLamp", 9, 92], ["CoconutStall", 10, 96], ["Stool", 9, 99], ["Scooter", 10, 104],
	["Palm", 10, 110], ["HandCart", 10, 113], ["StreetLamp", 9, 119], ["BarberCorner", 10, 123],
	["Bench", 10, 126], ["Bicycle", 10, 129], ["Neem", 10, 136], ["MudWall", 10, 142], ["StreetLamp", 9, 148]
]


## Trees and grass inside the block.
func _green() -> void:
	for i in 9:
		_put([["Neem", "Palm", "Gulmohar"][i % 3], 20.0 + _rnd.randf_range(-3.0, 3.0), -34.0 - i * 9.5, _rnd.randf() * TAU])
	# Each tuft falls anywhere in its own patch of ground, so there are no heaps and no bare corners.
	for i in 240:
		var at := Vector3(-70.0 + (i % 8 + _rnd.randf()) * 17.5, 0.0, -125.0 + (i / 8 + _rnd.randf()) * 6.5)
		var kind := surface_at(at.x, at.z)
		if absf(at.x - 40.0) < 8.0 or absf(at.z + 20.0) < 7.0:
			continue
		if kind == "Grass" or kind == "Dirt" and i % 3 == 0 and at.z < -26.0 and at.x > 15.0:
			_put([["Grass_Mid", "Grass_Mid", "Fern_Mid", "Grass_Mid", "Rocks"][i % 5], at.x, at.z, _rnd.randf() * TAU, 0.0, _rnd.randf_range(0.8, 1.5)])


## Things that fall over and roll when hit.
func _loose() -> void:
	for i in 5:
		_toss("WoodCrate", Vector3(55.0 + i, 0.42, -29.0), 8.0)
	for spot in [["Boxes", 10.5, -12.0], ["Boxes", -5.0, -33.6], ["Boxes", 4.8, -56.0], ["WoodCrate", 5.0, -43.4], ["ClayPots", -4.7, -40.0], ["ClayPots", 4.8, -78.0], ["GasCylinder", 14.2, -2.6], ["Cone", 32.9, 21.0], ["Cone", 32.9, 19.0], ["OilDrum", 22.0, 24.2], ["Drum", 5.0, -69.4], ["Cone", 32.9, 23.0]]:
		_toss(spot[0], Vector3(spot[1], 0.5, spot[2]), 5.0 if spot[0] != "OilDrum" else 14.0)


# ---------- tools

func _row(at: Vector3, along: Vector3, yaw: float, kinds: Array) -> void:
	for house: String in kinds:
		var width: float = HOUSES[house]
		_house(house, at + along * width / 2.0, yaw)
		at += along * (width + 0.12)


func _house(house: String, at: Vector3, yaw: float) -> void:
	var path := "res://assets/" + house
	var scene := (load(path + ".glb") as PackedScene).instantiate() as Node3D
	var place := Transform3D(Basis(Vector3.UP, yaw), at)
	var visual := scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var part := MeshInstance3D.new()
	part.mesh = visual.mesh
	if ResourceLoader.exists(path + "_Row.glb"):  # the light body for houses in a row
		var light := (load(path + "_Row.glb") as PackedScene).instantiate()
		part.mesh = (light.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		light.free()
	var mat := load(path + ".tres") as Material
	if mat is StandardMaterial3D:
		if not _wall_mats.has(house):
			var original := mat as StandardMaterial3D
			var paint := ShaderMaterial.new()
			if house == "apartment/Apartment":
				paint.shader = preload("res://world/windows.gdshader")
				paint.set_shader_parameter("village", false)
			else:
				paint.shader = preload("res://world/wall_base.gdshader")
			paint.set_shader_parameter("paint", original.albedo_texture)
			paint.set_shader_parameter("rma", original.roughness_texture)
			_wall_mats[house] = paint
		mat = _wall_mats[house]
	part.material_override = mat
	part.transform = place
	part.visibility_range_end = FAR  # a house with a light copy ends sooner, see main.gd
	add_child(part)
	houses.append([house.get_slice("/", 0), place, part])
	for solid: CollisionShape3D in scene.find_children("*", "CollisionShape3D", true, false):
		var spot := Transform3D.IDENTITY
		var up: Node = solid
		while up != scene:
			spot = (up as Node3D).transform * spot
			up = up.get_parent()
		_solid(solid.shape, place * spot)
	scene.free()


## Metres from which a thing is worth drawing.
static func _seen_from(thing: String) -> float:
	return TALL if POLES.has(thing) else SMALL


## spot: name, x, z, yaw, height above the ground, size
func _put(spot: Array) -> void:
	var thing: String = spot[0]
	var size: float = spot[5] if spot.size() > 5 else 1.0
	var at := Vector3(spot[1], spot[4] if spot.size() > 4 else 0.0, spot[2])
	var base := at + Basis(Vector3.UP, spot[3]) * Vector3(0, 0, -0.79 if thing == "StreetLamp" else 0.0)
	if _on_circle(base):
		return
	var floor_y := maxf(Roads.foot(base.x, base.z), Island.height(base.x, base.z))
	at.y += floor_y
	var place := Transform3D(Basis(Vector3.UP, spot[3]).scaled(Vector3.ONE * size if thing != "Hump" else Vector3(size, 1.0, 1.0)), at)
	var key := [Things.set_of(thing), floori(at.x / CELL), floori(at.z / CELL), _seen_from(thing)]
	if not _cells.has(key):
		_cells[key] = []
	_cells[key].append([thing, place])
	if thing in SOLID or Things.set_of(thing) in ["street_old", "street_wild"]:
		var box := Things.mesh(thing).get_aabb()
		_wall(place * box.get_center(), box.size * size, spot[3])
	elif POLES.has(thing):
		_wall(place * Vector3(0.0, 2.0, -0.79 if thing == "StreetLamp" else 0.0), Vector3(POLES[thing], 4.0, POLES[thing]) * size)
	var bounds := Things.mesh(thing).get_aabb()
	if thing in ["Neem", "Palm", "Gulmohar", "Banyan"]:
		_air.crown(thing, bounds, place)
		trees.append([thing, place])
	if at.y == floor_y and bounds.size.y > 0.2 and not thing.begins_with("Grass"):
		var wide := Vector2(bounds.size.x, bounds.size.z) * size
		if POLES.has(thing):
			wide = Vector2.ONE * float(POLES[thing]) * size * 3.0  # only the foot, not the arms or the crown
		var foot := place * (Vector3(0.0, 0.0, -0.79 if thing == "StreetLamp" else 0.0) if POLES.has(thing) else bounds.get_center())
		Shadows.patch(_patches, Vector3(foot.x, floor_y, foot.z), wide * 1.4, spot[3], 0.55)
	if thing == "StreetLamp":
		lamps.append(place * Vector3(0.0, 5.49, 0.72))


static func _on_circle(at: Vector3) -> bool:
	var point := Vector2(at.x, at.z)
	return point.distance_to(Vector2(40, -20)) < 12.7 or point.distance_to(Vector2(40, -117)) < 11.4


func _pole(at: Vector3, yaw: float) -> void:
	if _on_circle(at):
		return
	_put(["PowerPole", at.x, at.z, yaw])
	at.y += maxf(Roads.foot(at.x, at.z), Island.height(at.x, at.z))
	for arm in [-0.75, 0.75]:
		_wires.append(at + Vector3(arm, 7.75, 0.0))


func _wall(at: Vector3, size: Vector3, yaw := 0.0) -> void:
	if not _boxes.has(size):
		var box := BoxShape3D.new()
		box.size = size
		_boxes[size] = box
	_solid(_boxes[size], Transform3D(Basis(Vector3.UP, yaw), at))


func _solid(shape: Shape3D, pose: Transform3D) -> void:
	var owner := _body.create_shape_owner(_body)
	_body.shape_owner_set_transform(owner, pose)
	_body.shape_owner_add_shape(owner, shape)


func _block(at: Vector3, size: Vector3, surface: String) -> void:
	_wall(at, size)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for axis in 3:
		for side in [-1.0, 1.0]:
			var normal := Vector3.ZERO
			normal[axis] = side
			var across := Vector3.FORWARD if axis == 0 else Vector3.RIGHT
			var up := Vector3.BACK if axis == 1 else Vector3.UP
			if across.cross(up).dot(normal) < 0.0:
				across = -across
			for corner: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1)]:
				var point: Vector3 = (normal + across * corner.x + up * corner.y) * size / 2.0
				tool.set_normal(normal)
				tool.set_uv(Vector2(point.dot(across), -point.dot(up)) / 1.4)
				tool.add_vertex(point)
	var part := MeshInstance3D.new()
	part.mesh = tool.commit()
	part.material_override = load("res://assets/surfaces/%s.tres" % surface) as Material
	part.position = at
	add_child(part)


func _toss(thing: String, at: Vector3, mass: float) -> void:
	var body := RigidBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 1 | 4 | 8
	body.mass = mass
	var part := Things.node(thing)
	part.visibility_range_end = SMALL
	body.add_child(part)
	var bounds := Things.mesh(thing).get_aabb()
	var box := BoxShape3D.new()
	box.size = bounds.size * 0.96
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = bounds.get_center()
	body.add_child(shape)
	body.position = Vector3(at.x, Roads.foot(at.x, at.z) + 0.03, at.z)
	body.add_to_group("grounded")
	body.tree_entered.connect(Users.renew)
	body.tree_exited.connect(Users.renew)
	body.set_meta("patch", Vector2(bounds.size.x, bounds.size.z) * 1.4)
	add_child(body)


## Hands the collected things to the renderer: one mesh per set, cell and distance, all ground shadows as one and all wires as one.
func _commit() -> void:
	var dark := MeshInstance3D.new()
	dark.mesh = _patches.commit()
	dark.material_override = Shadows.paint()
	dark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dark)
	add_child(Shadows.new())
	for key: Array in _cells:
		var part := Things.merge(_cells[key], key[0])
		if key[0] == "nature":
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		part.visibility_range_end = key[3] + CELL / 2.0  # measured from the middle of the cell
		add_child(part)
	var lines := PackedVector3Array()
	for i in _wires.size() - 2:
		var a := _wires[i]
		var b := _wires[i + 2]
		if a.distance_to(b) > 30.0:
			continue
		for step in 8:
			for q: float in [step / 8.0, (step + 1) / 8.0]:
				lines.append(a.lerp(b, q) + Vector3.DOWN * 0.9 * 4.0 * q * (1.0 - q))
	_air.wires(lines)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = lines
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arrays)
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color(0.06, 0.055, 0.05)
	var wires := MeshInstance3D.new()
	wires.mesh = mesh
	wires.material_override = black
	wires.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(wires)
