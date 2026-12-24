extends MultiMeshInstance3D
## Two quads per pole in one batch. The camera-facing head and the pool
## share a material. Cache each road plane after its tile has loaded.
const HEAD := {"StreetLamp":Vector3(0,5.49,.72),"HighwayLamp":Vector3(1.18,7.04,0)}
const CELL := 96.0
var _grid := {}
var _last := Vector3.INF

func _cell(at: Vector3) -> Vector2i:
	return Vector2i(floori(at.x/CELL),floori(at.z/CELL))

func _index(head: Vector3, foot: Vector3) -> void:
	var cell := _cell(head)
	if not _grid.has(cell):
		_grid[cell] = []
	_grid[cell].append([head,Vector3(head.x,foot.y,head.z),null])

func build(island: Node3D, old: PackedVector3Array) -> void:
	for p in old:
		_index(p,Vector3.ZERO)
	var plants: PackedFloat32Array = island._plants
	var heads := HEAD.duplicate()
	if "VillageLamp" in island.data.sorts:
		var box := preload("res://scripts/things.gd").mesh("VillageLamp").get_aabb()
		heads.VillageLamp = Vector3(0,box.end.y-.25,0)
	for i in int(island.data.things):
		var k := i*6
		var kind: String = island.data.sorts[int(plants[k])]
		kind = kind.trim_suffix("Far")
		if heads.has(kind):
			var foot := Vector3(plants[k+1],plants[k+2],plants[k+3])
			_index(foot + island._plant_basis(i,kind,foot)*heads[kind],foot)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = QuadMesh.new()
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://world/street_lights.gdshader")
	material_override = paint
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF

func _pool(at: Vector3) -> Transform3D:
	var ray := PhysicsRayQueryParameters3D.create(at+Vector3.UP,at-Vector3.UP,1)
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	var up := Vector3.UP
	if not hit.is_empty() and hit.normal.y > .92:
		at = hit.position
		up = hit.normal
	return plane(at,up)

static func plane(at: Vector3, up: Vector3) -> Transform3D:
	var x := up.cross(Vector3.BACK).normalized()
	return Transform3D(Basis(x,x.cross(up),-up).scaled_local(Vector3(8,8,1)),at+up*.055)

func follow(at: Vector3, mood: String) -> void:
	visible = mood in ["night","monsoon"]
	if not visible or at.distance_squared_to(_last)<64:
		return
	_last = at
	var cell := _cell(at)
	var nearby := []
	for i in range(-1,2):
		for j in range(-1,2):
			for lamp: Array in _grid.get(cell+Vector2i(i,j),[]):
				if at.distance_squared_to(lamp[0]) < CELL*CELL:
					nearby.append(lamp)
	if multimesh.instance_count < nearby.size()*2:
		multimesh.instance_count = maxi(64,nearby.size()*2)
	multimesh.visible_instance_count = nearby.size()*2
	for i in nearby.size():
		var lamp: Array = nearby[i]
		if lamp[2] == null:
			lamp[2] = _pool(lamp[1])
		multimesh.set_instance_transform(i*2,Transform3D(Basis.IDENTITY,lamp[0]))
		multimesh.set_instance_custom_data(i*2,Color(1,0,0,0))
		multimesh.set_instance_transform(i*2+1,lamp[2])
		multimesh.set_instance_custom_data(i*2+1,Color(0,0,0,0))
