extends Node
## Lets the player's body react to the world: water soaks it, sun dries it, dirt roads leave dust and water washes it off.
## Only bodies in the shared material change, see doc/shared_material.md. Rain itself comes from the global wetness.

const SOAKING := 1.5  ## seconds in the water until everything is wet
const DRYING := 45.0  ## seconds from soaked to dry
const DUSTY := {"soil": 50.0, "sand": 60.0, "grass": 140.0}  ## seconds of walking until the legs are full of dust
const PAUSE := 0.2

var body: CharacterBody3D
var soaked := 0.0
var dust := 0.0
var _paint: ShaderMaterial
var _wait := 0.0


func bind_body(actor: CharacterBody3D) -> void:
	body = actor
	_paint = null
	var mesh := body.char_instance.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var paint := mesh.get_surface_override_material(0) as ShaderMaterial
	if paint != null and paint.shader.resource_path == "res://assets/shared/Shared.gdshader":
		_paint = paint
	set_physics_process(_paint != null)
	_show()


func _physics_process(delta: float) -> void:
	_wait += delta
	if _wait < PAUSE:
		return
	var time := _wait
	_wait = 0.0
	var was := Vector2(soaked, dust)
	var deep: float = 1.0 if body.swim.active else body.swim.wade
	if deep > 0.04 and body.in_vehicle == null:
		soaked = maxf(soaked, minf(deep, soaked + time / SOAKING))
		dust = maxf(0.0, dust - time * 0.5)
	else:
		soaked = maxf(0.0, soaked - time / DRYING)
		var ground: String = body.audio_mgr.places.floor_at(body.global_position) if body.is_on_floor() and body._walk.length() > 0.8 else ""
		if DUSTY.has(ground) and soaked < 0.2:
			dust = minf(1.0, dust + time / DUSTY[ground] * body._walk.length() / 4.0)
	if was != Vector2(soaked, dust):
		_show()


func _show() -> void:
	if _paint != null:
		_paint.set_shader_parameter("soaked", soaked)
		_paint.set_shader_parameter("dust", dust)
