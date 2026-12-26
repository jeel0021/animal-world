extends RefCounted
## Colour costumes. A look is written "Tiger" or "Tiger:royal": the model, then its costume from assets/skins/skins.json.
## A new costume for an event needs only a new entry in that file. See doc/skins.md.

const BOOK := "res://assets/skins/skins.json"
const MASKS := "res://assets/skins/masks.json"
const PARTS := ["main", "second", "trim", "fur"]
const EVERYONE := "*"  ## costumes under this name fit every model that has a mask

static var _book := {}
static var _masks := {}


static func model_of(look: String) -> String:
	return look.get_slice(":", 0)


static func skin_of(look: String) -> String:
	return look.get_slice(":", 1) if ":" in look else ""


static func _read() -> void:
	if _book.is_empty():
		_book = JSON.parse_string(FileAccess.get_file_as_string(BOOK))
		_masks = JSON.parse_string(FileAccess.get_file_as_string(MASKS))


static func of(model: String) -> Array:
	_read()
	return _book.get(model, []) + _book[EVERYONE] if _masks.has(model) else []


static func find(model: String, id: String) -> Dictionary:
	for skin: Dictionary in of(model):
		if skin.id == id:
			return skin
	return {}


## An event costume can be picked between its two dates. Whoever wore it then keeps it.
static func open(look: String, kept: Array, today := Time.get_date_string_from_system()) -> bool:
	var skin := find(model_of(look), skin_of(look))
	return not skin.is_empty() and (look in kept or (today >= str(skin.get("from", "")) and today <= str(skin.get("until", "9999"))))


## What the app shows under the hero: for each model a list of costumes that are open now.
static func menu(kept: Array) -> Dictionary:
	_read()
	var all := {}
	for model: String in _masks:
		all[model] = [{"id": "", "title": "First colours", "colours": [_first(model, "main"), _first(model, "second")]}]
		for skin: Dictionary in of(model):
			if open(model + ":" + skin.id, kept):
				all[model].append({"id": skin.id, "title": skin.title, "event": skin.has("until"),
					"colours": [skin.get("fur", skin.get("main", _first(model, "main"))), skin.get("main" if skin.has("fur") else "second", _first(model, "second"))]})
	return all


static func _first(model: String, part: String) -> String:
	var c: Array = _masks[model][part]
	return "#" + Color(c[0], c[1], c[2]).linear_to_srgb().to_html(false)


## The model's own paint with the colours of this costume, or the paint itself when there is no such costume.
static func dress(model: String, id: String, paint: StandardMaterial3D) -> Material:
	var skin := find(model, id)
	if skin.is_empty():
		return paint
	var look := ShaderMaterial.new()
	if skin.get("shared", false):  # small sheet, shared grain, reacts to water and dust
		look.shader = load("res://assets/shared/Shared.gdshader")
		look.set_shader_parameter("paint", load("res://assets/shared/%s.webp" % model))
		look.set_shader_parameter("mask", load("res://assets/shared/%s_MASK.webp" % model))
		look.set_shader_parameter("grain", load("res://assets/shared/Grain.webp"))
	else:
		look.shader = load("res://assets/skins/Skin.gdshader")
		look.set_shader_parameter("paint", paint.albedo_texture)
		look.set_shader_parameter("rma", paint.roughness_texture)
		look.set_shader_parameter("mask", load("res://assets/skins/%s_MASK.webp" % model))
	var tint := PackedVector4Array()
	var old := PackedVector2Array()
	for part: String in PARTS:
		var c: Array = _masks[model][part]
		var was := Color(c[0], c[1], c[2]).get_luminance()
		var fresh := Color(str(skin.get(part, "#000000"))).srgb_to_linear()
		fresh *= minf(1.0, 0.6 / maxf(fresh.get_luminance(), 0.01))  # whiter cloth loses its folds in the sun
		tint.append(Vector4(fresh.r, fresh.g, fresh.b, 1.0 if skin.has(part) else 0.0))
		# Dark cloth hides strong folds that would look like dirt on a light colour.
		old.append(Vector2(was, clampf(1.0 - 0.16 * log(maxf(fresh.get_luminance() / was, 1.0)), 0.45, 1.0)))
	look.set_shader_parameter("tint", tint)
	look.set_shader_parameter("old", old)
	if skin.has("print"):
		look.set_shader_parameter("print_tile", load("res://assets/skins/patterns/%s.webp" % skin.print))
		look.set_shader_parameter("print_colour", Color(str(skin.print_colour)))
		look.set_shader_parameter("print_size", float(skin.get("print_size", 10.0)))
		var on: String = skin.get("print_on", "main")
		look.set_shader_parameter("print_on", Vector2(float(on != "second"), float(on != "main")))
	look.set_shader_parameter("shine", float(skin.get("shine", 0.0)))
	look.set_shader_parameter("glow", float(skin.get("glow", 0.0)))
	return look
