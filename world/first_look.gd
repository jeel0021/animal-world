extends Node3D
## The phone prepares a material the first time it is on screen. That took up to two seconds and froze the game: the first
## rain, the first dust, the first palm. So the loading picture hides one tiny piece of every kind of material, alone and in
## a group, because both are prepared separately. The pieces keep their materials, or the engine would forget them again.
## A new shader or a new kind of StandardMaterial3D belongs in this list. `app_test.py freeze` finds what is missing.

## ALONE: drawn as a single mesh. GROUP: drawn as a MultiMesh or as particles. Only what the game really uses, each one costs loading time.
const ALONE := 1
const GROUP := 2
const SHADERS := {
	"res://assets/island/Terrain.gdshader": ALONE, "res://assets/island/Road.gdshader": ALONE, "res://assets/island/Lane.gdshader": ALONE,
	"res://assets/island/Water.gdshader": ALONE, "res://assets/island/Rock.gdshader": ALONE | GROUP, "res://assets/island/Tree.gdshader": ALONE | GROUP, "res://assets/island/FarTree.gdshader": GROUP,
	"res://assets/island/FarHouse.gdshader": ALONE, "res://assets/small_life/SmallLife.gdshader": GROUP, "res://assets/skins/Skin.gdshader": ALONE,
	"res://assets/shared/Shared.gdshader": ALONE, "res://assets/shared/Houses.gdshader": ALONE | GROUP,
	"res://assets/shared/Fade.gdshader": ALONE | GROUP, "res://assets/shared/Fade_holes.gdshader": ALONE | GROUP,
	"res://world/foot_patch.gdshader": GROUP, "res://world/street_lights.gdshader": GROUP, "res://world/signals.gdshader": ALONE | GROUP,
	"res://world/goal.gdshader": ALONE, "res://assets/island/Grass.gdshader": GROUP, "res://scripts/driver_glass.gdshader": ALONE, "res://scripts/driver_windows.gdshader": ALONE,
}
const SIZE := 0.002
var _paints: Array[Material] = []
var _shown := -1
var _since := 0


func _init() -> void:
	name = "FirstLook"
	position = Vector3(0.0, 0.0, -1.0)
	for path: String in SHADERS:
		var paint := ShaderMaterial.new()
		paint.shader = load(path)
		_show(paint, SHADERS[path])
	_show(_painted(), ALONE | GROUP)
	var leaves := _painted()  # with holes
	leaves.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	leaves.cull_mode = BaseMaterial3D.CULL_DISABLED
	_show(leaves, ALONE | GROUP)
	var lamp := _painted()  # paint that also gives light
	lamp.emission_enabled = true
	_show(lamp, ALONE | GROUP)
	_show(load("res://assets/glass/Glass.tres"), ALONE)
	_show(_flat(), ALONE)  # wires
	var bulb := _flat()  # lamps and sparks of cars
	bulb.emission_enabled = true
	_show(bulb, ALONE | GROUP)
	var drop := _flat()  # rain, dust, smoke
	drop.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_show(drop, ALONE | GROUP)


static func _painted() -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	paint.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
	return paint


static func _flat() -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return paint


func _show(paint: Material, how: int) -> void:
	_paints.append(paint)
	if how & ALONE:
		var alone := MeshInstance3D.new()
		alone.mesh = _bit()
		_add(alone, paint)
	if how & GROUP:
		var group := MultiMeshInstance3D.new()
		group.multimesh = MultiMesh.new()
		group.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		group.multimesh.use_colors = true
		group.multimesh.use_custom_data = true
		group.multimesh.mesh = _bit()
		group.multimesh.instance_count = 1
		group.multimesh.set_instance_transform(0, Transform3D.IDENTITY)
		_add(group, paint)


static func _bit() -> QuadMesh:
	var bit := QuadMesh.new()
	bit.size = Vector2.ONE * SIZE
	return bit


func _add(part: GeometryInstance3D, paint: Material) -> void:
	part.material_override = paint
	part.extra_cull_margin = 16384.0  # some shaders move their points far away
	part.ignore_occlusion_culling = true
	part.visible = false
	add_child(part)


func count() -> int:
	return get_child_count()


func show_one(i: int) -> void:
	var now := Time.get_ticks_msec()
	if _shown >= 0:
		var paint := (get_child(_shown) as GeometryInstance3D).material_override
		print("JC first look %d ms: %s %s" % [now - _since, get_child(_shown).get_class(), paint.shader.resource_path.get_file() if paint is ShaderMaterial else str(_paints.find(paint))])
	_since = now
	_shown = i
	for part: Node3D in get_children():
		part.visible = part.get_index() == i


## Shadows need their own preparation, so a new quality looks at everything again while the menu is open.
func again() -> void:
	for part: Node3D in get_children():
		part.visible = true
	for frame in 3:
		await get_tree().process_frame
		if not is_inside_tree():
			return
	show_one(-1)
