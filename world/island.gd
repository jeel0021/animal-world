extends Node3D
## The whole island. Made by scripts/world/island.py from the approved map picture.
## Far away: one simple ground, plain boxes for houses and plain crowns for trees. Around the player: tiles of 250 m
## with real houses, trees and solid ground. Everything that takes time is prepared on another thread.

const Overhead := preload("res://world/overhead.gd")
const Signals := preload("res://world/signals.gd")
var signals := Signals.new()
var _highway := preload("res://world/highway_bits.gd").new()
var _windows := {}
const OF_STONE := ["city_wall", "city_wall_tower", "city_gate", "fort_gate", "fort_tower", "fort_ruin", "fort_wall_broken", "red_temple", "temple_tower", "round_dome", "mahal", "step_tower", "dam", "sea_wall"]
const OF_WOOD := ["village_hut", "farm_barn", "watch_hut", "hideout", "chai_tapri", "beach_cafe", "hill_lodge", "fish_pier", "pan_shop", "juice_stall"]
const NO_WALL_BAND := ["tower_glass", "tower_round", "tower_spire", "tower_slant", "tower_fins", "tower_slab", "cargo_ship", "airliner", "small_plane", "tug_boat", "jet_bridge", "port_crane", "cricket_ground", "sea_wall", "fish_pier", "storage_tank", "chimney", "control_tower"]
const Things := preload("res://scripts/things.gd")
const Fade := preload("res://scripts/fade.gd")
const Cover := preload("res://world/cover.gd")
const Shadows := preload("res://scripts/ground_shadows.gd")
const GrassCover := preload("res://world/grass.gd")
const PATH := "res://assets/island/"
const TILE := 250.0
const SOLID_REACH := 60.0  ## metres of solid ground at once after a start or a journey, more than people stay awake
const CHUNK := 500.0  ## far ground pieces
const AHEAD := 7.0  ## seconds a bird looks ahead for land to load
const CELL := 62.5  ## near things are grouped per cell, so the ones behind the camera cost nothing
const MEAN := ["#60841b", "#edc77f", "#305a21", "#525024", "#756e66", "#55753c", "#745e48", "#634326", "#45413e", "#9fa09d", "#9f694d", "#7e6c55", "#a99017", "#578438", "#566f14", "#3d6230"]
## Metres one picture covers. Real sizes: concrete slab 1.5 m, paving brick 0.4 by 0.2 m, stone sett 0.6 by 0.45 m.
const SIZE := [4.0, 5.0, 4.0, 5.0, 9.0, 8.0, 4.0, 5.0, 5.0, 3.0, 1.2, 1.5, 4.0, 6.0, 9.0, 9.0]
const SLOPE := 0.9  ## metres a pavement takes to run out into the land
const STONE := 9  ## concrete, for bridges
const BANK := 6
## kind of building: model, when it is made. The others stand as plain boxes until then.
const SHOPS := [
	"pan_shop", "cafe", "pizza_shop", "burger_shop", "juice_stall", "dhaba", "salon",
	"kirana", "mart", "medical_store", "mobile_shop", "petrol_pump", "tyre_shop",
]
const MODELS := SHOPS + [
	"chai_tapri", "shop_house", "haveli", "apartment", "sweet_shop", "garage", "tower_glass", "tower_round",
	"tower_flats", "office", "mall", "city_shops", "warehouse", "containers", "village_house", "village_hut",
	"farm_barn", "lake_house", "beach_house", "beach_cafe", "hill_lodge", "watch_hut", "hideout",
	"step_tower", "mahal", "dome_hall", "red_temple", "round_dome", "fort_tower", "fort_gate", "city_gate", "dam", "stadium",
	"factory", "blue_shed", "storage_tank", "chimney", "terminal", "hangar", "control_tower",
	"lighthouse", "port_crane", "cargo_ship", "airliner", "small_plane", "metro_station",
	"tile_house_a", "tile_house_b", "tile_house_low", "keeper_house", "plant_tower", "tower_spire",
	"tower_slant", "tower_fins", "tower_slab", "office_wing", "office_small", "civic_hall",
	"jet_bridge", "air_service", "air_cargo", "fort_wall_broken", "fort_ruin",
	"cricket_ground", "sea_wall", "city_wall", "city_wall_tower", "temple_tower", "tile_house_c",
	"plant_block", "pipe_yard", "grey_hall", "tug_boat", "fish_pier",
]  ## each is assets/<name>/<Name>.glb, a missing one stands as a plain box
const COLORS := {"dome_hall": "#e3d3ae", "red_temple": "#b75a3b", "round_dome": "#58534b", "city_wall": "#b08a63", "city_wall_tower": "#a98460", "temple_tower": "#b0764a", "tile_house_c": "#c9824f", "plant_block": "#b5ab9a", "pipe_yard": "#a9a59c", "grey_hall": "#8f9296", "shop_house": "#c98a58", "haveli": "#d3a669", "apartment": "#c99a74", "sweet_shop": "#c57a4c", "garage": "#8f8a80", "tower_glass": "#6f93a8", "tower_round": "#7f9fb0", "tower_flats": "#cbbfa8", "office": "#b9b4a6", "mall": "#c9c2b2", "stadium": "#dcdcd6", "terminal": "#e4e6e6", "airliner": "#f0f0ec", "port_crane": "#d79a24", "cargo_ship": "#8c3a2c", "containers": "#3f6f8c", "chimney": "#c8544a", "lighthouse": "#d8564a", "storage_tank": "#e2e2dc", "blue_shed": "#3d6fa8", "warehouse": "#8c96a0", "factory": "#a39c90", "hangar": "#9fb0bc", "fort_tower": "#8d8170", "fort_wall": "#8d8170", "fort_gate": "#978a77", "city_gate": "#c39a66", "mahal": "#dcc79c", "step_tower": "#b89a6c", "dam": "#aaa79c", "control_tower": "#dcdcd8"}
const SETS := ["nature", "wild"]  ## trees far away are pictures from these
const REACH := [45.0, 85.0, 120.0]  ## metres to which trees are real, for Low, Medium and High
const DETAIL := [12.0, 30.0, 40.0]  ## metres to which a tree shows every twig, for Low, Medium and High. Further away it is its light model, Name_Mid
const DETAIL_ROOM := 4.0  ## metres the camera may move before the trees around it are counted again
const DETAIL_CELL := 32.0
const CRANE_REACH := 500.0
const HOUSE_REACH := 86.0  ## metres to which small buildings are full models
const CITY_HOUSE_REACH := 50.0  ## dense courtyard facades have textured skyline copies
const VILLAGE_REACH := 61.0  ## the textured copies show the same tiled roofs down the lane
const JOIN_CELL := 24.0  ## hand-placed houses of one kind this near are drawn together
const ROW_REACH := 38.0  ## metres to which the houses of a joined row are real
## houses of the joined rows: width, depth and height of the walls of the model
const ROW := {"tile_house_a": [6.0, 5.75, 6.6], "shop_house": [5.36, 4.33, 7.9]}
const ROW_TINTS := [Color("#ffffff"), Color("#ffe3cf"), Color("#f6d2bd"), Color("#fff1d6"), Color("#e9dccb"), Color("#dfe6e4")]
const HOUSE_SHARE := [0.6, 0.85, 1.0]  ## of that distance, for Low, Medium and High
const ROCKS := ["CliffTall", "CliffWide", "SeaRock"]  ## seen from everywhere
const SWAYS := ["Banana", "Hibiscus", "Reed", "Bracken", "Fern", "Grass"]
## size of the solid trunk
const TRUNK := {"Banyan": 1.6, "Neem": 0.6, "Palm": 0.5, "Gulmohar": 0.6, "JungleTree": 1.6, "Pine": 0.6, "Mangrove": 1.0, "Coconut": 0.5}

## Small plants, things in water and open grounds: no worn earth around these
const NO_FOOT := [
	"Grass", "Fern", "Bracken", "Reed", "RiceTuft", "LotusPads", "SugarCane", "SunflowerClump", "Hibiscus", "VegBed", "FishTrap", "FishingBoat", "Canoe",
	"Buoy", "Jetty", "RopeBridge", "BridgePillar", "BridgeRail", "StairsTruck", "BaggageTug", "cricket_ground", "cargo_ship", "tug_boat", "fish_pier",
	"airliner", "small_plane", "jet_bridge", "dam",
]

static var origin := Vector2.ZERO
static var step := 10.0
static var wide := 0
static var deep := 0
static var heights := PackedFloat32Array()
static var kinds_of_ground := PackedByteArray()
static var places: Array = []
static var sea := -3.0
static var lake := 14.0
const STREAM := 32.0  ## metres
static var _streams := {}  # square -> parts of the rivers in it
static var side_cells := 50  ## squares along a tile

var footpaths := PackedVector3Array()  # pairs of points on the solid bank, including junction arcs
var data: Dictionary
var _feet := {}  # kind of object -> Rect2 of the part on the ground
var _scatter_src := {}  # model name -> [verts, norms, uvs, indices]
var _scatter_mats := {}  # set name -> Material
var _grass_cover: Node3D
var reach := 1  ## tiles kept around the player in every direction
var _things := {}  # tile -> places in the list
var _houses := {}
var _plants: PackedFloat32Array
var _built: PackedFloat32Array
var _near: ShaderMaterial
var _surface: ShaderMaterial  # all water
var _ripple := 0.0
var _far: ShaderMaterial
var _road: ShaderMaterial
var _patches: Array[MeshInstance3D] = []  # the near ground, moved with the player
var _tiles := {}  # tile -> Node3D
var _waiting := {}  # tile -> task number
var _ready_made := {}  # tile -> prepared parts
var _lock := Mutex.new()
var _centre := Vector2i(9999, 9999)
var _steps: Array[Callable] = []
var _head := 0
var _covered := -1  # reach already scheduled around _centre
var _rock_hulls := {}  # shared across tile workers, guarded by _lock
var _rock_points := {}  # original hull points before size rounding
var _rock_paint: ShaderMaterial
var _solids := {}  # kind of building -> [[shape, transform], ...]
var _meshes := {}
var _reaching: Array[ShaderMaterial] = []
var _leaf := {}  # set -> how its near trees are painted
var _twigs := {}  # the same for the trees with every twig
var _low := {}  # and for small plants, which are never swapped
var _detail := {}  # kind of tree -> the few right around the camera, drawn together
var _detail_at := Vector3.INF
var _own_trees := {}
var _reach: float = REACH[0]
# Static scenery has no script or transform updates. The tile owns the draw
# instances and keeps shared meshes alive until its last instance is released.
class Scenery:
	var instances: Array[RID] = []
	var batches: Array[MultiMesh] = []
	var cairns: Array[Dictionary] = []
	var plants := {}  # instance -> bounding radius
	var trees := {}  # square of 32 m -> [[kind, place], ...], for the ones shown with every twig

	func clear() -> void:
		for instance in instances:
			RenderingServer.free_rid(instance)

var _scenery := {}
var _fallen_cairns: Array[Dictionary] = []
var _bodies := {}  # tile -> solid groups
var _row_walls := {}  # tile -> shapes of the houses in rows
var _used := {}  # tile -> building and prop resources used by its rendering instances
var _far_looks := {}  # kind of building -> its light copy
var _far_paint: ShaderMaterial
var _far_dots := {}
var _share: float = HOUSE_SHARE[0]
var _less := false
var _hurry := false
var _level := 0
var _asked := {}  # outstanding threaded requests by file path
var _paints := {}  # shared prop materials retained by the tiles using them
var _prop_path := {}


var _walks: Array[PackedVector3Array] = []


## Returns continuous town footpaths in world metres, clipped to the search radius.
func footpaths_near(at: Vector3, reach: float) -> Array[PackedVector3Array]:
	var result: Array[PackedVector3Array] = []
	for line in _walks:
		var piece := PackedVector3Array()
		for point in line:
			if point.distance_squared_to(at) <= reach * reach:
				piece.append(point)
			elif not piece.is_empty():
				if piece.size() > 1:
					result.append(piece)
				piece = PackedVector3Array()
		if piece.size() > 1:
			result.append(piece)
	return result


static var old_city_terrain := false


func _ready() -> void:
	name = "Island"
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	data = JSON.parse_string(FileAccess.get_file_as_string(PATH + "island.json"))
	old_city_terrain = data.get("old_city_terrain", false)
	origin = Vector2(data.origin[0], data.origin[1])
	wide = int(data.size[0])
	deep = int(data.size[1])
	step = data.step
	side_cells = int(TILE / step)
	places = data.places
	for line: Array in data.footpaths:
		_walks.append(_points(line, 3))
	data.erase("footpaths")
	var raw := FileAccess.get_file_as_bytes(PATH + "ground.bin")
	heights = raw.slice(0, wide * deep * 4).to_float32_array()
	kinds_of_ground = raw.slice(wide * deep * 4)
	_plants = FileAccess.get_file_as_bytes(PATH + "things.bin").to_float32_array()
	signals.build(data,_plants)
	_built = _plants.slice(int(data.things) * 6)
	_open_shops()
	_paint(raw)
	_sort()
	if not _highway.tiles.is_empty():
		_highway._load_set()
	for what: String in data.sorts:
		if not TRUNK.has(what) and not ROCKS.has(what):
			_prop_path[what] = Things.SETS[Things.set_of(what)] + ".tres"
	_measure_feet()
	_load_scatter_sources()
	_grass_cover = GrassCover.new()
	add_child(_grass_cover)
	_grass_cover.setup(self)
	_far_ground()
	_far_things()
	var cover := Cover.new()
	cover.build(_built, data.kinds, data.sizes)
	add_child(cover)
	_water()
	_power_lines()
	for road: Dictionary in data.roads:
		_lay(road)
	_old_roads()
	_roundabouts()
	_city_walks()


func _old_roads() -> void:
	var block := _show(preload("res://world/old_roads.gd").build(self), _road)
	block.visibility_range_end = 1500.0
	_solid(block)


# ---------- questions others ask

