extends Node3D
## Grass, paddy and wheat made of single blades. Three fixed MultiMeshes for each layer follow the view. Placement is resolved in small slices.

const CELL := 8.0
const SIDE := 101
const COUNT := SIDE * SIDE
## Two layers for Low, Medium and High: full clumps around the player, and few and broader blades that carry the field on into the distance.
const NEAR := [11.0, 24.0, 32.0]
const FAR := [22.0, 52.0, 68.0]
const FAR_SPACING := 1.6
const DENSITY := [0.55, 0.96, 1.0]
const PAVED := [6, 8, 9, 10, 11]  ## weeds grow here only in the joint behind the pavement
const GROUND := [0, 2, 3, 5, 7, 13, 14, 15]

var island
var spacing := 1.0
var far_layer: Node3D
var _reach := NEAR
var _road_cells := {}
var _house_cells := {}
var _batches: Array[MultiMesh] = []
var _full_meshes: Array[Mesh] = []
var _low_meshes: Array[Mesh] = []
var _materials: Array[ShaderMaterial] = []
var _active := {}
var _cells_by_kind := [[], [], []]
var _center := Vector2i(1000000, 1000000)
var _side := 33
var _scan_cursor := -1
var _cursor := 0
var _pending := PackedVector2Array()
var _offsets := PackedVector2Array()
var _level := 0
var _last_usec := 0
var _scratch := [0, Transform3D.IDENTITY, Color.WHITE]


func setup(owner: Node3D) -> void:
	island = owner
	var distant := spacing > 1.0
	if distant:
		_reach = FAR
	else:
		_index_obstacles()
		far_layer = get_script().new()
		far_layer.spacing = FAR_SPACING
		far_layer._road_cells = _road_cells
		far_layer._house_cells = _house_cells
		add_child(far_layer)
		far_layer.setup(owner)
	_offsets.append(Vector2.ZERO)
	for radius in range(1, SIDE / 2 + 1):
		for x in range(-radius, radius + 1):
			_offsets.append(Vector2(x, -radius))
			_offsets.append(Vector2(x, radius))
		for z in range(-radius + 1, radius):
			_offsets.append(Vector2(-radius, z))
			_offsets.append(Vector2(radius, z))
	var meshes: Array[Mesh] = [_clump(24, 0.62, 0.24, 0.58, 0.085, 0.0), _clump(24, 0.56, 0.45, 0.78, 0.07, 0.12), _clump(15, 0.54, 0.78, 1.05, 0.035, 1.0)]
	if distant:
		meshes = [_clump(11, 1.05, 0.22, 0.50, 0.10, 0.0), _clump(11, 1.0, 0.45, 0.78, 0.10, 0.0), _clump(11, 1.0, 0.78, 1.05, 0.075, 0.0)]
	_full_meshes = meshes
	_low_meshes = [_clump(12, 0.62, 0.24, 0.58, 0.11, 0.0), _clump(12, 0.56, 0.45, 0.78, 0.09, 0.12), _clump(8, 0.54, 0.78, 1.05, 0.05, 1.0)]
	if distant:
		_low_meshes = [_clump(6, 1.05, 0.22, 0.50, 0.14, 0.0), _clump(6, 1.0, 0.45, 0.78, 0.14, 0.0), _clump(6, 1.0, 0.78, 1.05, 0.11, 0.0)]
	var tips := ["#bdd069", "#b4cb5c", "#dcbc62"]
	for kind in 3:
		var material := ShaderMaterial.new()
		material.shader = preload("res://assets/island/Grass.gdshader")
		material.set_shader_parameter("range", _reach[0])
		material.set_shader_parameter("inner", 7.0 if distant else 0.0)
		material.set_shader_parameter("tip", Color(tips[kind]))
		_materials.append(material)
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.use_colors = true
		multi.mesh = meshes[kind]
		multi.instance_count = COUNT
		multi.visible_instance_count = 0
		_batches.append(multi)
		var node := MultiMeshInstance3D.new()
		node.multimesh = multi
		node.material_override = material
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.extra_cull_margin = 110.0
		add_child(node)
	set_process(true)


