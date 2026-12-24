extends MultiMeshInstance3D
## A soft dark patch where something stands on the ground, at every quality level. Without it things seem to float.
## People, vehicles and loose things share this one mesh. The city lays its own patches with patch().

const HEIGHT := 0.014  ## above the ground, so the two surfaces do not flicker
const MOST := 64
const FAR := 45.0

var _users := preload("res://scripts/road_users.gd").new()
static var _paint: ShaderMaterial
static var _quad: PlaneMesh


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material_override = paint()
	custom_aabb = AABB(Vector3.ONE * -4000.0, Vector3.ONE * 8000.0)  # the whole island, whoever is near moves with the player
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = quad_mesh()
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0


static func quad_mesh() -> PlaneMesh:
	if _quad == null:
		_quad = PlaneMesh.new()
		_quad.size = Vector2.ONE
	return _quad


static func paint() -> ShaderMaterial:
	if _paint == null:
		_paint = ShaderMaterial.new()
		_paint.shader = preload("res://world/foot_patch.gdshader")
	return _paint


## Builds a transform aligned to the ground normal so patches follow slopes cleanly.
static func slope_transform(at: Vector3, normal: Vector3, yaw: float, size: Vector2) -> Transform3D:
	var n := normal.normalized()
	if n.y < 0.2:
		n = Vector3.UP
	var fwd := Vector3(-sin(yaw), 0.0, -cos(yaw)).slide(n)
	if fwd.length_squared() < 0.001:
		fwd = Vector3.FORWARD.slide(n)
	fwd = fwd.normalized()
	var right := fwd.cross(n).normalized()
	return Transform3D(Basis(right * size.x, n, -fwd * size.y), at + n * HEIGHT)


## One MultiMeshInstance3D holding all static foot patches for a tile or area (1 draw call).
## Each entry: [Transform3D, Color(earth, strength), Color(seed, rim in metres or 0 for round, earth amount, roughness)].
## The shader hides far patches one by one, because a whole tile is much wider than the distance they are seen from.
static func make_batch(entries: Array) -> MultiMeshInstance3D:
	if entries.is_empty():
		return null
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = quad_mesh()
	mm.instance_count = entries.size()
	for i in entries.size():
		var e: Array = entries[i]
		mm.set_instance_transform(i, e[0])
		mm.set_instance_color(i, e[1])
		mm.set_instance_custom_data(i, e[2])
	var node := MultiMeshInstance3D.new()
	node.name = "FootPatches"
	node.multimesh = mm
	node.material_override = paint()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	return node


## One flat patch for things that never move (SurfaceTool path used by Old City & Stunt Park).
static func patch(tool: SurfaceTool, at: Vector3, size: Vector2, yaw: float, dark: float) -> void:
	var turn := Basis(Vector3.UP, yaw)
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		tool.set_color(Color(0.16, 0.08, 0.045, dark))  # worn earth on paving
		tool.set_uv(corner)
		tool.set_normal(Vector3.UP)
		tool.add_vertex(at + turn * Vector3((corner.x - 0.5) * size.x, HEIGHT, (corner.y - 0.5) * size.y))


func _process(_delta: float) -> void:
	var eye := get_viewport().get_camera_3d()
	if eye == null:
		return
	var count := 0
	for thing: Node3D in _users.members(get_tree(), &"grounded"):
		if count == MOST:
			break
		if not thing.is_visible_in_tree() or thing.get("in_vehicle") != null:
			continue
		var at := thing.get_global_transform_interpolated()
		if at.origin.distance_squared_to(eye.global_position) > FAR * FAR:
			continue
		var ground: Plane = thing.get_meta("ground", Plane(Vector3.UP, 0.0))
		var foot = ground.intersects_ray(at.origin + Vector3.UP, Vector3.DOWN)
		if foot == null:
			continue
		var size: Vector2 = thing.get_meta("patch")
		var lift := clampf((at.origin.y - foot.y) / 2.5, 0.0, 1.0)  # fades while something is in the air
		var ahead := (-at.basis.z).slide(ground.normal).normalized()
		var across := ahead.cross(ground.normal)
		multimesh.set_instance_transform(count, Transform3D(Basis(across * size.x, ground.normal, -ahead * size.y), foot + ground.normal * HEIGHT))
		multimesh.set_instance_color(count, Color(0.03, 0.02, 0.012, 0.78 * (1.0 - lift)))
		multimesh.set_instance_custom_data(count, Color(float(thing.get_instance_id() % 97) * 0.13, 0.0, 0.0, 0.35))
		count += 1
	multimesh.visible_instance_count = count