## Height of the ground, the same as drawn and as solid.
static func height(x: float, z: float) -> float:
	if not old_city_terrain and absf(x) <= 150.0 and absf(z) <= 150.0:
		return 0.0
	var u := clampf((x - origin.x) / step, 0.0, wide - 1.001)
	var v := clampf((z - origin.y) / step, 0.0, deep - 1.001)
	var i := int(u)
	var j := int(v)
	u -= i
	v -= j
	var at := j * wide + i
	if u + v < 1.0:
		return heights[at] + (heights[at + 1] - heights[at]) * u + (heights[at + wide] - heights[at]) * v
	var far := heights[at + wide + 1]
	return far + (heights[at + wide] - far) * (1.0 - u) + (heights[at + 1] - far) * (1.0 - v)


## Height of the water surface over or under this place, or -INF where there is no water.
static func water(at: Vector3) -> float:
	if wide == 0:
		return -INF
	for part: Array in _streams.get(Vector2i(floori(at.x / STREAM), floori(at.z / STREAM)), []):
		var a: Vector3 = part[0]
		var b: Vector3 = part[1]
		var way := Vector2(b.x - a.x, b.z - a.z)
		var along := clampf(Vector2(at.x - a.x, at.z - a.z).dot(way) / way.length_squared(), 0.0, 1.0)
		var p := a.lerp(b, along)
		if Vector2(at.x - p.x, at.z - p.z).length() < part[2]:
			return p.y
	var i := clampi(roundi((at.x - origin.x) / step), 0, wide - 1)
	var j := clampi(roundi((at.z - origin.y) / step), 0, deep - 1)
	if kinds_of_ground[j * wide + i] > 127 and heights[j * wide + i] < lake:
		return lake
	return sea if heights[j * wide + i] < sea + 1.0 else -INF


## Calm stretches of the rivers by square. Over a fall nobody swims.
static func _chart(rivers: Array) -> void:
	_streams.clear()
	for river: Dictionary in rivers:
		var line: Array = river.line
		var half := float(river.wide) * 0.5
		for i in range(0, line.size() - 3, 3):
			var a := Vector3(line[i], line[i + 1], line[i + 2])
			var b := Vector3(line[i + 3], line[i + 4], line[i + 5])
			if absf(b.y - a.y) > 0.2 * Vector2(b.x - a.x, b.z - a.z).length():
				continue
			for x in range(floori((minf(a.x, b.x) - half) / STREAM), floori((maxf(a.x, b.x) + half) / STREAM) + 1):
				for z in range(floori((minf(a.z, b.z) - half) / STREAM), floori((maxf(a.z, b.z) + half) / STREAM) + 1):
					_streams.get_or_add(Vector2i(x, z), []).append([a, b, half])


## The water opens around a swimmer and closes behind.
func ripple(hero: CharacterBody3D) -> void:
	var wet: float = hero.swim.wade if hero.in_vehicle == null and not hero.flight.active else 0.0
	if wet == 0.0 and _ripple == 0.0:
		return
	_ripple = wet
	var at := hero.get_global_transform_interpolated().origin
	_surface.set_shader_parameter("swimmer", Vector3(at.x, at.z, wet))
	_surface.set_shader_parameter("swimmer_way", Vector2(hero.velocity.x, hero.velocity.z))


## True when somebody is so deep in water that they cannot stand.
static func drowning(at: Vector3) -> bool:
	if at.y < sea - 1.3:
		return true
	var i := clampi(roundi((at.x - origin.x) / step), 0, wide - 1)
	var j := clampi(roundi((at.z - origin.y) / step), 0, deep - 1)
	return at.y < lake - 1.3 and kinds_of_ground[j * wide + i] > 127


static func place(at: Vector3) -> String:
	var best := "Island road"
	var least := 1.0
	for p: Array in places:
		var far := Vector2(at.x - p[1], at.z - p[2]).length() / float(p[3])
		if far < least:
			least = far
			best = p[0]
	return best if at.y > sea - 0.6 else "Sea"


# ---------- far away, made once

func _paint(raw: PackedByteArray) -> void:
	var up := ImageTexture.create_from_image(Image.create_from_data(wide, deep, false, Image.FORMAT_RF, raw.slice(0, wide * deep * 4)))
	var kinds := ImageTexture.create_from_image(Image.create_from_data(wide, deep, false, Image.FORMAT_R8, kinds_of_ground))
	var mean: Array[Color] = []
	for text: String in MEAN:
		mean.append(Color(text))
	for far in 2:
		var paint := ShaderMaterial.new()
		paint.shader = load(PATH + "Terrain.gdshader")
		paint.set_shader_parameter("paint", load(PATH + "Ground.jpg"))
		paint.set_shader_parameter("ground_relief", load(PATH + "GroundRelief.webp"))
		paint.set_shader_parameter("heights", up)
		paint.set_shader_parameter("waves", load(PATH + "Waves.tga"))
		paint.set_shader_parameter("surfaces", kinds)
		paint.set_shader_parameter("size", PackedFloat32Array(SIZE))
		paint.set_shader_parameter("mean", PackedColorArray(mean))
		paint.set_shader_parameter("frame", Vector4(origin.x, origin.y, step, far))
		paint.set_shader_parameter("hole", Vector4())
		if far == 1:
			_far = paint
		else:
			_near = paint
	_road = ShaderMaterial.new()
	_road.shader = load(PATH + "Road.gdshader")
	_road.set_shader_parameter("paint", load(PATH + "Ground.jpg"))
	_road.set_shader_parameter("mean", PackedColorArray(mean))
	_road.set_shader_parameter("surfaces", kinds)
	_road.set_shader_parameter("size", PackedFloat32Array(SIZE))
	_road.set_shader_parameter("frame", Vector4(origin.x, origin.y, step, 0.0))


## A flat grid. The shader lifts it. Its rim hangs down a little, so no gap shows beside a coarser piece.
func _grid(size: float, parts: int, hole := false, skirt := -5.0) -> ArrayMesh:
	var points := PackedVector3Array()
	var index := PackedInt32Array()
	var row := parts + 3
	for j in row:
		for i in row:
			var rim := i == 0 or j == 0 or i == row - 1 or j == row - 1
			points.append(Vector3(clampf((i - 1.0) / parts, 0.0, 1.0) * size, skirt if rim else 0.0, clampf((j - 1.0) / parts, 0.0, 1.0) * size))
	for j in row - 1:
		for i in row - 1:
			if hole and i >= 1 and j >= 1 and i <= parts and j <= parts:
				continue
			var a := j * row + i
			index.append_array([a, a + 1, a + row, a + 1, a + row + 1, a + row])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _show(mesh: Mesh, paint: Material, at := Vector3.ZERO, box := AABB()) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.material_override = paint
	part.position = at
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if box.has_volume():
		part.custom_aabb = box
	add_child(part)
	return part


func _far_ground() -> void:
	var grid := _grid(CHUNK, 10, false, -14.0)
	var crags := _grid(CHUNK, 32, false, -14.0)
	var stream_ground := _grid(CHUNK, 100, false, -14.0)
	var z := origin.y
	while z < origin.y + (deep - 1) * step:
		var x := origin.x
		while x < origin.x + (wide - 1) * step:
			var holds_stream := false
			for river: Dictionary in data.rivers:
				var line: Array = river.line
				for k in range(0,line.size(),3):
					if line[k] >= x - 20.0 and line[k] <= x + CHUNK + 20.0 and line[k+2] >= z - 20.0 and line[k+2] <= z + CHUNK + 20.0:
						holds_stream = true
						break
				if holds_stream:
					break
			var top := -100.0
			var steep := 0.0
			for j in 21:
				for i in 21:
					var y := height(x + i * 25.0, z + j * 25.0)
					top = maxf(top, y)
					steep = maxf(steep, absf(y - height(x + i * 25.0 + 15.0, z + j * 25.0)) + absf(y - height(x + i * 25.0, z + j * 25.0 + 15.0)))
			if top > sea - 1.0:
				# A mountain needs its crests: one point every 10 m, not every 50 m.
				_show(stream_ground if holds_stream else crags if steep > 12.0 and top > 30.0 else grid, _far, Vector3(x, 0.0, z), AABB(Vector3(0.0, -25.0, 0.0), Vector3(CHUNK, top + 26.0, CHUNK)))
			x += CHUNK
		z += CHUNK
	var near := _grid(TILE, side_cells)
	for i in 25:
		var part := _show(near, _near, Vector3.ZERO, AABB(Vector3(0.0, -25.0, 0.0), Vector3(TILE, 150.0, TILE)))
		part.visible = false
		_patches.append(part)


static func _tile_of(x: float, z: float) -> Vector2i:
	return Vector2i(floori((x - origin.x) / TILE), floori((z - origin.y) / TILE))


## An unopened shop has no skyline box, collision or driveway. Leave its
## bank intact until at least one business at the stop has a model.
func _open_shops() -> void:
	var missing := {}
	for kind: String in SHOPS:
		if not _made(kind):
			missing[kind] = true
	if missing.is_empty():
		return
	var count := 0
	for i in int(data.houses):
		if missing.has(data.kinds[int(_built[i * 5])]):
			continue
		if count != i:
			for j in 5:
				_built[count * 5 + j] = _built[i * 5 + j]
		count += 1
	_built.resize(count * 5)
	data.houses = count
	for road: Dictionary in data.roads:
		if road.name != "ring":
			continue
		for stop: Array in road.markets.duplicate():
			if not stop[2].all(func(kind: String) -> bool: return missing.has(kind)):
				continue
			road.markets.erase(stop)
			var j := int(stop[0]) * 5
			var centre := Vector2(road.line[j], road.line[j+2])
			var tangent := Vector2(road.line[j+5] - road.line[j-5], road.line[j+7] - road.line[j-3]).normalized()
			_closed_posts.append(centre - tangent.orthogonal() * float(stop[1]) * 11.95)


var _closed_posts := PackedVector2Array()


func _sort() -> void:
	for record: Array in data.get("boards", []):
		_highway.index(_tile_of(record[1], record[3]), record)
	for i in int(data.things):
		if data.sorts[int(_plants[i * 6])] == "Bollard":
			var pos := Vector2(_plants[i * 6 + 1], _plants[i * 6 + 3])
			var hidden := false
			for centre in _closed_posts:
				if pos.distance_squared_to(centre) < 16.0 * 16.0:
					hidden = true
					break
			if hidden:
				continue
		if data.sorts[int(_plants[6*i])] == "TrafficLight" and _highway.arms.has(_highway.foot(_plants[6*i+1], _plants[6*i+3])):
			continue
		var tile := _tile_of(_plants[i * 6 + 1], _plants[i * 6 + 3])
		if not _things.has(tile):
			_things[tile] = PackedInt32Array()
		_things[tile].append(i)
	for i in int(data.houses):
		var tile := _tile_of(_built[i * 5 + 1], _built[i * 5 + 3])
		if not _houses.has(tile):
			_houses[tile] = PackedInt32Array()
		_houses[tile].append(i)


## Light copies of all buildings, joined into one mesh per 500 m, so the whole skyline is a few draws.
## One wedge per real stand, so the gate and the distance switch agree.
## The inner edge is narrower to meet its neighbours on the same radius.
func _stand() -> Array:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profile := [Vector2(0,0), Vector2(0,15), Vector2(-14,17), Vector2(-14,15.7),
			Vector2(-2,13.8), Vector2(-2,11), Vector2(-15.5,1.2), Vector2(-15.5,0)]
	for i in profile.size() - 1:
		var a: Vector2 = profile[i]
		var b: Vector2 = profile[i+1]
		var outward := Vector3(0,a.x-b.x,b.y-a.y).normalized()
		for k: int in [0,2,1,1,2,3]:
			var p := a if k<2 else b
			var edge := (102.0+p.x)*tan(PI/32.0)
			tool.set_normal(outward)
			tool.set_uv(Vector2(-1,-1))
			tool.add_vertex(Vector3(edge if k%2 else -edge,p.y,p.x))
	tool.index()
	return tool.commit_to_arrays()


func _far_things() -> void:
	_far_paint = ShaderMaterial.new()
	_far_paint.shader = load(PATH + "FarHouse.gdshader")
	_far_paint.set_shader_parameter("paint", load("res://assets/far_houses/FarHouses.webp"))
	_far_paint.set_shader_parameter("stone", load(PATH + "Ground.jpg"))
	var scene := (load("res://assets/far_houses/FarHouses.glb") as PackedScene).instantiate()
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		_far_looks[str(part.name)] = part.mesh.surface_get_arrays(0)
	scene.free()
	_far_looks["stadium"] = _stand()
	var plinth := _plain_box(Vector3(1, 1, 1))
	var stone_uv: PackedVector2Array = plinth[Mesh.ARRAY_TEX_UV]
	stone_uv.fill(Vector2(-2.0, 0))
	plinth[Mesh.ARRAY_TEX_UV] = stone_uv
	_far_looks["terrace_plinth"] = plinth
	var list := []
	for i in int(data.houses):
		var kind: String = data.kinds[int(_built[i * 5])]
		if not kind in ["fort_wall", "fort_wall_broken", "jet_bridge", "cricket_ground", "sea_wall", "fish_pier", "tug_boat"]:
			var site := Transform3D(Basis(Vector3.UP, _built[i * 5 + 4]), Vector3(_built[i * 5 + 1], _built[i * 5 + 2], _built[i * 5 + 3]))
			if kind.begins_with("terrace_"):
				for house: Array in _row_houses(i, site, data.sizes[kind][0], data.sizes[kind][1]):
					list.append(house)
					var spot: Transform3D = house[1]
					var room: Array = ROW[house[0]]
					var base := spot.orthonormalized().scaled_local(Vector3(spot.basis.x.length() * room[0], 8, spot.basis.z.length() * room[1]))
					base.origin.y = spot.origin.y - 8.0
					list.append(["terrace_plinth", base])
			else:
				list.append([kind, site])
	join_far(list)
	_far_trees()
	_far_rocks()