## A patch of single blades, each one bent triangle. grain: how many of them carry an ear of three facets.
static func _clump(blades: int, spread: float, low: float, high: float, wide: float, grain: float) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in blades:
		var turn := i * 2.39996 + _hash(i, 3) * 0.8
		var root := Vector3.RIGHT.rotated(Vector3.UP, turn) * spread * sqrt((i + 0.5) / blades)
		var face := Vector3.RIGHT.rotated(Vector3.UP, _hash(i, 11) * TAU)
		var tall := lerpf(low, high, _hash(i, 7))
		var bend := face.cross(Vector3.UP) * tall * lerpf(0.10, 0.42 if grain < 1.0 else 0.16, _hash(i, 5))
		var top := root + Vector3.UP * tall + bend
		var own := _hash(i, 13)
		for p: Array in [[root - face * wide * 0.5, 0.0], [root + face * wide * 0.5, 0.0], [top, 1.0]]:
			tool.set_uv(Vector2(p[1], own))
			tool.set_uv2(Vector2.ZERO)
			tool.add_vertex(p[0])
		if _hash(i, 17) >= grain:
			continue
		var neck := root.lerp(top, 0.86)
		var hang := (top - root).normalized() * 0.16 + bend.normalized() * 0.035
		for k in 3:
			var a := face.rotated(Vector3.UP, k * TAU / 3.0) * 0.034
			for p: Vector3 in [neck, neck + hang * 0.45 + a, neck + hang]:
				tool.set_uv(Vector2(1.0, own))
				tool.set_uv2(Vector2(1.0, 0.0))
				tool.add_vertex(p)
	return tool.commit()


func set_quality(level: int) -> void:
	if far_layer != null:
		far_layer.set_quality(level)
	_level = clampi(level, 0, 2)
	_side = mini(SIDE, ceili(_reach[_level] / spacing) * 2 + 1)
	for material in _materials:
		material.set_shader_parameter("range", _reach[_level])
	for i in _batches.size():
		var batch := _batches[i]
		batch.mesh = (_low_meshes if _level == 0 else _full_meshes)[i]
		batch.visible_instance_count = 0
	_active.clear()
	for cells: Array in _cells_by_kind:
		cells.clear()
	_center = Vector2i(1000000, 1000000)
	_scan_cursor = -1
	_pending.clear()
	_cursor = 0


func _cell(at: Vector2) -> Vector2i:
	return Vector2i(floori(at.x / CELL), floori(at.y / CELL))


func _add_obstacle(table: Dictionary, center: Vector2, radius: float, item: Array) -> void:
	var lo := _cell(center - Vector2.ONE * radius)
	var hi := _cell(center + Vector2.ONE * radius)
	for z in range(lo.y, hi.y + 1):
		for x in range(lo.x, hi.x + 1):
			var key := Vector2i(x, z)
			if not table.has(key):
				table[key] = []
			table[key].append(item)


func _index_obstacles() -> void:
	for road: Dictionary in island.data.roads:
		var line: Array = road.line
		for j in range(0, line.size() - 5, 5):
			var a := Vector2(float(line[j]), float(line[j + 2]))
			var b := Vector2(float(line[j + 5]), float(line[j + 7]))
			var bits := 0 if road.edges.is_empty() else int(road.edges[j / 5])
			var half := float(road.wide) * 0.5 + (2.25 if bits & (32 | 32 << 6) else 0.65)  # a town pavement or a verge
			var middle := (a + b) * 0.5
			_add_obstacle(_road_cells, middle, a.distance_to(b) * 0.5 + half + 4.0, [a, b, half])
	for junction: Dictionary in island.data.junctions:
		var centre := Vector2(float(junction.pos[0]), float(junction.pos[1]))
		var radius := float(junction.radius) + 2.7
		_add_obstacle(_road_cells, centre, radius + 4.0, [centre, centre, radius])
	for encoded in island.data.get("city_walks", []) + island.data.get("village_walks", []):
		var lane := PackedVector2Array()
		if encoded is String:
			var raw := Marshalls.base64_to_raw(encoded.substr(1) if encoded.begins_with("~") else encoded)
			if encoded.begins_with("~"):
				var x := int(raw.decode_s16(0))
				var z := int(raw.decode_s16(2))
				lane.append(Vector2(x, z) * 0.1)
				for k in range(4, raw.size(), 2):
					x += raw.decode_s8(k)
					z += raw.decode_s8(k + 1)
					lane.append(Vector2(x, z) * 0.1)
			else:
				for k in range(0, raw.size(), 4):
					lane.append(Vector2(raw.decode_s16(k), raw.decode_s16(k + 2)) * 0.1)
		else:
			for k in range(0, encoded.size(), 2):
				lane.append(Vector2(encoded[k], encoded[k + 1]) * 0.1)
		for k in range(lane.size() - 1):
			var a := lane[k]
			var b := lane[k + 1]
			_add_obstacle(_road_cells, (a + b) * 0.5, a.distance_to(b) * 0.5 + 2.7, [a, b, 2.35])
	var built: PackedFloat32Array = island._built
	for i in built.size() / 5:
		var kind: String = island.data.kinds[int(built[i * 5])]
		var size: Array = island.data.sizes[kind]
		var at := Vector2(built[i * 5 + 1], built[i * 5 + 3])
		var half := Vector2(float(size[0]), float(size[1])) * 0.5 + Vector2.ONE * 0.9
		var yaw: float = built[i * 5 + 4]
		at += Vector2(0.0, -float(size[1]) * 0.5).rotated(-yaw)  # a house stands behind the middle of its front
		_add_obstacle(_house_cells, at, half.length(), [at, half, yaw])
	var stop: int = island.data.sorts.find("BusStop")
	var things: PackedFloat32Array = island._plants
	for i in range(0, int(island.data.things) * 6, 6):
		if int(things[i]) == stop:
			var at := Vector2(things[i + 1], things[i + 3])
			_add_obstacle(_house_cells, at, 2.5, [at, Vector2(2.1, 1.0), things[i + 4]])


