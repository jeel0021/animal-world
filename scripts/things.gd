extends RefCounted
## Shared sets for street props, plants, rocks and temple gardens. Each set uses one material.
## Use merge() for things that never move and node() for things that do.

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


static func set_of(thing: String) -> String:
	mesh(thing)
	return _sets[thing]


static func node(thing: String) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = mesh(thing)
	part.material_override = paint(set_of(thing))
	return part


## One mesh for many things of one set. items: arrays of [name, transform].
static func merge(items: Array, kind: String) -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for item: Array in items:
		tool.append_from(mesh(item[0]), 0, item[1])
	var part := MeshInstance3D.new()
	part.mesh = tool.commit()
	part.material_override = paint(kind)
	return part