## Adds light copies to the skyline. list: kind and place of each building.
func join_far(list: Array) -> void:
	var looks := _far_looks
	var cells := {}
	for i in list.size():
		var kind: String = list[i][0]
		if not looks.has(kind):
			looks[kind] = _plain_box(Vector3(data.sizes[kind][0], data.sizes[kind][2], data.sizes[kind][1]))
		var place_: Transform3D = list[i][1]
		var at := place_.origin
		var key := Vector2i(floori(at.x / 500.0), floori(at.z / 500.0))
		var row: bool = list[i].size() > 2 and list[i][2] is bool
		if row or kind == "terrace_plinth":
			key = Vector2i(100 + floori(at.x / 96.0), floori(at.z / 96.0))
		if not cells.has(key):
			cells[key] = [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array()]
		var cell: Array = cells[key]
		var look: Array = looks[kind]
		var start: int = cell[0].size()
		var count: int = look[Mesh.ARRAY_VERTEX].size()
		cell[0].append_array(place_ * (look[Mesh.ARRAY_VERTEX] as PackedVector3Array))
		cell[1].append_array(Transform3D(place_.basis.inverse().transposed(), Vector3.ZERO) * (look[Mesh.ARRAY_NORMAL] as PackedVector3Array))
		cell[2].append_array(look[Mesh.ARRAY_TEX_UV])
		var middle := PackedVector2Array()
		middle.resize(count)
		middle.fill(Vector2(at.x, at.z))
		cell[3].append_array(middle)
		var tint := PackedColorArray()
		tint.resize(count)
		var shade := (Color.WHITE if look[Mesh.ARRAY_TEX_UV][0].x >= 0.0 else Color(COLORS.get(kind, "#c9a27a"))).darkened((i * 7 % 10) * 0.016)
		if row:
			shade = _row_tint(at)
			shade.a = ROW_REACH / 1000.0 if list[i][2] else 0.0
		else:
			shade.a = real_reach(kind) / 1000.0 if _made(kind) else 0.0
		tint.fill(shade)
		cell[4].append_array(tint)
		for corner: int in look[Mesh.ARRAY_INDEX]:
			cell[5].append(start + corner)
	for key: Vector2i in cells:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		for pair: Array in [[Mesh.ARRAY_VERTEX, 0], [Mesh.ARRAY_NORMAL, 1], [Mesh.ARRAY_TEX_UV, 2], [Mesh.ARRAY_TEX_UV2, 3], [Mesh.ARRAY_COLOR, 4], [Mesh.ARRAY_INDEX, 5]]:
			arrays[pair[0]] = cells[key][pair[1]]
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var part := MeshInstance3D.new()
		part.mesh = mesh
		part.material_override = _far_paint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(part)


## The houses of one built-up block: [kind, place, near]. Every side of the block is a row of houses of natural
## size that look at the lane. A deep block has more rows inside, which only the skyline shows.
## The light copies, the real houses and the solid walls all come from this list, so they always agree.
func _row_houses(i: int, site: Transform3D, w: float, d: float, near := true) -> Array:
	var out := []
	var sides := []  # middle of the side, its turn, its length, depth of its houses
	var inside_x := 0.0
	var inside_z := 0.0
	var deep_z := d / 2.0 if d <= 17.0 else 6.5
	if minf(w, d) <= 8.5:
		if w >= d:
			sides = [[Vector3.ZERO, 0.0, w, d]]
		else:
			var way := 1.0 if i % 2 else -1.0
			sides = [[Vector3(way * w / 2.0, 0, -d / 2.0), way * PI / 2.0, d, w]]
	else:
		sides = [[Vector3.ZERO, 0.0, w, deep_z], [Vector3(0, 0, -d), PI, w, deep_z]]
		if d > 17.0:
			var deep_x := w / 2.0 if w <= 17.0 else 6.5
			inside_x = w - deep_x * 2.0
			inside_z = d - deep_z * 2.0
			for way: float in [1.0, -1.0]:
				sides.append([Vector3(way * w / 2.0, 0, -d / 2.0), way * PI / 2.0, inside_z, deep_x])
	for k in sides.size():
		var side: Array = sides[k]
		var from := site * Transform3D(Basis(Vector3.UP, side[1]), side[0])
		var count := maxi(1, roundi(side[2] / 5.6))
		var wide_: float = side[2] / count
		for n in count:
			var variation := posmod(i * 13 + k * 7 + n * 11 + n * n * 5, 9)
			var kind := "shop_house" if variation in [1, 4, 6, 8] else "tile_house_a"
			var room: Array = ROW[kind]
			var spot := from.translated_local(Vector3((n + .5) * wide_ - side[2] / 2.0, 0, 0))
			spot.origin.y = clampf(height(spot.origin.x, spot.origin.z) + .10, site.origin.y - 3.0, site.origin.y)
			var high := .86 + .055 * float(posmod(variation * 5 + i, 9))
			out.append([kind, spot.scaled_local(Vector3(wide_ / room[0], high, side[3] / room[1])), near])
	if inside_x > 1.0:
		out.append_array(_row_houses(i + 5, site.translated_local(Vector3(0, 0, -deep_z)), inside_x, inside_z, false))
	return out


## Lime wash of a house in a row, the same on the real house and its light copy.
static func _row_tint(at: Vector3) -> Color:
	return ROW_TINTS[posmod(roundi(at.x * 3.0) * 7 + roundi(at.z * 3.0) * 5, ROW_TINTS.size())]


