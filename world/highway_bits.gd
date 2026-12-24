extends RefCounted
## All templates face +Z. Only lettering UVs and gantry supports vary by location.
const SET := "res://assets/highway_bits/HighwayBits"
const PLACES := [
	"Old City", "Suryanagar", "Port Bandar", "Pahadi Hills",
	"Jungle reserve", "Lake", "Dam", "Hill fort",
	"Farmland", "Beach island", "Stadium", "Industrial area",
	"Airport", "Southern islands", "Lighthouse", "Waterfall",
	"Runway", "Wetlands", "Fishing village"]
const ARROWS := ["left", "right", "ahead", "slight_left", "slight_right"]
var tiles := {}
var arms := {}
var _templates := {}
var _variants := {}
var _boxes := {}
var _paint: StandardMaterial3D


func index(tile: Vector2i, record: Array) -> void:
	if not tiles.has(tile):
		tiles[tile] = []
	tiles[tile].append(record)
	if record[0] == "SignalArm":
		arms[foot(record[1], record[3])] = true


static func foot(x: float, z: float) -> Vector2i:
	return Vector2i(roundi(x * 100), roundi(z * 100))


func _load_set() -> void:
	var scene := (load(SET + ".glb") as PackedScene).instantiate()
	_paint = load(SET + ".tres")
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh := part.mesh as ArrayMesh
		mesh.surface_set_material(0, _paint)
		_templates[String(part.name)] = mesh
	scene.free()


## One row is [English place key, arrow, whole kilometres]. Frames fit the number of rows.
func board(kind: String, rows: Array = [], far := false, span := 16.0) -> Mesh:
	if _templates.is_empty():
		_load_set()
	var key := kind + ("Far" if far else "")
	var base: Mesh = _templates[key]
	if kind not in ["HighwayGantry", "DistanceBoard", "PlaceBoard", "SpeedLimit"]:
		return base
	var variant := [key, rows, span]
	if _variants.has(variant):
		return _variants[variant]
	var arrays := base.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var toll: bool = kind == "HighwayGantry" and not rows.is_empty() and rows[0][0] == "Toll"
	var panels := clampi(rows.size(), 1, 4)
	var lines := clampi(rows.size(), 1, 3)
	if kind == "HighwayGantry" or kind == "DistanceBoard":
		arrays[Mesh.ARRAY_INDEX] = _trim(arrays, kind, panels, lines, toll)
	for i in points.size():
		var p := points[i]
		var pixel := uv[i] * 1024.0
		if kind == "SpeedLimit":
			if pixel.x < 72 and pixel.y < 568 and not rows.is_empty():
				var cell := ["30", "40", "50"].find(str(rows[0][0]))
				if cell >= 0:
					uv[i] += Vector2(768 + 72 * cell, -144) / 1024.0
			continue
		# The beam projects 2 cm beyond the frames at both ends.
		if kind == "HighwayGantry" and (p.y < 5.499 or absf(p.x) > 8.31 or (p.y < 5.501 and absf(p.z) < .24)):
			points[i].x += signf(p.x) * maxf(0, span - 16) * .5
		if kind == "HighwayGantry" and p.y > 5.49 and p.z >= .269 and absf(p.x) < 8.31:
			if toll:
				points[i].x = clampf(p.x + 6.45, -1.85, 1.85)
				if pixel.x > 200 and pixel.x < 380 and pixel.y > 568 and pixel.y < 664:
					uv[i] = (Vector2(1,769) + (pixel - Vector2(201,569)) * Vector2(158.0/178,54.0/94)) / 1024
				continue
			# Centre the group, including the shield, on the unscaled beam.
			var shift := (4 - panels) * 1.85
			points[i].x = p.x - shift if p.x >= 6.499 else minf(p.x + shift, 6.5 - shift)
		elif kind == "DistanceBoard":
			if p.y > 2.19 and p.z > .082:
				# Inset the lettering from the white border on every row.
				if pixel.y < 496:
					var middle := 4.95 - floorf((5.5 - p.y) / 1.1) * 1.1
					points[i].y = lerpf(middle, p.y, .84)
				points[i].y -= (3 - lines) * 1.1
			elif p.y > 5.49:
				points[i].y -= (3 - lines) * 1.1
		if pixel.y >= 496:
			continue
		var slot := 0
		if kind == "HighwayGantry":
			slot = clampi(roundi((p.x + 6.45) / 3.7), 0, 3)
		elif kind == "DistanceBoard":
			slot = clampi(floori((5.5 - p.y) / 1.1), 0, 2)
		uv[i] = _letter(pixel, slot, rows) / 1024.0
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uv
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	result.surface_set_material(0, _paint)
	_variants[variant] = result
	return result


## Discard unused faces before translating the surviving plates and legends.
static func _trim(arrays: Array, kind: String, panels: int, lines: int, toll: bool) -> PackedInt32Array:
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var kept := PackedInt32Array()
	for j in range(0, indices.size(), 3):
		var i := indices[j]
		var p := (points[i] + points[indices[j+1]] + points[indices[j+2]]) / 3.0
		if kind == "HighwayGantry" and p.y > 5.49 and p.z >= .269 and absf(points[i].x) < 8.31:
			# Nudge side faces into their own plate at a shared boundary.
			var x := p.x - normals[i].x * .01
			if toll and (p.z > .342 or x > -4.6):
				continue
			if x > -8.3 + panels * 3.7 and x < 6.5:
				continue
		elif kind == "DistanceBoard" and p.y > 2.19 and p.z > .082 and p.y < 5.5 - lines * 1.1 + .02:
			continue
		kept.append_array(indices.slice(j, j+3))
	return kept