func _road_clearance(at: Vector2) -> float:
	var best := 1000.0
	var key := _cell(at)
	if not _road_cells.has(key):
		return best
	for road: Array in _road_cells[key]:
		var a: Vector2 = road[0]
		var b: Vector2 = road[1]
		var ab := b - a
		var u := clampf((at - a).dot(ab) / maxf(ab.length_squared(), 0.001), 0.0, 1.0)
		best = minf(best, at.distance_to(a + ab * u) - float(road[2]))
	return best


func _house_clear(at: Vector2) -> bool:
	var key := _cell(at)
	if not _house_cells.has(key):
		return true
	for house: Array in _house_cells[key]:
		var delta: Vector2 = (at - house[0]).rotated(float(house[2]))
		var half: Vector2 = house[1]
		if absf(delta.x) < half.x and absf(delta.y) < half.y:
			return false
	return true


static func _hash(x: int, z: int) -> float:
	var n := x * 374761393 + z * 668265263
	n = (n ^ (n >> 13)) * 1274126177
	return float((n ^ (n >> 16)) & 65535) / 65535.0


func _remove_cell(cell: Vector2i) -> void:
	if not _active.has(cell):
		return
	var record: Vector2i = _active[cell]
	var kind := record.x
	var index := record.y
	var cells: Array = _cells_by_kind[kind]
	var last := cells.size() - 1
	var batch := _batches[kind]
	if index != last:
		var moved: Vector2i = cells[last]
		batch.set_instance_transform(index, batch.get_instance_transform(last))
		batch.set_instance_color(index, batch.get_instance_color(last))
		cells[index] = moved
		_active[moved] = Vector2i(kind, index)
	cells.pop_back()
	_active.erase(cell)


func _place_cell(cell: Vector2i, has_result: bool) -> void:
	_remove_cell(cell)
	if not has_result:
		return
	var kind: int = _scratch[0]
	var cells: Array = _cells_by_kind[kind]
	var index := cells.size()
	if index >= COUNT:
		return
	var batch := _batches[kind]
	batch.set_instance_transform(index, _scratch[1])
	batch.set_instance_color(index, _scratch[2])
	cells.append(cell)
	_active[cell] = Vector2i(kind, index)