## A box in the size of a building that has no light copy yet. UV -1 tells the shader to use the plain colour.
func _plain_box(size: Vector3) -> Array:
	var cube := BoxMesh.new()
	cube.size = size
	var look := cube.get_mesh_arrays()
	look[Mesh.ARRAY_VERTEX] = Transform3D(Basis.IDENTITY, Vector3(0.0, size.y / 2.0, -size.z / 2.0)) * (look[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	var none := PackedVector2Array()
	none.resize(look[Mesh.ARRAY_VERTEX].size())
	none.fill(Vector2(-1.0, -1.0))
	look[Mesh.ARRAY_TEX_UV] = none
	return look


## Every tree of the island as a picture that turns to the camera, in groups of 500 m.
func _far_trees() -> void:
	var square := QuadMesh.new()
	var reserve := Vector4.ZERO
	for place: Array in places:
		if place[0] == "Jungle reserve":
			reserve = Vector4(place[1], place[2] - 24.0, place[3] * 1.25, place[3] * .98)
			break
	for folder: String in SETS:
		var look: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/%s/Far.json" % folder))
		var paint := ShaderMaterial.new()
		paint.shader = load(PATH + "FarTree.gdshader")
		paint.set_shader_parameter("paint", (Things.paint(folder) as StandardMaterial3D).albedo_texture)
		paint.set_shader_parameter("reserve", reserve)
		_reaching.append(paint)
		var near := ShaderMaterial.new()
		near.shader = load(PATH + "Tree.gdshader")
		near.set_shader_parameter("paint", (Things.paint(folder) as StandardMaterial3D).albedo_texture)
		near.set_shader_parameter("reserve", reserve)
		_reaching.append(near)
		_leaf[folder] = near
		var twigs := near.duplicate() as ShaderMaterial
		_twigs[folder] = twigs
		var small := near.duplicate() as ShaderMaterial
		small.set_shader_parameter("reach", 1e6)
		_low[folder] = small
		Things.joined(folder).set_shader_parameter("reserve", reserve)
		var cells := {}
		for i in int(data.things):
			var sort: String = data.sorts[int(_plants[i * 6])]
			if not look.has(sort) or not TRUNK.has(sort):
				continue
			var key := Vector2i(floori(_plants[i * 6 + 1] / 500.0), floori(_plants[i * 6 + 3] / 500.0))
			if not cells.has(key):
				cells[key] = PackedInt32Array()
			cells[key].append(i)
		for key: Vector2i in cells:
			var list: PackedInt32Array = cells[key]
			var many := MultiMesh.new()
			many.transform_format = MultiMesh.TRANSFORM_3D
			many.use_colors = true
			many.use_custom_data = true
			many.mesh = square
			many.instance_count = list.size()
			var values := PackedFloat32Array()
			values.resize(list.size() * 20)
			var top := -100.0
			var low := 1000.0
			for k in list.size():
				var i := list[k] * 6
				var q: Array = look[data.sorts[int(_plants[i])]]
				var size := _plants[i + 5]
				var variation := _plant_variation(Vector3(_plants[i + 1], _plants[i + 2], _plants[i + 3]))
				var o := k * 20
				values[o] = float(q[4]) * size * variation.x
				values[o + 3] = _plants[i + 1]
				values[o + 5] = float(q[5]) * size * variation.y
				values[o + 7] = _plants[i + 2]
				values[o + 10] = float(q[4]) * size * variation.z
				values[o + 11] = _plants[i + 3]
				var shade := 0.72 + 0.28 * absf(sin(i * 1.7))
				values[o + 12] = shade
				values[o + 13] = shade
				values[o + 14] = shade * 0.92
				values[o + 15] = 1.0
				for n in 4:
					values[o + 16 + n] = q[n]
				top = maxf(top, _plants[i + 2] + float(q[5]) * size * variation.y)
				low = minf(low, _plants[i + 2])
			many.buffer = values
			var part := MultiMeshInstance3D.new()
			part.multimesh = many
			part.material_override = paint
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.custom_aabb = AABB(Vector3(key.x * 500.0 - 12.0, low, key.y * 500.0 - 12.0), Vector3(524.0, top - low, 524.0))
			add_child(part)


## Far rocks and their near collision hulls share the same slope and roll.
static func _plant_variation(at: Vector3) -> Vector3:
	var seed := Vector2(roundf(at.x * 2.0), roundf(at.z * 2.0))
	return Vector3(0.96 + 0.08 * absf(sin(seed.dot(Vector2(0.127, 0.319)))),
		0.95 + 0.10 * absf(sin(seed.dot(Vector2(0.271, 0.163)))),
		0.96 + 0.08 * absf(sin(seed.dot(Vector2(0.397, 0.109)))))


func _plant_basis(i: int, sort: String, at: Vector3) -> Basis:
	var turn := Basis(Vector3.UP, _plants[i * 6 + 4])
	if data.tilt.has(str(i)):
		var slope: Array = data.tilt[str(i)]
		var up := Vector3(-float(slope[0]), 1.0, -float(slope[1])).normalized()
		var along := Vector3(1.0, float(slope[0]), 0.0).normalized()
		turn = turn * Basis(along, up, along.cross(up))
	elif data.mark_pitch.has(str(i)):
		turn = turn * Basis(Vector3.RIGHT, float(data.mark_pitch[str(i)]))
	elif sort == "CliffWide" and at.z < -1173.5:
		var rise := height(at.x + 5.0, at.z) - height(at.x - 5.0, at.z)
		var run := height(at.x, at.z + 5.0) - height(at.x, at.z - 5.0)
		var normal := Vector3(-rise, 18.0, -run).normalized()
		turn = Basis(Quaternion(Vector3.UP, normal)) * turn
		if i % 4 == 0:
			turn = turn * Basis(Vector3.RIGHT, PI * 0.5)
	if not data.tilt.has(str(i)) and not data.mark_pitch.has(str(i)) and not ROCKS.has(sort) and sort != "Boulder":
		var lean := 0.025 * sin(at.x * 0.73 + at.z * 0.19)
		turn = turn * Basis(Vector3.FORWARD, lean)
	return turn.scaled(_plant_variation(at) * _plants[i * 6 + 5])


func _rock_material() -> ShaderMaterial:
	if _rock_paint == null:
		_rock_paint = ShaderMaterial.new()
		_rock_paint.shader = load(PATH + "Rock.gdshader")
		_rock_paint.set_shader_parameter("paint", (Things.paint("wild") as StandardMaterial3D).albedo_texture)
	return _rock_paint


## Cliffs are part of the shape of the land, so they are never hidden.
func _far_rocks() -> void:
	# Decomposing the same mesh for each new quarter-metre size stalls a
	# drive. Do it once per model while loading, then scale those points.
	for kind: String in ROCKS + ["Boulder"]:
		var hull := Things.mesh(kind).create_convex_shape(true, true) as ConvexPolygonShape3D
		_rock_points[kind] = hull.points
	var cells := {}
	for i in int(data.things):
		var sort: String = data.sorts[int(_plants[i * 6])]
		if not ROCKS.has(sort):
			continue
		var at := Vector3(_plants[i * 6 + 1], _plants[i * 6 + 2], _plants[i * 6 + 3])
		var key := [sort, floori(at.x / 400.0), floori(at.z / 400.0)]
		if not cells.has(key):
			cells[key] = []
		cells[key].append([Transform3D(_plant_basis(i, sort, at), at)])
	for key: Array in cells:
		var middle: Vector3 = cells[key][0][0].origin
		for item: Array in cells[key]:
			item[0].origin -= middle
		var part := _group(Things.mesh(key[0]), _rock_material(), cells[key], false)
		part.position = middle
		part.lod_bias = 0.35
		add_child(part)


## The phone is short of memory: keep fewer real things from now on.
func keep_less() -> void:
	if not _less:
		_less = true
		set_quality(_level)


func _note_tree(trees: Dictionary, what: String, spot: Transform3D) -> void:
	if not Things.has(what + "_Mid"):
		return
	var square := Vector2i(floori(spot.origin.x / DETAIL_CELL), floori(spot.origin.z / DETAIL_CELL))
	if not trees.has(square):
		trees[square] = []
	trees[square].append([what, spot])
	if Vector2(spot.origin.x - _detail_at.x, spot.origin.z - _detail_at.z).length() < _detail_reach() + DETAIL_ROOM:
		_detail_at = Vector3.INF


## Trees that stand in a finished block. list: [kind, place].
func add_trees(list: Array) -> void:
	for tree: Array in list:
		_note_tree(_own_trees, tree[0], tree[1])


func _detail_reach() -> float:
	return DETAIL[_level] * (0.7 if _less else 1.0)


## The trees right around the camera with every twig. The shader hides their light models there, so nothing shows twice.
func _detail_trees(at: Vector3) -> void:
	if at.distance_squared_to(_detail_at) < DETAIL_ROOM * DETAIL_ROOM:
		return
	_detail_at = at
	var far := _detail_reach() + DETAIL_ROOM
	var found := {}
	var spot := Vector2(at.x, at.z)
	var from := Vector2i(floori((at.x - far) / DETAIL_CELL), floori((at.z - far) / DETAIL_CELL))
	var to := Vector2i(floori((at.x + far) / DETAIL_CELL), floori((at.z + far) / DETAIL_CELL))
	for trees: Dictionary in _scenery.values().map(func(scenery: Scenery) -> Dictionary: return scenery.trees) + [_own_trees]:
		if trees.is_empty():
			continue
		for j in range(from.y, to.y + 1):
			for i in range(from.x, to.x + 1):
				for tree: Array in trees.get(Vector2i(i, j), []):
					var place: Transform3D = tree[1]
					if spot.distance_squared_to(Vector2(place.origin.x, place.origin.z)) < far * far:
						if not found.has(tree[0]):
							found[tree[0]] = []
						found[tree[0]].append(place)
	for what: String in _detail:
		_detail[what].visible = found.has(what)
	for what: String in found:
		if not _detail.has(what):
			var part := MultiMeshInstance3D.new()
			part.multimesh = MultiMesh.new()
			part.multimesh.transform_format = MultiMesh.TRANSFORM_3D
			part.multimesh.mesh = Things.mesh(what)
			part.material_override = _twigs[Things.set_of(what)]
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(part)
			_detail[what] = part
		var many: MultiMesh = _detail[what].multimesh
		var spots: Array = found[what]
		if many.instance_count < spots.size():
			many.instance_count = spots.size() + 4
		many.visible_instance_count = spots.size()
		for i in spots.size():
			many.set_instance_transform(i, spots[i])


## Low, Medium or High: how far trees are real.
func set_quality(level: int) -> void:
	_level = clampi(level, 0, 2)
	_near.set_shader_parameter("cheap_ground", _level == 0)
	_far.set_shader_parameter("cheap_ground", _level == 0)
	if _grass_cover != null:
		_grass_cover.set_quality(_level)
	_reach = REACH[_level] * (0.7 if _less else 1.0)
	for paint: ShaderMaterial in _reaching:
		paint.set_shader_parameter("reach", _reach)
	for folder: String in _leaf:
		_leaf[folder].set_shader_parameter("min_reach", _detail_reach())
		_twigs[folder].set_shader_parameter("reach", _detail_reach())
		Things.joined(folder).set_shader_parameter("min_reach", _detail_reach())
	_detail_at = Vector3.INF
	for scenery: Scenery in _scenery.values():
		for instance: RID in scenery.plants:
			_range_end(instance, _reach + scenery.plants[instance])
	_share = HOUSE_SHARE[_level]  # the same with little memory: the models are loaded by map tile either way
	_far_paint.set_shader_parameter("share", _share)
	RenderingServer.global_shader_parameter_set("house_share", _share)
	for part: GeometryInstance3D in get_tree().get_nodes_in_group("near_houses"):
		part.visibility_range_end = float(part.get_meta("reach")) * _share + float(part.get_meta("room"))


## A real house. It is drawn a little longer than its light copy is hidden, so there is never a gap.
func near_house(part: GeometryInstance3D, kind: String) -> void:
	if part.material_override is StandardMaterial3D:
		if not _windows.has(kind):
			_windows[kind] = house_paint(kind, part.material_override)
		part.material_override = _windows[kind]
	if part.material_override is ShaderMaterial:
		part.material_override.set_shader_parameter("reach", real_reach(kind))
		part.material_override.set_shader_parameter("copy", _copy_dots(kind))
	var room := _room(part)
	part.set_meta("reach", real_reach(kind))
	part.set_meta("room", room)
	part.visibility_range_end = real_reach(kind) * _share + room
	part.ignore_occlusion_culling = true  # seen along a row, a house was hidden for single frames and flickered
	part.add_to_group("near_houses")


## The shared material with the paint of one building.
static func house_paint(kind: String, original: StandardMaterial3D) -> ShaderMaterial:
	kind = kind.trim_prefix("row:")
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://assets/shared/Houses.gdshader")
	paint.set_shader_parameter("paint", original.albedo_texture)
	paint.set_shader_parameter("rma", original.roughness_texture)
	paint.set_shader_parameter("grain", preload("res://assets/shared/WallGrain.webp"))
	paint.set_shader_parameter("kind", Vector3(0, 0, 1) if kind in OF_STONE else Vector3(0, 1, 0) if kind in OF_WOOD else Vector3(1, 0, 0))
	paint.set_shader_parameter("soil_band", 0.0 if kind in NO_WALL_BAND else 1.0)
	paint.set_shader_parameter("panes", {"apartment": 1, "village_house": 2}.get(kind, 0))
	return paint


## Dots for a metre in the paint of the light copy, so that the real house can start just as soft.
func _copy_dots(kind: String) -> float:
	kind = kind.trim_prefix("row:")
	if not _far_dots.has(kind):
		var look: Array = _far_looks.get(kind, [])
		var ground := 0.0
		var sheet := 0.0
		if not look.is_empty() and look[Mesh.ARRAY_TEX_UV][0].x >= 0.0:
			var spots: PackedVector3Array = look[Mesh.ARRAY_VERTEX]
			var dots: PackedVector2Array = look[Mesh.ARRAY_TEX_UV]
			var corners: PackedInt32Array = look[Mesh.ARRAY_INDEX]
			for i in range(0, corners.size(), 3):
				var a := corners[i]
				var b := corners[i + 1]
				var c := corners[i + 2]
				ground += (spots[b] - spots[a]).cross(spots[c] - spots[a]).length()
				sheet += absf((dots[b] - dots[a]).cross(dots[c] - dots[a]))
		_far_dots[kind] = sqrt(sheet / ground) * 2048.0 if ground > 0.0 and sheet > 0.0 else 3.3
	return _far_dots[kind]


## Hand-placed houses. Neighbours of one kind become one draw. houses: kind, place and look of each.
func join_near(houses: Array) -> void:
	var groups := {}
	for house: Array in houses:
		var at: Vector3 = house[1].origin
		groups.get_or_add([house[0], floori(at.x / JOIN_CELL), floori(at.z / JOIN_CELL)], []).append(house)
	for key: Array in groups:
		var list: Array = groups[key]
		var first: MeshInstance3D = list[0][2]
		if list.size() == 1:
			near_house(first, key[0])
			continue
		var middle := first.position
		var part := _group(first.mesh, first.material_override, list.map(func(house: Array) -> Array: return [Transform3D(house[1].basis, house[1].origin - middle)]), false)
		part.position = middle
		first.get_parent().add_child(part)
		near_house(part, key[0])
		for house: Array in list:
			house[2].queue_free()
			house[2] = part


## Metres from the middle of a part, where the engine measures its distance, to its furthest corner.
func _room(part: GeometryInstance3D) -> float:
	return part.get_aabb().size.length() / 2.0 + 1.0


func _group(mesh: Mesh, paint: Material, items: Array, colors := true) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = colors
	many.use_custom_data = colors
	many.mesh = mesh
	many.instance_count = items.size()
	for i in items.size():
		many.set_instance_transform(i, items[i][0])
		if colors:
			many.set_instance_color(i, items[i][1])
			many.set_instance_custom_data(i, items[i][2])
	var part := MultiMeshInstance3D.new()
	part.multimesh = many
	part.material_override = paint
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return part


## Each pair in the export is one span. Both conductors attach to the
## crossarms of the eight-metre poles placed by the road generator.
func _power_lines() -> void:
	var wire := StandardMaterial3D.new()
	wire.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wire.albedo_color = Color(.06,.055,.05)
	var air := Overhead.new()
	add_child(air)
	for row: Array in data.wires:
		var lines := PackedVector3Array()
		for side: float in [-.75,.75]:
			var a := Vector3(row[0],row[1],row[2]) + Vector3(side,7.75,0).rotated(Vector3.UP,row[3])
			var b := Vector3(row[4],row[5],row[6]) + Vector3(side,7.75,0).rotated(Vector3.UP,row[7])
			for segment in 6:
				for t: float in [segment/6.0,(segment+1)/6.0]:
					lines.append(a.lerp(b,t)+Vector3.DOWN*3.6*t*(1.0-t))
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		air.wires(lines)
		arrays[Mesh.ARRAY_VERTEX] = lines
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_LINES,arrays)
		# Fade the wire before either of its supporting poles is culled.
		_show(mesh,wire).visibility_range_end = 65.0


func _water() -> void:
	_chart(data.rivers)
	var paint := ShaderMaterial.new()
	_surface = paint
	paint.shader = load(PATH + "Water.gdshader")
	paint.set_shader_parameter("waves", load(PATH + "Waves.tga"))
	paint.set_shader_parameter("field", (Things.paint("field_bits") as StandardMaterial3D).albedo_texture)
	var surface := preload("res://world/water.gd").new()
	_show(surface.build(heights,kinds_of_ground,data),paint)


# ---------- roads and bridges

func _points(flat: Array, parts: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	for i in flat.size() / parts:
		out.append(Vector3(flat[i * parts], flat[i * parts + 1], flat[i * parts + 2]))
	return out


func _lay(road: Dictionary) -> void:
	var line := _points(road.line, 5)
	var skip := {}
	for i: float in road.skip:
		skip[int(i)] = true
	var bridge := {}
	for i: float in road.bridge:
		bridge[int(i)] = true
	var half: float = road.wide / 2.0
	var lift := 0.02
	# Keep the continuous runway above the taxiway mouths. Stagger
	# crossing taxi decks by a centimetre so their paint never coincides.
	if road.name == "runway":
		lift = .06
	elif road.name in ["taxiway_mid","taxiway_cargo","taxiway_service"]:
		lift = .035
	var steps: Array = road.steps
	var slopes := {}
	var marks := {}
	var give_way := {}
	for junction: Dictionary in data.junctions:
		if junction.radius >= 12:
			for arm: Array in junction.arms:
				if arm[0] == road.name:
					give_way[int(arm[1]) + mini(0, int(arm[2]))] = true
	var clear := {}
	for entry: Array in road.marks:
		var first := int(entry[0]) + mini(0, int(entry[1]))
		marks[first] = int(entry[1])
		slopes[first] = true
		slopes[first + 1] = true
		clear[first + int(entry[1])] = true
	var cuts := {}
	for index: float in road.cuts:
		cuts[int(index)] = true
	var closed: bool = road.name == "ring"
	var bays := {}
	if closed:
		for stop: Array in road.markets:
			for j in range(-5, 5):
				bays[int(stop[0]) + j] = [int(stop[1]), j, false]
		for truck: Array in road.trucks:
			for j in range(-5, 5):
				bays[int(truck[0]) + j][2] = true
	var count := line.size()
	var piece := 90
	for from in range(0, count - 1, piece):
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var used := false
		if road.name == "west_east" and from + piece > 142 and from <= 142:
			_well_steps(tool)
			used = true
		if road.name == "fort_road" and from + piece >= count - 1:
			_court_steps(tool)
			used = true
		for i in range(from, mini(from + piece, count - 1)):
			if cuts.has(i) or (skip.has(i) and skip.has(i + 1)):
				continue
			used = true
			var ends := []
			for k: int in [i, i + 1]:
				var before := line[k - 1] if k > 0 else (line[count - 2] if closed else line[k])
				var after := line[k + 1] if k < count - 1 else (line[1] if closed else line[k])
				var way := after - before
				var side := Vector3(-way.z, 0.0, way.x).normalized()
				ends.append([line[k] + Vector3.UP * lift, side, k * float(data.gap), road.line[k * 5 + 3], road.line[k * 5 + 4], bridge.has(k), int(road.edges[k]) if not road.edges.is_empty() else BANK | (BANK << 6), 0.0 if slopes.has(k) else 1.0])
				# The toll pad widens over six samples on either approach.
				var extra := 5.0 * clampf((9 - absi(k - int(road.toll))) / 6.0, 0.0, 1.0)
				ends[-1].append(extra)
			if ends[0][5] and ends[1][5]:
				_bridge(tool, ends, half)
				if not bridge.has(i - 1):
					_rail_caps(tool, ends[0], half, -1.0)
				if not bridge.has(i + 2):
					_rail_caps(tool, ends[1], half, 1.0)
				if i % 8 == 0:
					_pillar(tool, ends[0][0], ends[0][1], half)
			else:
				var paint := 0.0
				if road.name == "runway":
					paint = 36.0
				elif road.name.begins_with("taxiway"):
					paint = 37.0
				elif marks.has(i):
					paint = 33.0 if marks[i] == 1 else 34.0
					if give_way.has(i):
						paint += 0.25
				elif clear.has(i):
					paint = 8.0  # bare asphalt between the last dash and the stop line
				elif closed and line[i].x > 600.0 and line[i].z > -215.0 and line[i].z < 265.0:
					paint = 35.0
				if ends[0][8] > 0.0 or ends[1][8] > 0.0:
					for v: int in [0, 1, 2, 1, 3, 2]:
						var e: Array = ends[v / 2]
						var lateral: float = (half + e[8]) * (1 if v % 2 else -1)
						_corner(tool, e[0] + e[1] * lateral, Vector2(lateral, e[2]), Vector2(0, 8), Vector3.UP)
				else:
					_strip(tool, ends, [-half, half], [0.0, 0.0], paint, half * 2.0)
				_bank(tool, ends, half, 0, steps.has(float(i)), bays.get(i, []))
		if used:
			var part := _show(tool.commit(), _road)
			part.visibility_range_end = 1500.0
			_solid(part)


func _corner(tool: SurfaceTool, point: Vector3, uv: Vector2, about: Vector2, up: Vector3) -> void:
	tool.set_normal(up)
	tool.set_uv(uv)
	tool.set_uv2(about)
	tool.add_vertex(point)


func _strip(tool: SurfaceTool, ends: Array, across: Array, up: Array, surface: float, width: float, normal := Vector3.UP) -> void:
	var p := []
	for end: Array in ends:
		for k in 2:
			p.append([end[0] + end[1] * across[k] + Vector3.UP * up[k], Vector2(across[k] + up[k], end[2])])
	for k: int in [0, 1, 2, 1, 3, 2]:
		_corner(tool, p[k][0], p[k][1], Vector2(width, surface), normal)


## Both ends share a cross-section with the next segment. Lower the
## kerb to road height at junctions. UV2 tags 16..31 blend to local soil.
func _bank(tool: SurfaceTool, ends: Array, half: float, first := 0, stairs := false, bay: Array = []) -> void:
	for side in range(first, 2):
		var sign_ := -1.0 if side == 0 else 1.0
		var rows := []
		var truck: bool = not bay.is_empty() and bay[0] != sign_ and bay[2]
		var pull_in: bool = not bay.is_empty() and (bay[0] == sign_ or truck)
		var town := false
		for end: Array in ends:
			var raised := (int(end[6]) & 32) != 0
			town = town or raised
			var top := 0.12 if raised else 0.0
			if end.size() > 7:
				top *= float(end[7])
			var width := 2.25 if raised else 1.05
			var out: Vector3 = end[1] * sign_
			# Nine entries add width for a toll plaza. Ten give an Old City pavement its own width and foot.
			var extra := float(end[8]) if end.size() == 9 else 0.0
			var edge: Vector3 = end[0] + out * (half + extra)
			var toe := 2.6
			if end.size() > 9:
				width = end[8]
				toe = end[9]
			if raised:
				# A pavement runs out gently, so nobody has to jump onto it. On a dam it needs more room.
				var rim := edge + out * (width + SLOPE)
				toe = width + SLOPE + clampf((edge.y - height(rim.x, rim.z) - 0.4) * 1.5, 0.0, 1.0)
			var foot := edge + out * toe
			foot.y = height(foot.x, foot.z) - (.25 if extra > 0.0 else .08) if extra > 0.0 or raised else end[3 + side]
			var kerb := edge
			if pull_in:
				# Two eight-metre tapers open the bank onto a 24 m parking apron.
				var ramp := clampf((5 - absi(bay[1] + rows.size())) * .5, 0.0, 1.0)
				kerb += out * (5.8 * ramp)
				width = lerpf(width, .52, ramp)
				top = lerpf(top, .08, ramp)
				if ramp > 0.0:
					town = true
					# Follow the shop pad even on the downhill side of a bend.
					kerb.y = height(kerb.x, kerb.z) + .035
					foot = kerb + out * (width + .18)
					foot.y = height(foot.x, foot.z) - .12
					if truck:
						top = 0.0
						kerb.y = height(kerb.x, kerb.z) + .018
						width = .45
						foot = kerb + out * .6
						foot.y = height(foot.x, foot.z) - .015
			rows.append([kerb, kerb + out * 0.12 + Vector3.UP * top,
					kerb + out * 0.28 + Vector3.UP * top, kerb + out * width + Vector3.UP * top, foot])
		var paved: float = Vector2(rows[0][3].x - ends[0][0].x, rows[0][3].z - ends[0][0].z).length() - half
		if pull_in:
			for k: int in ([0, 1, 2, 1, 3, 2] if side == 1 else [0, 2, 1, 1, 2, 3]):
				var j := k / 2
				var seam: Vector3 = ends[j][0] + ends[j][1] * half * sign_
				var point: Vector3 = seam if k % 2 == 0 else rows[j][0]
				var uv := Vector2(seam.distance_to(point), (bay[1] + j) * 4.0)
				_corner(tool, point, uv, Vector2(5.8, 8.0 if truck else 38.0), Vector3.UP)
		if half <= 6.0 and not truck and ends[0].size() <= 9:  # leave the runway, taxiways and Old City's own walking routes clear
			for row: Array in rows:
				footpaths.append(row[2].lerp(row[3], 0.5))
		var soil := (int(ends[0][6]) >> (6 * side)) & 15
		var bands := [32, 32, 10, 16.25 + soil] if town else [6, 6, 6, 16 + soil]
		if truck:
			bands = [8, 8, 8, 8]
		# The east-facing openings replace the sloped bank with three steps.
		var opening: bool = stairs and side == 0
		if opening:
			for j in 3:
				var edge := half + 2.25 + 0.38 * j
				var top := 0.12 - 0.15 * j
				_strip(tool, ends, [-edge, -edge - 0.38], [top, top], 11.0, 1.0)
				var bottom := top - 0.15 if j < 2 else -0.8
				_strip(tool, ends, [-edge - 0.38, -edge - 0.38], [top, bottom], 11.0, 1.0, -ends[0][1])
		for band in range(0 if town else 2, 3 if opening else 4):
			var start := 0 if not town and band == 2 else band
			var normal := Vector3.UP
			if band == 0:
				normal = (Vector3.UP - ends[0][1] * sign_).normalized()
			for k: int in ([0, 1, 2, 1, 3, 2] if side == 1 else [0, 2, 1, 1, 2, 3]):
				var row := k / 2
				var point: Vector3 = rows[row][start if k % 2 == 0 else band + 1]
				var distance: float = (point - ends[row][0]).dot(ends[row][1]) * sign_ - half
				var across := paved if band == 3 and town else half * 2.0
				_corner(tool, point, Vector2(distance, ends[row][2]), Vector2(across, bands[band]), normal)


## A stepped court around the well, using the arcade's sandstone treads.
func _well_steps(tool: SurfaceTool) -> void:
	var base := Vector3(-103, 0, 104)
	for direction: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
		var across := Vector3.UP.cross(direction)
		for i in 6:
			var radius := 1.5 + i * .5
			var rise := (i + 1 if i < 3 else 6 - i) * .13
			var edge := base + direction * radius
			var ends := [[edge, across, radius], [edge + direction * .5, across, radius + .5]]
			_strip(tool, ends, [-radius, radius], [rise, rise], 11, 5)
			_strip(tool, ends, [-radius, -radius], [rise, 0], 11, 5, -across)
			_strip(tool, ends, [radius, radius], [0, rise], 11, 5, across)
			for sign_: float in [-1.0, 1.0]:
				var at := edge + direction * (.5 if sign_ > 0 else 0.0)
				var face := [[at - across * radius * sign_, direction, 0], [at + across * radius * sign_, direction, 2 * radius]]
				_strip(tool, face, [0, 0], [rise, 0], 11, 5, direction * sign_)


## Three low sandstone treads outside the north arcade.
func _court_steps(tool: SurfaceTool) -> void:
	for i in int(data.houses):
		if data.kinds[int(_built[i * 5])] != "fort_ruin" or absf(_built[i * 5 + 4]) > 0.01:
			continue
		var base := Vector3(_built[i * 5 + 1], _built[i * 5 + 2], _built[i * 5 + 3])
		for step_i in 3:
			var a := base + Vector3.BACK * (step_i * 0.5)
			var b := a + Vector3.BACK * 0.5
			var top := 0.13 * (3 - step_i)
			var ends := [[a, Vector3.LEFT, step_i * 0.5], [b, Vector3.LEFT, step_i * 0.5 + 0.5]]
			_strip(tool, ends, [-2.5, 2.5], [top, top], 11.0, 5.0)
			var front := [[b + Vector3.LEFT * 2.5, Vector3.BACK, 0.0], [b + Vector3.RIGHT * 2.5, Vector3.BACK, 5.0]]
			_strip(tool, front, [0.0, 0.0], [top, top - 0.13], 11.0, 5.0, Vector3.BACK)
			for side: float in [-1.0, 1.0]:
				_strip(tool, ends, [side * 2.5, side * 2.5], [top, -0.1], 11.0, 5.0, Vector3.LEFT * side)


func _rail_caps(tool: SurfaceTool, end: Array, half: float, sign_: float) -> void:
	var side: Vector3 = end[1]
	var normal := Vector3.UP.cross(side) * sign_
	for s: float in [-1.0, 1.0]:
		for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			var uv := corner * Vector2(0.4, 2.25)
			_corner(tool, end[0] + side * s * (half + uv.x) + Vector3.UP * (uv.y - 1.3), uv, Vector2(1, STONE), normal)


func _bridge(tool: SurfaceTool, ends: Array, half: float) -> void:
	_strip(tool, ends, [-half, half], [0.0, 0.0], 0.0, half * 2.0)
	_strip(tool, ends, [half + 0.4, -half - 0.4], [-1.3, -1.3], STONE, 1.0, Vector3.DOWN)
	for s: float in [-1.0, 1.0]:
		_strip(tool, ends, [s * half, s * half], [0.0, 0.95], STONE, 1.0, ends[0][1] * -s)
		_strip(tool, ends, [s * half, s * (half + 0.4)], [0.95, 0.95], STONE, 1.0)
		_strip(tool, ends, [s * (half + 0.4), s * (half + 0.4)], [0.95, -1.3], STONE, 1.0, ends[0][1] * s)


func _pillar(tool: SurfaceTool, at: Vector3, side: Vector3, half: float) -> void:
	var way := side.cross(Vector3.UP)
	var ring := [side * half * 0.7 + way * 0.9, -side * half * 0.7 + way * 0.9, -side * half * 0.7 - way * 0.9, side * half * 0.7 - way * 0.9]
	for i in 4:
		var a: Vector3 = ring[i]
		var b: Vector3 = ring[(i + 1) % 4]
		var wide_: float = a.distance_to(b)
		var top := at.y - 1.3
		var p := [[Vector3(at.x, top, at.z) + a, Vector2(0.0, 0.0)], [Vector3(at.x, top, at.z) + b, Vector2(wide_, 0.0)], [Vector3(at.x, -18.0, at.z) + a, Vector2(0.0, 20.0)], [Vector3(at.x, -18.0, at.z) + b, Vector2(wide_, 20.0)]]
		for k: int in [0, 1, 2, 1, 3, 2]:
			_corner(tool, p[k][0], p[k][1], Vector2(1.0, STONE), (a + b).normalized())


func _solid(part: MeshInstance3D) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var faces := ConcavePolygonShape3D.new()
	faces.backface_collision = true
	faces.set_faces(part.mesh.get_faces())
	shape.shape = faces
	body.add_child(shape)
	part.add_child(body)


func _roundabouts() -> void:
	# The roads stop at these mouths. Triangulate the shared asphalt once,
	# carrying the path and collision around each corner in the same mesh.
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for junction: Dictionary in data.junctions:
		var h := float(junction.y) + 0.02
		var polygon := PackedVector2Array()
		for arc: Array in junction.arcs:
			var last := []
			var run := 0.0
			for i in range(0, arc.size(), 4):
				var point := Vector3(arc[i], h, arc[i + 1])
				var normal := Vector3(arc[i + 2], 0, arc[i + 3])
				polygon.append(Vector2(point.x, point.z))
				if not last.is_empty():
					run += point.distance_to(last[0])
				var outer := point + normal * 2.6
				var toe := minf(height(outer.x, outer.z) - 0.25, h - 0.52)
				var finish := Vector3(arc[-4], h, arc[-3])
				var rise := minf(1.0, minf(run, point.distance_to(finish)) / 1.5)
				var end := [point, normal, run, toe, toe, false, 682 if junction.town else 390, rise]
				if not last.is_empty():
					_bank(tool, [last, end], 0.0, 1)
				last = end
		var triangles := Geometry2D.triangulate_polygon(polygon)
		for index in triangles:
			var v := polygon[index]
			if junction.radius >= 12:
				var uv := v - Vector2(junction.pos[0], junction.pos[1])
				_corner(tool, Vector3(v.x, h, v.y), uv, Vector2(junction.radius * .4, 41 if Vector2(v.x - 32, v.y + 23).length() < 226 else 39), Vector3.UP)
			else:
				_corner(tool, Vector3(v.x, h, v.y), v, Vector2(0, 8), Vector3.UP)
		if junction.radius >= 12:
			var centre := Vector3(junction.pos[0], h, junction.pos[1])
			var r := float(junction.radius) * 0.4
			for i in 32:
				var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 32.0)
				var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / 32.0)
				var ends := [[centre, a, i * r * TAU / 32.0], [centre, b, (i + 1) * r * TAU / 32.0]]
				_strip(tool, ends, [r, r - 0.12], [0.0, 0.25], 32.0, 1.0)
				_strip(tool, ends, [r - 0.12, 0.0], [0.25, 0.55], 5.0, 1.0)
	var part := _show(tool.commit(), _road)
	_solid(part)


