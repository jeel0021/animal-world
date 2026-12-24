extends SceneTree
## Dump the actual render and collision triangles for road_check.py.
func _initialize() -> void:
	var island := preload("res://world/island.gd").new()
	island.data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/island/island.json"))
	island._road = ShaderMaterial.new()
	island._old_roads()
	assert(island.get_child_count() == 1)
	var part := island.get_child(0) as MeshInstance3D
	assert(part.material_override == island._road and part.mesh.get_surface_count() == 1)
	var mesh := part.mesh
	var solid := part.get_child(0).get_child(0) as CollisionShape3D
	assert(solid.shape.get_faces() == mesh.get_faces())
	var arrays := mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var tags: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var rows := []
	for i in vertices.size():
		var p := vertices[i]
		rows.append([p.x, p.y, p.z, uv[i].x, uv[i].y, tags[i].x, tags[i].y])
	print("BLOCK ", JSON.stringify(rows))
	island.free()
	quit()
