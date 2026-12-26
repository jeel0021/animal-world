extends RefCounted
## Shared sets for street props, plants, rocks and temple gardens. Each set uses one material.
## Use merge() for things that never move and node() for things that do.

const Fade := preload("res://scripts/fade.gd")
const SETS := {
	"mission_props": "res://assets/mission_props/MissionProps",
	"wall_city": "res://assets/wall_city/WallCity",
	"field_bits": "res://assets/field_bits/FieldBits",
	"street_coast": "res://assets/street_coast/StreetCoast",
	"wall_old": "res://assets/wall_old/WallOld",
	"road_marks": "res://assets/road_marks/RoadMarks",
	"street_old": "res://assets/street_old/StreetOld",
	"street_city": "res://assets/street_city/StreetCity",
	"street_wild": "res://assets/street_wild/StreetWild",
	"road": "res://assets/island_props/IslandRoad",
	"village": "res://assets/island_props/IslandVillage",
	"island_wild": "res://assets/island_props/IslandWild",
	"props": "res://assets/props/Props", "nature": "res://assets/nature/Nature", "wild": "res://assets/wild/Wild", "temple_props": "res://assets/temple_props/TempleProps"}

static var _meshes := {}
static var _sets := {}
static var _joined := {}


static func paint(kind: String) -> Material:
	return load(SETS[kind] + ".tres") as Material


static func _read() -> void:
	for kind: String in SETS:
		var scene := (load(SETS[kind] + ".glb") as PackedScene).instantiate()
		for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			_meshes[String(part.name)] = part.mesh
			_sets[String(part.name)] = kind
		scene.free()


static func mesh(thing: String) -> Mesh:
	if _meshes.is_empty():
		_read()
	return _meshes[thing] as Mesh


static func has(thing: String) -> bool:
	if _meshes.is_empty():
		_read()
	return _meshes.has(thing)


static func set_of(thing: String) -> String:
	mesh(thing)
	return _sets[thing]


static func node(thing: String) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh(thing)
	part.material_override = paint(set_of(thing))
	return part


## How joined plants are painted: they sway, and a tree gives way to its detailed model near the camera.
static func joined(kind: String) -> ShaderMaterial:
	if not _joined.has(kind):
		var look := ShaderMaterial.new()
		look.shader = load("res://assets/island/Tree.gdshader")
		look.set_shader_parameter("paint", (paint(kind) as StandardMaterial3D).albedo_texture)
		look.set_shader_parameter("joined", true)
		look.set_shader_parameter("reach", 1e6)
		_joined[kind] = look
	return _joined[kind]


## Like merge(), for sets with plants in them. Trees go in as their light model.
static func _merge_plants(items: Array, kind: String) -> MeshInstance3D:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var places := PackedVector2Array()
	var colors := PackedColorArray()
	var order := PackedInt32Array()
	for item: Array in items:
		var swapped := has(item[0] + "_Mid")
		var source := mesh(item[0] + "_Mid" if swapped else item[0]).surface_get_arrays(0)
		var place: Transform3D = item[1]
		var first := points.size()
		var some: PackedVector3Array = source[Mesh.ARRAY_VERTEX]
		points.append_array(place * some)
		var turned: PackedVector3Array = Transform3D(place.basis.orthonormalized()) * (source[Mesh.ARRAY_NORMAL] as PackedVector3Array)
		normals.append_array(turned)
		uvs.append_array(source[Mesh.ARRAY_TEX_UV])
		var where := PackedVector2Array()
		where.resize(some.size())
		where.fill(Vector2(place.origin.x, place.origin.z) if swapped else Vector2(1e6, 0.0))
		places.append_array(where)
		if source[Mesh.ARRAY_COLOR] != null:
			colors.append_array(source[Mesh.ARRAY_COLOR])
		else:
			var still := PackedColorArray()
			still.resize(some.size())
			still.fill(Color.WHITE)
			colors.append_array(still)
		for i: int in source[Mesh.ARRAY_INDEX]:
			order.append(first + i)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_TEX_UV2] = places
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = order
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var part := MeshInstance3D.new()
	part.mesh = made
	part.material_override = joined(kind)
	return part


## One mesh for many things of one set. items: arrays of [name, transform].
static func merge(items: Array, kind: String, reach := 0.0) -> MeshInstance3D:
	if kind in ["nature", "wild"]:
		return _merge_plants(items, kind)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var arms := PackedFloat32Array()  # from each thing's own origin to its points, for Fade.gdshader
	for item: Array in items:
		var one := mesh(item[0])
		tool.append_from(one, 0, item[1])
		if reach > 0.0:
			for point: Vector3 in one.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				var arm: Vector3 = item[1].basis * point
				arms.append_array([arm.x, arm.y, arm.z])
	var part := MeshInstance3D.new()
	part.material_override = paint(kind)
	if reach > 0.0:
		var arrays := tool.commit_to_arrays()
		arrays[Mesh.ARRAY_CUSTOM0] = arms
		var made := ArrayMesh.new()
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		part.mesh = made
		part.material_override = Fade.paint(part.material_override, reach, true)
	else:
		part.mesh = tool.commit()
	return part