## The sandstone surface lies over the terrain collision. Shallow
## treads share its ramp so wheels and pedestrians have no hard riser.
func _city_walks() -> void:
	var walks: Array = data.get("city_walks", [])
	var widths: Array = data.get("city_widths", [])
	var city_count := walks.size()
	walks = walks + data.get("village_walks", [])
	if walks.is_empty():
		return
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in walks.size():
		var lane: Array = []
		if walks[index] is String:
			var encoded: String = walks[index]
			var delta := encoded.begins_with("~")
			var raw := Marshalls.base64_to_raw(encoded.substr(1) if delta else encoded)
			if delta:
				var x := raw.decode_s16(0)
				var z := raw.decode_s16(2)
				lane.append_array([x,z])
				for k in range(4, raw.size(), 2):
					x += raw.decode_s8(k)
					z += raw.decode_s8(k+1)
					lane.append_array([x,z])
			else:
				for k in range(0, raw.size(), 2):
					lane.append(raw.decode_s16(k))
		else:
			lane = walks[index]
		var run := 0.0
		var previous := []
		var side_widths := PackedByteArray()
		if index < widths.size():
			var packed: String = widths[index]
			var runs := packed.begins_with("~")
			var raw := Marshalls.base64_to_raw(packed.substr(1) if runs else packed)
			if runs:
				for k in range(0,raw.size(),2):
					for repeat in raw[k+1]:
						side_widths.append(raw[k])
			else:
				side_widths = raw
		for i in range(0, lane.size(), 2):
			var a := Vector2(lane[maxi(0, i - 2)], lane[maxi(0, i - 2) + 1])
			var b := Vector2(lane[mini(lane.size() - 2, i + 2)], lane[mini(lane.size() - 2, i + 2) + 1])
			var centre := Vector2(lane[i], lane[i + 1]) * .1
			var normal := Vector2(-(b - a).y, (b - a).x).normalized()
			var fallback := 1.96 if index < 4 else 1.0
			if index >= city_count:
				fallback = 1.45
			var wide_ := side_widths[i / 2] * .02 if not side_widths.is_empty() else fallback
			var edge := []
			for side: float in [-1.0, 1.0]:
				var p := centre + normal * wide_ * side
				edge.append(Vector3(p.x, height(p.x,p.y) + .045, p.y))
			if not previous.is_empty():
				var mid: Vector3 = (edge[0] + edge[1]) * .5
				var last: Vector3 = (previous[0] + previous[1]) * .5
				var length := Vector2(mid.x - last.x, mid.z - last.z).length()
				if index >= city_count:
					_city_paving(tool, previous, edge, run, length, true, 7.0)
				elif absf(mid.y - last.y) > maxf(.06, length * .145):
					_city_treads(tool, previous, edge, length)
				else:
					_city_paving(tool, previous, edge, run, length)
				run += length
			previous = edge
	var lane := _road.duplicate() as ShaderMaterial
	lane.shader = load(PATH + "Lane.gdshader")
	lane.render_priority = -10  # before every shadow and worn patch that lies on it
	var part := _show(tool.commit(), lane)
	part.visibility_range_end = 700.0


