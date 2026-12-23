extends Node3D
## Plain ground for testing heroes, vehicles and reactions until the island map is built.

const SPAWN := Vector3(0.0, 0.1, 6.0)
const PRACTICE := Vector3(-14.0, 0.1, 16.0)
const STUNT := Vector3(40.0, 0.1, 40.0)

var lamps: Array[OmniLight3D] = []


func _ready() -> void:
	name = "TestGround"
	var checker := Image.create(2, 2, true, Image.FORMAT_RGB8)
	for y in 2:
		for x in 2:
			checker.set_pixel(x, y, Color(0.47, 0.49, 0.47) if (x + y) % 2 == 0 else Color(0.41, 0.43, 0.42))
	checker.generate_mipmaps()
	var ground := _material(Color.WHITE)
	ground.albedo_texture = ImageTexture.create_from_image(checker)
	ground.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	ground.uv1_triplanar = true
	ground.uv1_world_triplanar = true
	ground.uv1_scale = Vector3.ONE * 0.5
	_box(Vector3(0.0, -0.5, 0.0), Vector3(300.0, 1.0, 300.0), ground)

	var concrete := _material(Color(0.68, 0.63, 0.55))
	for i in 5:
		_box(Vector3(-10.0, 0.09 + i * 0.18, -4.0 - i * 0.4), Vector3(4.0, 0.18 + i * 0.36, 0.4), concrete)
	_box(Vector3(-10.0, 0.45, -8.0), Vector3(4.0, 0.9, 4.0), concrete)
	_box(Vector3(12.0, 1.25, -8.0), Vector3(8.0, 2.5, 0.4), concrete)
	# 15 degree launch ramp heading north from the stunt spawn.
	_box(Vector3(40.0, 1.0, 10.0), Vector3(6.0, 0.4, 12.0), concrete, deg_to_rad(15.0))

	for i in 5:
		_crate(Vector3(38.0 + i, 0.46, -22.0))
	for spot in [Vector3(-6, 0, 2), Vector3(6, 0, 2), Vector3(-6, 0, 18), Vector3(6, 0, 18), Vector3(34, 0, 30)]:
		_lamp(spot)


func _material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.9
	# Same options as the heroes, so both use one shader and loading is shorter.
	material.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	material.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	return material


func _box(at: Vector3, size: Vector3, material: Material, pitch: float = 0.0) -> void:
	var body := StaticBody3D.new()
	body.position = at
	body.rotation.x = pitch
	_add_box(body, size, material)
	add_child(body)


func _add_box(body: Node3D, size: Vector3, material: Material) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = material
	var visual := MeshInstance3D.new()
	visual.mesh = mesh
	body.add_child(visual)
	var shape := BoxShape3D.new()
	shape.size = size
	var collider := CollisionShape3D.new()
	collider.shape = shape
	body.add_child(collider)


func _crate(at: Vector3) -> void:
	var body := RigidBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 1 | 4 | 8
	body.mass = 8.0
	body.position = at
	_add_box(body, Vector3.ONE * 0.9, _material(Color(0.55, 0.36, 0.18)))
	add_child(body)


func _lamp(at: Vector3) -> void:
	_box(at + Vector3.UP * 2.5, Vector3(0.14, 5.0, 0.14), _material(Color(0.18, 0.2, 0.21)))
	var light := OmniLight3D.new()
	light.position = at + Vector3.UP * 5.1
	light.light_color = Color(1.0, 0.80, 0.44)
	light.light_energy = 1.6
	light.omni_range = 16.0
	light.visible = false
	add_child(light)
	lamps.append(light)