static func _letter(pixel: Vector2, slot: int, rows: Array) -> Vector2:
	var blank := Vector2(420, 468)
	if slot >= rows.size():
		return blank
	var row: Array = rows[slot]
	var place := PLACES.find(row[0])
	if place < 0:
		return blank
	if pixel.y < 440:
		return pixel + Vector2((place % 4 - slot) * 256, floori(place / 4.0) * 88)
	if pixel.x >= 512:
		var arrow := ARROWS.find(row[1])
		return pixel + Vector2((arrow - floori((pixel.x - 512) / 64)) * 64, 0) if arrow >= 0 else blank
	if pixel.x >= 440:
		return pixel # km
	# The template reads 14, 25, 36, 47 with a spare hundreds cell.
	var old := floori(pixel.x / 40)
	var divisor := 100 if old == 10 else (10 if old == slot + 1 else 1)
	var km := clampi(int(row[2]), 0, 999)
	if km < divisor and divisor > 1:
		return blank
	var digit := floori(km / float(divisor)) % 10
	return Vector2(digit * 40 + (2 if pixel.x - old * 40 < 20 else 38), pixel.y)


## Boxes are local to each support. Only the beam spans traffic.
static func solids(kind: String, span := 16.0, rows := 3) -> Array[AABB]:
	var boxes: Array[AABB] = []
	if kind == "HighwayGantry":
		var half := maxf(span, 16) * .5
		for x: float in [-half, half]:
			boxes.append(AABB(Vector3(x-.5, 0, -.5), Vector3(1, .55, 1)))
			boxes.append(AABB(Vector3(x-.225, .55, -.225), Vector3(.45, 4.95, .45)))
		boxes.append(AABB(Vector3(-half-.32, 5.5, -.27), Vector3(2*half+.64, 1.7, .61)))
	elif kind == "SignalArm":
		boxes.append(AABB(Vector3(-.5, 0, -.5), Vector3(1, .5, 1)))
		boxes.append(AABB(Vector3(-.145, .5, -.145), Vector3(.29, 6.8, .29)))
		boxes.append(AABB(Vector3(6.75, 5.5, -.17), Vector3(.5, 1.6, .34)))
	elif kind in ["DistanceBoard", "SpeedBoard", "PlaceBoard"]:
		var offset := 1.7 if kind == "DistanceBoard" else 1.15
		for x: float in ([0.0] if kind == "PlaceBoard" else [-offset, offset]):
			boxes.append(AABB(Vector3(x-.075, 0, -.075), Vector3(.15, 2.2, .15)))
		var w := 4.2 if kind == "DistanceBoard" else 3.0
		var h := 1.1 * clampi(rows, 1, 3) if kind == "DistanceBoard" else (3.0 if kind == "SpeedBoard" else 1.05)
		boxes.append(AABB(Vector3(-w*.5, 2.2, -.08), Vector3(w, h, .16)))
	else:
		var h := 7.7 if kind == "VillageLamp" else (5.0 if kind == "SignalPole" else 2.7)
		var r := .12 if h > 3 else .05
		boxes.append(AABB(Vector3(-r, 0, -r), Vector3(2*r, h, 2*r)))
	return boxes


func place(island: Node3D, body: StaticBody3D, tile: Vector2i) -> void:
	var cells := {}
	var lights := []
	for record: Array in tiles.get(tile, []):
		var kind: String = record[0]
		var at := Vector3(record[1], record[2], record[3])
		var pose := Transform3D(Basis(Vector3.UP, record[4]), at)
		var span := float(record[6]) if record.size() > 6 else 16.0
		for bounds in solids(kind, span, record[5].size()):
			if not _boxes.has(bounds.size):
				var box := BoxShape3D.new()
				box.size = bounds.size
				_boxes[bounds.size] = box
			var owner := body.create_shape_owner(body)
			body.shape_owner_set_transform(owner, pose.translated_local(bounds.get_center()))
			body.shape_owner_add_shape(owner, _boxes[bounds.size])
		if kind == "SignalArm":
			lights.append(pose)
			continue
		var cell: Vector3 = (at / float(island.CELL)).floor() * island.CELL
		cell.y = 0
		if not cells.has(cell):
			cells[cell] = []
		pose.origin -= cell
		cells[cell].append([kind, record[5], span, pose])
	for cell: Vector3 in cells:
		island._steps.append(_draw_cell.bind(island, tile, body.get_instance_id(), cell, cells[cell]))
	if not lights.is_empty():
		var mesh := board("SignalArm")
		island._meshes["SignalArm"] = [mesh, _paint, 125.0]
		island._place(tile, body.get_instance_id(), "SignalArm", lights)


## Board lettering and merging share the same frame budget as other tile scenery.
func _draw_cell(island: Node3D, tile: Vector2i, id: int, cell: Vector3, boards: Array) -> bool:
	var body: StaticBody3D = island.tile_body(tile, id)
	if body == null:
		return true
	if island.loading_mesh():
		return false
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for item: Array in boards:
		tool.append_from(board(item[0], item[1], false, item[2]), 0, item[3])
	var part := MeshInstance3D.new()
	part.mesh = tool.commit()
	part.position = cell
	part.material_override = _paint
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.visibility_range_end = 125 + island._room(part)
	body.add_child(part)
	# The vertices are copied. Do not keep every board seen since the start.
	_variants.clear()
	return true