func _city_paving(tool: SurfaceTool, from: Array, to: Array, run: float, length: float, drape := true, surface := 45.0) -> void:
	# Sample across the path as well as along it. A wide strip with only
	# corner heights can cut through the ground along a diagonal.
	var curved := false
	if drape:
		for edge: Array in [[from[0],from[1]], [to[0],to[1]], [from[0],to[0]],
				[from[1],to[1]], [from[0],to[1]]]:
			var middle: Vector3 = (edge[0] + edge[1]) * .5
			if absf(height(middle.x,middle.z) + .045 - middle.y) > .018:
				curved = true
				break
	var rows := maxi(1, ceili(length / .55)) if curved else 1
	var columns := 4 if curved else 1
	for j in rows:
		for i in columns:
			for corner: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN,
					Vector2.RIGHT, Vector2.ONE, Vector2.DOWN]:
				var u := (i + corner.x) / columns
				var v := (j + corner.y) / rows
				var a: Vector3 = from[0].lerp(from[1], u)
				var b: Vector3 = to[0].lerp(to[1], u)
				var p := a.lerp(b, v)
				if drape:
					p.y = height(p.x,p.z) + .045
				_corner(tool, p, Vector2(2.0 * u, run + v * length), Vector2(2.0, surface), Vector3.UP)


func _city_treads(tool: SurfaceTool, from: Array, to: Array, length: float) -> void:
	var count := maxi(1, ceili(length / .45))
	for i in count:
		var ends := []
		var ramp := []
		for side in 2:
			var a: Vector3 = from[side].lerp(to[side], float(i) / count)
			var b: Vector3 = from[side].lerp(to[side], float(i + 1) / count)
			var step_y := maxf(a.y, b.y)
			# Keep the cap within 10 cm of the collision surface.
			ramp.append([Vector3(a.x, minf(step_y, a.y + .1), a.z),
				Vector3(b.x, minf(step_y, b.y + .1), b.z)])
			ends.append([a, b])
		_city_paving(tool, [ramp[0][0], ramp[1][0]], [ramp[0][1], ramp[1][1]], 0.0, length / count, false)
		var side_ := 0 if to[0].y > from[0].y else 1
		var direction: Vector3 = to[0] - from[0]
		direction.y = 0.0
		var normal := direction.normalized() * (-1.0 if side_ == 0 else 1.0)
		for k: int in [0, 1, 2, 1, 3, 2]:
			var p: Vector3 = (ends if k < 2 else ramp)[k % 2][side_]
			_corner(tool, p, Vector2(k % 2 * 2.0, p.y), Vector2(2.0, 44.0), normal)


# ---------- around the player

## Keeps the tiles around a place. now: do not wait, somebody is about to stand there.
## way is the speed of a bird. The land it will reach in the next seconds is loaded first.
func follow(at: Vector3, now := false, way := Vector3.ZERO) -> void:
	_hurry = way.length_squared() > 200.0
	var tile := _tile_of(at.x, at.z)
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	_detail_trees(camera.global_position if camera else at)
	if now:
		_finish_near(at)
	if tile != _centre:
		_centre = tile
		_covered = -1
		_move_ground()
		var dropped := false
		for old: Vector2i in _tiles.keys():
			if maxi(absi(old.x - tile.x), absi(old.y - tile.y)) > reach + 1:
				_drop(old)
				dropped = true
		if dropped:
			_let_go()
	if _covered == reach or _waiting.size() >= 2:
		return
	if _hurry and _tiles.has(tile):
		var next := _tile_of(at.x + way.x * AHEAD, at.z + way.z * AHEAD)
		if maxi(absi(next.x - tile.x), absi(next.y - tile.y)) <= reach + 1 and not _tiles.has(next) and not _waiting.has(next) and _inside(next):
			_waiting[next] = WorkerThreadPool.add_task(_prepare.bind(next))
			return
	for ring in reach + 1:
		for j in range(-ring, ring + 1):
			for i in range(-ring, ring + 1):
				var next := tile + Vector2i(i, j)
				if not _tiles.has(next) and not _waiting.has(next) and _inside(next):
					_waiting[next] = WorkerThreadPool.add_task(_prepare.bind(next))
					if _waiting.size() >= 2:
						return
	_covered = reach


## False while the solid ground of a place is still being loaded.
func ground_ready(at: Vector3) -> bool:
	return _tiles.has(_tile_of(at.x, at.z))


## People and vehicles close by may stand on the next tile, so every tile within their reach is needed at once.
func _finish_near(at: Vector3) -> void:
	var need := {_tile_of(at.x, at.z): true}
	for side: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		need[_tile_of(at.x + side.x * SOLID_REACH, at.z + side.y * SOLID_REACH)] = true
	for tile: Vector2i in need:
		if not _tiles.has(tile) and not _waiting.has(tile) and _inside(tile):
			_waiting[tile] = WorkerThreadPool.add_task(_prepare.bind(tile))
	for tile: Vector2i in need:
		_finish(tile)


func _drop(tile: Vector2i) -> void:
	for cairn: Dictionary in _scenery[tile].cairns:
		_fallen_cairns.erase(cairn)
	for solid: RID in _bodies.get(tile, []):
		PhysicsServer3D.free_rid(solid)
	_bodies.erase(tile)
	_row_walls.erase(tile)
	_scenery[tile].clear()
	_scenery.erase(tile)
	_tiles[tile].queue_free()
	_tiles.erase(tile)
	_used.erase(tile)


## RenderingServer instances hold RIDs, so keep the resources until the last tile releases them.
func _let_go() -> void:
	var needed := {}
	for tile: Vector2i in _used:
		needed.merge(_used[tile])
	for what: String in _meshes.keys():
		if not needed.has(what):
			_meshes.erase(what)
			_solids.erase(what)
			_windows.erase(what)
	for path: String in _paints.keys():
		if not needed.has(path):
			_paints.erase(path)
	for path: String in _asked.keys():
		if not needed.has(path) and _arrived(path):
			_take(path)


func _inside(tile: Vector2i) -> bool:
	return tile.x >= 0 and tile.y >= 0 and tile.x < (wide - 1) / side_cells and tile.y < (deep - 1) / side_cells


func _process(_delta: float) -> void:
	var now: int = Time.get_ticks_msec()
	for i in range(_fallen_cairns.size() - 1, -1, -1):
		var cairn: Dictionary = _fallen_cairns[i]
		if now >= cairn.until:
			for stone: Dictionary in cairn.stones:
				cairn.batch.set_instance_transform(stone.index, stone.original)
				stone.pose = stone.original
				stone.active = false
			cairn.until = 0
			_fallen_cairns.remove_at(i)
		else:
			for stone: Dictionary in cairn.stones:
				if not stone.active:
					continue
				var velocity: Vector3 = stone.velocity + Vector3.DOWN * 15.0 * _delta
				var pose: Transform3D = stone.pose
				pose.origin += velocity * _delta
				pose.basis = pose.basis.rotated(stone.axis, stone.spin * _delta)
				var floor_y: float = height(pose.origin.x, pose.origin.z)
				var box: AABB = pose * stone.bounds
				if box.position.y <= floor_y:
					pose.origin.y += floor_y - box.position.y
					velocity.y = absf(velocity.y) * 0.32
					velocity.x *= 0.58
					velocity.z *= 0.58
					stone.spin *= 0.55
					if velocity.length() < 0.7:
						stone.active = false
				stone.pose = pose
				stone.velocity = velocity
				cairn.batch.set_instance_transform(stone.index, pose)
	if _waiting.is_empty() and _steps.is_empty():
		return
	var until := Time.get_ticks_usec() + (850 if _level == 0 and not _hurry else 1500)
	for tile: Vector2i in _waiting.keys():
		if WorkerThreadPool.is_task_completed(_waiting[tile]):
			_finish(tile, true)
			break
	# Never shift a whole tile of work for each prop. Retry pending reads
	# at most once per frame and release completed callables immediately.
	var end := _steps.size()
	while _head < end and Time.get_ticks_usec() < until:
		var next := _steps[_head]
		_steps[_head] = Callable()
		_head += 1
		if not next.call():
			_steps.append(next)
	if _head == _steps.size():
		_steps.clear()
		_head = 0
	elif _head >= 512 and _head * 2 >= _steps.size():
		_steps = _steps.slice(_head)
		_head = 0


func _move_ground() -> void:
	var side := reach * 2 + 1
	for i in _patches.size():
		var tile := _centre + Vector2i(i % side - reach, i / side - reach)
		_patches[i].visible = i < side * side and _inside(tile)
		_patches[i].position = Vector3(origin.x + tile.x * TILE, 0.0, origin.y + tile.y * TILE)
	var from := origin + Vector2(_centre - Vector2i(reach, reach)) * TILE
	_far.set_shader_parameter("hole", Vector4(from.x, from.y, from.x + side * TILE, from.y + side * TILE))


## On another thread: the solid ground and the places of everything on it.
func _prepare(tile: Vector2i) -> void:
	var faces := PackedVector3Array()
	var x0 := tile.x * side_cells
	var z0 := tile.y * side_cells
	for j in range(z0, z0 + side_cells):
		for i in range(x0, x0 + side_cells):
			var x := origin.x + i * step
			var z := origin.y + j * step
			if not old_city_terrain and x >= -150.0 and x < 150.0 and z >= -150.0 and z < 150.0:
				continue  # the finished block has its own ground
			var at := j * wide + i
			var a := Vector3(x, heights[at], z)
			var b := Vector3(x + step, heights[at + 1], z)
			var c := Vector3(x, heights[at + wide], z + step)
			var d := Vector3(x + step, heights[at + wide + 1], z + step)
			faces.append_array([a, b, c, b, d, c])
	var groups := {}
	var foot_entries := []
	var nat_cells := {}  # Vector2i(cell) -> PackedArrays buffer
	var fld_cells := {}  # Vector2i(cell) -> PackedArrays buffer
	for i: int in _things.get(tile, PackedInt32Array()):
		var sort: String = data.sorts[int(_plants[i * 6])]
		var at := Vector3(_plants[i * 6 + 1], _plants[i * 6 + 2], _plants[i * 6 + 3])
		var turn := _plant_basis(i, sort, at)
		if _rock_points.has(sort):
			_rock_hull(sort, turn.x.length())
		_add(groups, sort, at, Transform3D(turn, at))
		var patch := _foot_for_thing(sort, i, at, turn)
		if not patch.is_empty():
			foot_entries.append(patch)
			_dress_foot(nat_cells, fld_cells, sort, i, at, turn)
	for i: int in _houses.get(tile, PackedInt32Array()):
		var kind: String = data.kinds[int(_built[i * 5])]
		var at := Vector3(_built[i * 5 + 1], _built[i * 5 + 2], _built[i * 5 + 3])
		var yaw: float = _built[i * 5 + 4]
		_add(groups, kind, at, Transform3D(Basis(Vector3.UP, yaw), at))
		if kind.begins_with("terrace_"):
			for house: Array in _row_houses(i, Transform3D(Basis(Vector3.UP, yaw), at), data.sizes[kind][0], data.sizes[kind][1]):
				var spot: Transform3D = house[1]
				_add(groups, ("row:" if house[2] else "core:") + str(house[0]), spot.origin, spot)
		var hpatch := _foot_for_house(kind, i, at, yaw)
		if not hpatch.is_empty():
			foot_entries.append(hpatch)
	var ground: ConcavePolygonShape3D = null
	if not faces.is_empty():
		ground = ConcavePolygonShape3D.new()
		ground.backface_collision = true
		ground.set_faces(faces)
	_lock.lock()
	_ready_made[tile] = [ground, groups, foot_entries, nat_cells, fld_cells]
	_lock.unlock()


func _slope_normal(at: Vector3) -> Vector3:
	var hx := height(at.x + 1.0, at.z) - height(at.x - 1.0, at.z)
	var hz := height(at.x, at.z + 1.0) - height(at.x, at.z - 1.0)
	return Vector3(-hx, 2.0, -hz).normalized()


## The part of every kind of object that touches the ground: middle and size, seen from above. Read once from the models.
func _measure_feet() -> void:
	for what: String in data.sorts:
		if TRUNK.has(what):
			_feet[what] = Rect2(-Vector2.ONE * TRUNK[what] / 2.0, Vector2.ONE * TRUNK[what])
			continue
		if ROCKS.has(what) or what in NO_FOOT or Things.set_of(what) in ["wall_city", "wall_old", "road_marks"]:
			continue
		if what == "Banana":
			_feet[what] = Rect2(-0.4, -0.4, 0.8, 0.8)  # its low leaves are not its foot
			continue
		var bounds := Things.mesh(what).get_aabb()
		if absf(bounds.position.y) > 0.15 or bounds.size.y < 0.15:
			continue  # hangs on a wall, or is only a mark on the ground
		var foot := Rect2()
		var found := false
		for point: Vector3 in Things.mesh(what).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			if point.y < bounds.position.y + 0.2:
				var spot := Vector2(point.x, point.z)
				foot = foot.expand(spot) if found else Rect2(spot, Vector2.ZERO)
				found = true
		_feet[what] = foot


