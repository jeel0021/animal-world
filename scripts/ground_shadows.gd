extends MultiMeshInstance3D
## A soft dark patch where something stands on the ground, at every quality level. Without it things seem to float.
## People, vehicles and loose things share this one mesh. The city lays its own patches with patch().

const HEIGHT := 0.008  ## above the ground, so the two surfaces do not flicker
const MOST := 64
const FAR := 45.0

var _users := preload("res://scripts/road_users.gd").new()
static var _paint: StandardMaterial3D


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material_override = paint()
	custom_aabb = AABB(Vector3.ONE * -4000.0, Vector3.ONE * 8000.0)  # the whole island, whoever is near moves with the player
	var quad := PlaneMesh.new()
	quad.size = Vector2.ONE
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = quad
	multimesh.instance_count = MOST
	multimesh.visible_instance_count = 0


static func paint() -> StandardMaterial3D:
	if _paint == null:
		var disc := Image.create(64, 64, false, Image.FORMAT_RGBA8)
		for x in 64:
			for y in 64:
				disc.set_pixel(x, y, Color(1.0, 1.0, 1.0, smoothstep(1.0, 0.25, Vector2(x - 31.5, y - 31.5).length() / 31.5)))
		_paint = StandardMaterial3D.new()
		_paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_paint.vertex_color_use_as_albedo = true
		_paint.albedo_texture = ImageTexture.create_from_image(disc)
	return _paint


## One flat patch for things that never move.
static func patch(tool: SurfaceTool, at: Vector3, size: Vector2, yaw: float, dark: float) -> void:
	var turn := Basis(Vector3.UP, yaw)
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		tool.set_color(Color(0.0, 0.0, 0.0, dark))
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
		multimesh.set_instance_color(count, Color(0.0, 0.0, 0.0, 0.78 * (1.0 - lift)))
		count += 1
	multimesh.visible_instance_count = count