## Resolves a world cell into the caller's reusable result array.
func _sample_into(x: int, z: int, result: Array) -> bool:
	var jitter := Vector2(_hash(x, z) - 0.5, _hash(z + 37, x - 19) - 0.5) * 0.76
	var at := Vector2(float(x) * spacing, float(z) * spacing) + jitter
	if at.x < island.origin.x + 2.0 or at.y < island.origin.y + 2.0:
		return false
	if at.x > island.origin.x + (island.wide - 2) * island.step or at.y > island.origin.y + (island.deep - 2) * island.step:
		return false
	if absf(at.x) < 151.0 and absf(at.y) < 151.0:
		return false  # Old City and stunt course have overlapping finished surfaces.
	var p := Vector3(at.x, 0.0, at.y)
	var kind: int = island._ground_kind(p)
	var joint := kind in PAVED
	if kind not in GROUND and kind != 12 and not joint:
		return false
	var clearance := _road_clearance(at)
	if clearance < 0.35 or joint and clearance > (4.5 if kind == 6 else 1.3) or not _house_clear(at):
		return false
	p.y = island.height(at.x, at.y)
	if p.y < island.sea + 0.45 or p.y < island.water(p) + 0.15:
		return false
	var normal: Vector3 = island._slope_normal(p)
	if normal.y < 0.79:
		return false
	var h := _hash(x + 107, z - 39)
	# Thick beside the roads and in the fields, with thinner drifts between.
	var drift := 0.5 + 0.5 * sin(at.x * 0.17 + sin(at.y * 0.11) * 2.0) * cos(at.y * 0.13)
	var coverage := 0.98 if kind in [12, 13, 14] else 0.8 if kind == 6 else 0.5 if joint else lerpf(0.72, 1.0, maxf(drift, 1.0 - clampf((clearance - 1.0) / 4.0, 0.0, 1.0)))
	if kind in [3, 7]:
		coverage *= 0.75  # bare earth shows through
	if h > coverage * DENSITY[_level]:
		return false
	var crop := 2 if kind == 12 else 1 if kind in [13, 14] else 0
	var scale := (0.8 + _hash(z, x + 67) * 0.45) * (0.7 if joint else 1.0)
	var basis := Basis(Quaternion(Vector3.UP, normal)) * Basis(Vector3.UP, _hash(x - 31, z + 97) * TAU)
	basis = basis.scaled(Vector3.ONE * scale)
	# Instance colours are read as they are, so the ground colour is changed to linear light here.
	var tint := Color(island.MEAN[kind]).srgb_to_linear() * (0.86 + h * 0.2)
	tint.a = 1.0
	result[0] = crop
	result[1] = Transform3D(basis, p)
	result[2] = tint
	return true


func sample(x: int, z: int) -> Array:
	var result := [0, Transform3D.IDENTITY, Color.WHITE]
	return result if _sample_into(x, z, result) else []


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var start := Time.get_ticks_usec()
	var at := camera.global_position
	var center := Vector2i(roundi(at.x / spacing), roundi(at.z / spacing))
	var moved := center != _center
	if moved:
		var old := _center
		_center = center
		if old.x == 1000000 or absi(center.x - old.x) >= _side or absi(center.y - old.y) >= _side:
			_pending.clear()
			_cursor = 0
			_scan_cursor = 0
			_active.clear()
			for cells: Array in _cells_by_kind:
				cells.clear()
			for batch in _batches:
				batch.visible_instance_count = 0
		else:
			for x in range(old.x - _side / 2, old.x + _side / 2 + 1):
				if x < center.x - _side / 2 or x > center.x + _side / 2:
					for z in range(old.y - _side / 2, old.y + _side / 2 + 1):
						_remove_cell(Vector2i(x, z))
			for z in range(old.y - _side / 2, old.y + _side / 2 + 1):
				if z < center.y - _side / 2 or z > center.y + _side / 2:
					for x in range(old.x - _side / 2, old.x + _side / 2 + 1):
						_remove_cell(Vector2i(x, z))
			if _scan_cursor < 0:
				for x in range(center.x - _side / 2, center.x + _side / 2 + 1):
					if x < old.x - _side / 2 or x > old.x + _side / 2:
						for z in range(center.y - _side / 2, center.y + _side / 2 + 1):
							_pending.append(Vector2(x, z))
				for z in range(center.y - _side / 2, center.y + _side / 2 + 1):
					if z < old.y - _side / 2 or z > old.y + _side / 2:
						for x in range(center.x - _side / 2, center.x + _side / 2 + 1):
							if x >= old.x - _side / 2 and x <= old.x + _side / 2:
								_pending.append(Vector2(x, z))
	for material in _materials:
		material.set_shader_parameter("viewer", Vector2(at.x, at.z))
	var processed := 0
	while processed < 24 and Time.get_ticks_usec() - start < 250 and (_scan_cursor >= 0 or _cursor < _pending.size()):
		var cell := Vector2.ZERO
		if _scan_cursor >= 0:
			cell = Vector2(_center) + _offsets[_scan_cursor]
			_scan_cursor += 1
			if _scan_cursor >= _side * _side:
				_scan_cursor = -1
		else:
			cell = _pending[_cursor]
			_cursor += 1
		processed += 1
		var x := int(cell.x)
		var z := int(cell.y)
		if absi(x - _center.x) > _side / 2 or absi(z - _center.y) > _side / 2:
			continue
		_place_cell(Vector2i(x, z), _sample_into(x, z, _scratch))
	if _scan_cursor < 0 and _cursor >= _pending.size():
		_pending.clear()
		_cursor = 0
	if moved or processed > 0:
		for kind in 3:
			_batches[kind].visible_instance_count = _cells_by_kind[kind].size()
	_last_usec = Time.get_ticks_usec() - start