## Colour of worn earth on the ground at this place: near the colour of the ground itself, so the patch has no edge.
func _worn(at: Vector3) -> Color:
	var i := clampi(roundi((at.x - origin.x) / step), 0, wide - 1)
	var j := clampi(roundi((at.z - origin.y) / step), 0, deep - 1)
	var ground := Color(MEAN[kinds_of_ground[j * wide + i] & 127]).srgb_to_linear()
	return ground.lerp(Color(0.12, 0.075, 0.04), 0.5) * 0.7


func _foot_for_thing(sort: String, idx: int, at: Vector3, turn: Basis) -> Array:
	if not _feet.has(sort) or absf(at.y - height(at.x, at.z)) > 0.3:
		return []  # on a roof, a wall, a bridge or the water
	var foot: Rect2 = _feet[sort]
	var middle := at + turn * Vector3(foot.get_center().x, 0.0, foot.get_center().y)
	var size := foot.size * turn.x.length()
	var rim := clampf(0.4 * maxf(size.x, size.y), 0.2, 0.8)
	var paint := _worn(at)
	paint.a = 0.6
	var round_foot := TRUNK.has(sort) or maxf(size.x, size.y) < 0.5
	size = Vector2.ONE * (maxf(size.x, size.y) * 1.5 + rim * 2.0) if round_foot else size + Vector2.ONE * rim * 2.0
	var xf := Shadows.slope_transform(middle, _slope_normal(middle), atan2(turn.z.x, turn.z.z), size)
	return [xf, paint, Color(fmod(idx * 0.6180339, 1.0), 0.0 if round_foot else rim, 0.85, 0.65)]


func _foot_for_house(kind: String, idx: int, at: Vector3, yaw: float) -> Array:
	if kind in NO_FOOT or absf(at.y - height(at.x, at.z)) > 0.3:
		return []
	var room: Array = data.sizes[kind]
	var rim := 0.9
	var paint := _worn(at)
	paint.a = 0.5
	var middle := at + Basis(Vector3.UP, yaw) * Vector3(0.0, 0.0, -float(room[1]) / 2.0)  # it stands behind the middle of its front
	var xf := Shadows.slope_transform(middle, _slope_normal(at), yaw, Vector2(room[0], room[1]) + Vector2.ONE * rim * 2.0)
	return [xf, paint, Color(fmod(idx * 0.381966 + 0.17, 1.0), rim, 0.8, 0.55)]


## Ground kind at a world point (masked to the 7-bit terrain kind).
func _ground_kind(at: Vector3) -> int:
	var i := clampi(roundi((at.x - origin.x) / step), 0, wide - 1)
	var j := clampi(roundi((at.z - origin.y) / step), 0, deep - 1)
	return kinds_of_ground[j * wide + i] & 127


## Reads vertex arrays and materials once on the main thread for off-thread scatter building.
func _load_scatter_sources() -> void:
	for name: String in ["DryLeaves", "PebblePatch"]:
		var m := Things.mesh(name)
		if m == null or m.get_surface_count() == 0:
			continue
		var arr := m.surface_get_arrays(0)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = arr[Mesh.ARRAY_NORMAL] if arr[Mesh.ARRAY_NORMAL] != null else PackedVector3Array()
		var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV] if arr[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		_scatter_src[name] = [v, n, uv, idx]
		var set_name := "field_bits" if name == "PebblePatch" else "nature"
		if not _scatter_mats.has(set_name):
			_scatter_mats[set_name] = Things.paint(set_name)  # the model file itself holds no picture


## Worker-thread-safe: appends a transformed copy of a cached scatter mesh into PackedArrays.
func _append_scatter(buf: Array, what: String, xf: Transform3D) -> void:
	if not _scatter_src.has(what):
		return
	var src: Array = _scatter_src[what]
	var sv: PackedVector3Array = src[0]
	var sn: PackedVector3Array = src[1]
	var suv: PackedVector2Array = src[2]
	var si: PackedInt32Array = src[3]
	var dv: PackedVector3Array = buf[0]
	var dn: PackedVector3Array = buf[1]
	var duv: PackedVector2Array = buf[2]
	var di: PackedInt32Array = buf[3]
	var base := dv.size()
	var nxf := xf.basis.orthonormalized()
	for j in sv.size():
		dv.append(xf * sv[j])
		dn.append(nxf * sn[j] if j < sn.size() else Vector3.UP)
		duv.append(suv[j] if j < suv.size() else Vector2.ZERO)
	if si.is_empty():
		for j in sv.size():
			di.append(base + j)
	else:
		for j in si.size():
			di.append(base + si[j])


const SCATTER_FAR := 89.0  ## 45 m on Low + half diagonal of a 62.5 m cell (44 m)


func _scatter_cell_buf(cells: Dictionary, p: Vector3) -> Array:
	var key := Vector2i(floori(p.x / CELL), floori(p.z / CELL))
	if not cells.has(key):
		cells[key] = [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array()]
	return cells[key]


func _commit_scatter(buf: Array, mat: Material, node_name: String) -> MeshInstance3D:
	var dv: PackedVector3Array = buf[0]
	if dv.is_empty():
		return null
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = dv
	arr[Mesh.ARRAY_NORMAL] = buf[1]
	arr[Mesh.ARRAY_TEX_UV] = buf[2]
	arr[Mesh.ARRAY_INDEX] = buf[3]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var node := MeshInstance3D.new()
	node.name = node_name
	node.mesh = mesh
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end = SCATTER_FAR
	return node


## Adds small grass tufts, fallen leaves and pebbles around feet from existing models.
## Built off-thread into 62.5 m cell PackedArrays so each cell culls at 89 m on Low.
func _dress_foot(nat_cells: Dictionary, fld_cells: Dictionary, sort: String, idx: int, at: Vector3, turn: Basis) -> void:
	if at.x >= -150.0 and at.x < 150.0 and at.z >= -150.0 and at.z < 150.0:
		return  # Old City and stunt park have their own paving and running lines
	var is_tree := TRUNK.has(sort)
	var is_stone := sort in ["StoneWell", "StoneWall", "StoneCairn", "StoneLion", "Rocks", "Milestone"]
	if not is_tree and not is_stone:
		return
	var foot: Rect2 = _feet[sort]
	var radius := maxf(foot.size.x, foot.size.y) * 0.5 * turn.x.length() + 0.35
	var n := 1 + (idx % 3)  # 1..3 uneven scatter per foot
	for k in n:
		var ang := fmod(float(idx * 3 + k) * 2.39996, TAU)
		var dist := radius + fmod(float(idx + k * 7) * 0.29, 0.75)
		var p := Vector3(at.x + cos(ang) * dist, 0.0, at.z + sin(ang) * dist)
		p.y = height(p.x, p.z)
		if absf(p.y - at.y) > 0.35:
			continue
		var yaw := fmod(float(idx * 5 + k * 11) * 1.13, TAU)
		var sc := 0.42 + fmod(float(idx + k * 3) * 0.17, 0.38)
		var basis := Basis(Vector3.UP, yaw).scaled(Vector3.ONE * sc)
		if is_tree and k == 0:
			_append_scatter(_scatter_cell_buf(nat_cells, p), "DryLeaves", Transform3D(basis, p))
		elif is_stone and k == 0:
			var pbasis := Basis(Vector3.UP, yaw).scaled(Vector3.ONE * (0.38 + fmod(float(idx) * 0.11, 0.24)))
			_append_scatter(_scatter_cell_buf(fld_cells, p), "PebblePatch", Transform3D(pbasis, p))


func _add(groups: Dictionary, what: String, at: Vector3, spot: Transform3D) -> void:
	var span := CELL / 2.0 if what in ["city_shops", "shop_house", "tile_house_a"] else CELL / 3.0 if what.begins_with("row:") else CELL
	var key := [what, floori(at.x / span), floori(at.z / span)]
	if not groups.has(key):
		groups[key] = []
	groups[key].append(spot)


func _finish(tile: Vector2i, background := false) -> void:
	if _tiles.has(tile) or not _inside(tile):
		return
	if _waiting.has(tile):
		WorkerThreadPool.wait_for_task_completion(_waiting[tile])
		_waiting.erase(tile)
	else:
		_prepare(tile)
	_lock.lock()
	var made: Array = _ready_made[tile]
	_ready_made.erase(tile)
	_lock.unlock()
	if background and maxi(absi(tile.x - _centre.x), absi(tile.y - _centre.y)) > reach + 1:
		return  # a teleport overtook this request
	var body := StaticBody3D.new()
	add_child(body)
	_tiles[tile] = body
	_scenery[tile] = Scenery.new()
	var air := Overhead.new()
	air.name = "Overhead"
	body.add_child(air)
	_highway.place(self, body, tile)
	if made[0] != null:
		body.shape_owner_add_shape(body.create_shape_owner(body), made[0])
	if made.size() > 2:
		var foot_batch := Shadows.make_batch(made[2])
		if foot_batch != null:
			body.add_child(foot_batch)
	if made.size() > 3:
		var nat_mat: Material = _scatter_mats.get("nature")
		for key: Vector2i in made[3]:
			var nat := _commit_scatter(made[3][key], nat_mat, "FootScatterNature_%d_%d" % [key.x, key.y])
			if nat != null:
				body.add_child(nat)
	if made.size() > 4:
		var fld_mat: Material = _scatter_mats.get("field_bits")
		for key: Vector2i in made[4]:
			var fld := _commit_scatter(made[4][key], fld_mat, "FootScatterField_%d_%d" % [key.x, key.y])
			if fld != null:
				body.add_child(fld)
	for key: Array in made[1]:
		_steps.append(_place.bind(tile, body.get_instance_id(), key[0], made[1][key]))


## A coordinate can be reused before an old placement reaches the front of the queue.
func tile_body(tile: Vector2i, id: int) -> StaticBody3D:
	var body: StaticBody3D = _tiles.get(tile)
	return body if body != null and body.get_instance_id() == id else null


## One group of the same thing, with its solid parts. False when its model is not here yet.
func _place(tile: Vector2i, id: int, what: String, spots: Array) -> bool:
	var body := tile_body(tile, id)
	if body == null:
		return true
	if what.begins_with("core:"):
		_row_solids(tile, body, what.trim_prefix("core:"), spots)
		return true
	var row := what.begins_with("row:")
	if not _used.has(tile):
		_used[tile] = {}
	_used[tile][what] = true
	if _prop_path.has(what):
		var path: String = _prop_path[what]
		_used[tile][path] = true
		if not _paints.has(path):
			if not _arrived(path):
				return false
			_paints[path] = _take(path)
		if not _paints[path]:
			_meshes[what] = []
	elif (row or what in MODELS and _made(what)) and not _meshes.has(what) and not _read(tile, what):
		return false
	if TRUNK.has(what):
		var air := body.get_node("Overhead") as Overhead
		var bounds := Things.mesh(what).get_aabb()
		for spot: Transform3D in spots:
			air.crown(what, bounds, spot)
			_note_tree(_scenery[tile].trees, what, spot)
	var solid := RID()
	if row:
		_row_solids(tile, body, what.trim_prefix("row:"), spots)
	for spot: Transform3D in ([] if row else spots):
		var size := spot.basis.x.length()
		for shape: Array in _solids_of(what, size):
			if not solid.is_valid():
				solid = PhysicsServer3D.body_create()
				PhysicsServer3D.body_set_mode(solid, PhysicsServer3D.BODY_MODE_STATIC)
				PhysicsServer3D.body_attach_object_instance_id(solid, body.get_instance_id())
			PhysicsServer3D.body_add_shape(solid, shape[0].get_rid(), Transform3D(spot.basis.orthonormalized(), spot.origin) * shape[1])
	if solid.is_valid():
		PhysicsServer3D.body_set_space(solid, get_world_3d().space)
		if not _bodies.has(tile):
			_bodies[tile] = []
		_bodies[tile].append(solid)
	var look := _look_of(what)
	if look.is_empty():
		return true
	var middle: Vector3 = spots[0].origin
	var signal_head := what.trim_suffix("Far") in Signals.MODELS
	if not signal_head and not row and not data.sizes.has(what):
		_draw_static(_scenery[tile], look[0], look[1], spots, look[2], TRUNK.has(what), what)
		return true
	var items := []
	for spot: Transform3D in spots:
		var local := Transform3D(spot.basis, spot.origin - middle)
		if signal_head:
			var arm := signals.nearest(spot.origin)
			var state := Color(0,0,0,0)
			if arm:
				# Legacy roadside posts originally faced across the pavement.
				if what.trim_suffix("Far") == "TrafficLight":
					local.basis = Basis.looking_at(-arm.outward).scaled_local(spot.basis.get_scale())
				state = Color(fmod(arm.offset,Signals.CYCLE) / Signals.CYCLE,1,0,0)
			items.append([local,Color.WHITE,state])
		else:
			items.append([local, _row_tint(spot.origin), Color.WHITE] if row else [local])
	var paint: Material = signals.faces(what,look[1]) if signal_head else look[1]
	var part := _group(look[0], paint, items, signal_head or row)
	part.position = middle
	part.visibility_range_end = look[2]
	if row or data.sizes.has(what) and what != "fort_wall":
		near_house(part, what)
	body.add_child(part)
	return true


## Walls of the houses in a row, up to the eaves of each.
func _row_solids(tile: Vector2i, body: StaticBody3D, kind: String, spots: Array) -> void:
	var solid := PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(solid, PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_attach_object_instance_id(solid, body.get_instance_id())
	for spot: Transform3D in spots:
		var box := BoxShape3D.new()
		box.size = Vector3(ROW[kind][0], ROW[kind][2], ROW[kind][1]) * spot.basis.get_scale()
		PhysicsServer3D.body_add_shape(solid, box.get_rid(), spot.orthonormalized().translated_local(Vector3(0, box.size.y / 2.0, -box.size.z / 2.0)))
		_row_walls.get_or_add(tile, []).append(box)
	PhysicsServer3D.body_set_space(solid, get_world_3d().space)
	if not _bodies.has(tile):
		_bodies[tile] = []
	_bodies[tile].append(solid)


func _range_end(instance: RID, distance: float) -> void:
	RenderingServer.instance_geometry_set_visibility_range(instance, 0, distance, 0, 0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)


## Same cell, material and culling distance as a MultiMeshInstance3D. A lone
## prop can use the original mesh directly, without a one-element MultiMesh.
func _draw_static(scenery: Scenery, mesh: Mesh, paint: Material, spots: Array, distance: float, plant: bool, what: String) -> void:
	if what == "StoneCairn":
		_draw_cairns(scenery, spots, distance)
		return
	if _rock_points.has(what):
		paint = _rock_material()
	var pose: Transform3D = spots[0]
	var cairn_spots: Array = spots.duplicate() if what == "StoneCairn" else []
	var base := mesh.get_rid()
	var bounds := AABB()
	var batch: MultiMesh
	if spots.size() == 1:
		bounds = pose * mesh.get_aabb()
	else:
		pose.basis = Basis.IDENTITY
		batch = MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.mesh = mesh
		batch.instance_count = spots.size()
		for i in spots.size():
			var spot: Transform3D = spots[i]
			spot.origin -= pose.origin
			batch.set_instance_transform(i, spot)
		scenery.batches.append(batch)
		base = batch.get_rid()
		bounds = batch.get_aabb()
	var instance := RenderingServer.instance_create2(base, get_world_3d().scenario)
	scenery.instances.append(instance)
	RenderingServer.instance_set_transform(instance, pose)
	for i in cairn_spots.size():
		var original: Transform3D = cairn_spots[i]
		if batch != null:
			original.origin -= pose.origin
		scenery.cairns.append({"at": cairn_spots[i].origin, "original": original,
			"batch": batch, "index": i, "instance": instance, "until": 0})
	var fading := paint if plant else Fade.paint(paint, distance, false, maxf(mesh.get_aabb().size.x, mesh.get_aabb().size.z) > 2.0 and mesh.get_aabb().position.y > -0.2)
	RenderingServer.instance_geometry_set_material_override(instance, fading.get_rid())
	RenderingServer.instance_geometry_set_cast_shadows_setting(instance, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	var room := bounds.size.length() / 2.0 + 1.0
	if plant:
		scenery.plants[instance] = room
		distance = _reach + room
	elif fading != paint:
		distance += room  # each thing goes by itself, the group only when all are gone
	_range_end(instance, distance)


func _cairn_pose(cairn: Dictionary, pose: Transform3D) -> void:
	if cairn.batch != null:
		cairn.batch.set_instance_transform(cairn.index, pose)
	else:
		RenderingServer.instance_set_transform(cairn.instance, pose)


func topple_cairn(at: Vector3) -> bool:
	for scenery: Scenery in _scenery.values():
		for cairn: Dictionary in scenery.cairns:
			if cairn.at.distance_to(at) < 1.25 and cairn.until == 0:
				for j in cairn.stones.size():
					var stone: Dictionary = cairn.stones[j]
					if j == 0:
						continue
					stone.active = true
					var away: Vector3 = (stone.pose.origin - at).slide(Vector3.UP).normalized()
					var angle: float = randf() * TAU
					stone.velocity = away * (2.0 + randf() * 2.2) + Vector3(cos(angle), 2.5 + randf() * 2.0, sin(angle))
					stone.axis = Vector3(randf(), randf(), randf()).normalized()
					stone.spin = randf_range(4.0, 10.0)
				cairn.until = Time.get_ticks_msec() + 18000
				_fallen_cairns.append(cairn)
				return true
	return false


func _draw_cairns(scenery: Scenery, spots: Array, distance: float) -> void:
	var mesh: Mesh = Things.mesh("Boulder")
	var paint: Material = _rock_material()
	var bounds: AABB = mesh.get_aabb()
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = mesh
	batch.instance_count = spots.size() * 4
	for i in spots.size():
		var spot: Transform3D = spots[i]
		var pile := {"at": spot.origin, "batch": batch, "stones": [], "until": 0}
		var level: float = spot.origin.y
		for j in 4:
			var scale: float = [0.20, 0.17, 0.15, 0.13][j]
			var yaw: float = fmod(float(i * 19 + j * 11) * 1.73, TAU)
			var side: Vector3 = Vector3(sin(yaw) * 0.09, 0.0, cos(yaw) * 0.08)
			var pose := Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * scale), spot.origin + side)
			pose.origin.y = level - bounds.position.y * scale
			level += bounds.size.y * scale
			var index: int = i * 4 + j
			batch.set_instance_transform(index, pose)
			pile.stones.append({"index": index, "original": pose, "pose": pose,
				"bounds": bounds, "velocity": Vector3.ZERO,
				"axis": Vector3.RIGHT, "spin": 0.0, "active": false})
		scenery.cairns.append(pile)
	scenery.batches.append(batch)
	var instance := RenderingServer.instance_create2(batch.get_rid(), get_world_3d().scenario)
	scenery.instances.append(instance)
	RenderingServer.instance_geometry_set_material_override(instance, paint.get_rid())
	RenderingServer.instance_geometry_set_cast_shadows_setting(instance, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	_range_end(instance, distance + 3.0)


## Reads a building on another thread, so the picture never waits for it. True when look and solid parts are ready.
func _read(tile: Vector2i, what: String) -> bool:
	var path := _path(what.trim_prefix("row:"))
	var model := path + ("_Row.glb" if what.begins_with("row:") else ".glb")
	var paint := path + ".tres"
	_used[tile][model] = true
	_used[tile][paint] = true
	var ready := _arrived(model)
	if not _arrived(paint) or not ready:
		return false
	var packed := _take(model) as PackedScene
	var material := _take(paint) as Material
	if not packed or not material:
		_meshes[what] = []
		return true
	var scene := packed.instantiate()
	_meshes[what] = [(scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh, material, real_reach(what) + 70.0]
	var solids := []
	for solid: CollisionShape3D in scene.find_children("*", "CollisionShape3D", true, false):
		var spot := Transform3D.IDENTITY
		var up: Node = solid
		while up != scene:
			spot = (up as Node3D).transform * spot
			up = up.get_parent()
		solids.append([solid.shape, spot])
	_solids[what] = solids
	scene.free()
	return true


## Request each file once, including atlases shared by several kinds of prop.
func _arrived(path: String) -> bool:
	if not _asked.has(path):
		_asked[path] = ResourceLoader.load_threaded_request(path)
		return _asked[path] != OK
	return ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_IN_PROGRESS


## Keep procedural mesh creation separate from threaded mesh registration.
## A material can still be loading while the next sign is built.
func loading_mesh() -> bool:
	for path: String in _asked:
		if path.ends_with(".glb") and not _arrived(path):
			return true
	return false


## Only collect completed requests. Never retry a failed texture on the driving thread.
func _take(path: String) -> Resource:
	var result: Resource
	if _asked[path] == OK:
		result = ResourceLoader.load_threaded_get(path)
	_asked.erase(path)
	if result == null:
		push_error("Could not stream " + path)
	return result


## Metres to which a building is drawn as its full model.
func real_reach(kind: String) -> float:
	if kind.begins_with("row:"):
		return ROW_REACH
	if kind == "port_crane":
		return CRANE_REACH
	if kind in ["haveli", "apartment"]:
		return CITY_HOUSE_REACH
	if kind in ["village_house", "village_hut", "farm_barn", "lake_house"]:
		return VILLAGE_REACH
	return HOUSE_REACH if float(data.sizes[kind][2]) < 15.0 else 200.0


static func _path(kind: String) -> String:
	return "res://assets/%s/%s" % [kind, kind.to_pascal_case()]


static func _made(kind: String) -> bool:
	return kind in MODELS and ResourceLoader.exists(_path(kind) + ".glb")


## A piece of old wall with teeth on top.
func _wall_mesh(size: Vector3) -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var blocks := [AABB(Vector3(-size.x / 2.0, -4.0, -size.z), Vector3(size.x, size.y + 3.0, size.z)), AABB(Vector3(-size.x / 2.0, size.y - 1.4, -size.z - 0.25), Vector3(size.x, 0.4, size.z + 0.5))]
	for i in 4:
		blocks.append(AABB(Vector3(-size.x / 2.0 + 0.7 + i * size.x / 4.0, size.y - 1.0, -0.8), Vector3(1.7, 1.3 - 0.35 * (i % 3), 0.8)))
	for b: AABB in blocks:
		for side: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.FORWARD, Vector3.BACK]:
			var u := Vector3.UP if side.y == 0.0 else Vector3.FORWARD
			var v := side.cross(u)
			var middle := b.get_center() + side * b.size / 2.0
			for corner: Vector2 in [Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1), Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1)]:
				var at := middle + (v * corner.x + u * corner.y) * b.size / 2.0
				_corner(tool, at, Vector2(at.dot(v), -at.dot(u)), Vector2(1.0, STONE + 2), side)
	return tool.commit()


func _look_of(what: String) -> Array:
	if not _meshes.has(what):
		if what == "fort_wall":
			_meshes[what] = [_wall_mesh(Vector3(data.sizes[what][0], data.sizes[what][2], data.sizes[what][1])), _road, 700.0]
		else:
			_meshes[what] = []
			if what in data.sorts and not ROCKS.has(what):
				var kind := Things.set_of(what)
				_meshes[what] = [Things.mesh(what + "_Mid" if TRUNK.has(what) and Things.has(what + "_Mid") else what), _leaf[kind] if TRUNK.has(what) else _low[kind] if what in SWAYS else _paints[_prop_path[what]], float(data.prop_ranges.get(what, 60.0))]
	return _meshes[what]


## Building a scaled hull can take several milliseconds. Do this in _prepare,
## outside the lock. Two neighbouring tiles may discover the same size together.
func _rock_hull(what: String, size: float) -> Array:
	var scale_by := snappedf(size, 0.25)
	var key := what + str(scale_by)
	_lock.lock()
	var found: Array = _rock_hulls.get(key, [])
	_lock.unlock()
	if not found.is_empty():
		return found
	var points := PackedVector3Array()
	for point: Vector3 in _rock_points[what]:
		points.append(point * scale_by)
	var hull := ConvexPolygonShape3D.new()
	hull.points = points
	_lock.lock()
	var result: Array = _rock_hulls.get_or_add(key, [[hull, Transform3D.IDENTITY]])
	_lock.unlock()
	return result


func _solids_of(what: String, size: float) -> Array:
	if _rock_points.has(what):
		return _rock_hull(what, size)
	if _solids.has(what):
		return _solids[what]
	var out := []
	if data.sizes.has(what):
		var room: Array = data.sizes[what]
		var box := BoxShape3D.new()
		var footing := 8.0 if what.begins_with("terrace_") else 0.0
		box.size = Vector3(room[0], room[2] + footing, room[1])
		if what != "city_gate" and what != "fort_gate":
			out.append([box, Transform3D(Basis.IDENTITY, Vector3(0.0, (room[2] - footing) / 2.0, -room[1] / 2.0))])
	elif what == "StoneLion":
		var lion := BoxShape3D.new()
		lion.size = Vector3(0.92, 2.0, 1.1)
		out.append([lion, Transform3D(Basis.IDENTITY, Vector3.UP)])
	elif what == "BusStop":
		# Open in front: back, two sides, roof and the bench. Middle and size of each.
		for part: Array in [[Vector3(0.0, 1.35, -0.81), Vector3(3.9, 2.7, 0.08)], [Vector3(-1.97, 1.35, 0.0), Vector3(0.08, 2.7, 1.57)],
				[Vector3(1.97, 1.35, 0.0), Vector3(0.08, 2.7, 1.57)], [Vector3(0.0, 2.74, 0.0), Vector3(4.0, 0.1, 1.69)], [Vector3(0.0, 0.225, -0.58), Vector3(2.2, 0.45, 0.42)]]:
			var wall := BoxShape3D.new()
			wall.size = part[1]
			out.append([wall, Transform3D(Basis.IDENTITY, part[0])])
	elif TRUNK.has(what):
		var post := BoxShape3D.new()
		post.size = Vector3(TRUNK[what], 5.0, TRUNK[what])
		out.append([post, Transform3D(Basis.IDENTITY, Vector3(0.0, 2.3, 0.0))])
	elif what in data.sorts and not ROCKS.has(what) and what != "Boulder" and (what == "FieldGate" or Things.set_of(what) in ["street_coast", "road", "village", "island_wild", "props", "street_old", "street_city", "street_wild"]):
		var bounds := Things.mesh(what).get_aabb()
		var box := BoxShape3D.new()
		var centre := bounds.get_center()
		box.size = bounds.size.max(Vector3.ONE * 0.1)
		if what == "RoadSign":
			box.size = Vector3(0.23, 2.1, 0.23)
			for x: float in [-1.87, 1.87]:
				out.append([box, Transform3D(Basis.IDENTITY, Vector3(x, 1.05, 0.0))])
			_solids[what] = out
			return out
		if what in ["HighwayLamp", "StreetLamp", "PowerPole", "TrafficLight", "Billboard", "StrawUmbrella"]:
			box.size = Vector3(0.28, bounds.size.y, 0.28)
			centre = Vector3(-1.165 if what == "HighwayLamp" else 0.0, bounds.size.y / 2.0, -0.79 if what == "StreetLamp" else 0.0)
		if what == "Billboard":
			box.size = Vector3(0.94, bounds.size.y, 0.55)
		out.append([box, Transform3D(Basis.IDENTITY, centre)])
	_solids[what] = out
	return out


func _exit_tree() -> void:
	for path: String in _asked.keys():
		_take(path)
	for scenery: Scenery in _scenery.values():
		scenery.clear()
	_scenery.clear()
	for tile: Vector2i in _waiting:
		WorkerThreadPool.wait_for_task_completion(_waiting[tile])
	for tile: Vector2i in _bodies:
		for solid: RID in _bodies[tile]:
			PhysicsServer3D.free_rid(solid)
