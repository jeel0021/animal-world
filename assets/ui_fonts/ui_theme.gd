extends RefCounted
## Reusable UI theme & Sheet 09 icon atlas loader (cream, petrol teal, orange, gold).

const CREAM := Color(0.97, 0.94, 0.86, 1.0)
const TEAL_DARK := Color(0.06, 0.23, 0.27, 0.93)
const TEAL_MID := Color(0.10, 0.36, 0.40, 0.95)
const TEAL_LIGHT := Color(0.16, 0.50, 0.52, 1.0)
const ORANGE := Color(0.94, 0.45, 0.11, 1.0)
const GOLD := Color(0.96, 0.75, 0.20, 1.0)
const INK_DARK := Color(0.09, 0.14, 0.16, 1.0)

const ATLAS_TEX_PATH := "res://assets/ui_icons/textures/atlas.webp"
const ATLAS_JSON_PATH := "res://assets/ui_icons/atlas.json"

static var _atlas_tex: Texture2D
static var _atlas_rects: Dictionary = {}
static var _theme: Theme


static func ensure_loaded() -> void:
	if _atlas_tex != null:
		return
	_atlas_tex = load(ATLAS_TEX_PATH) as Texture2D
	if FileAccess.file_exists(ATLAS_JSON_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(ATLAS_JSON_PATH))
		if typeof(parsed) == TYPE_DICTIONARY and parsed.has("sprites"):
			_atlas_rects = parsed["sprites"]


static func icon(name: String) -> AtlasTexture:
	ensure_loaded()
	if _atlas_tex == null or not _atlas_rects.has(name):
		return null
	var r: Dictionary = _atlas_rects[name]
	var tex := AtlasTexture.new()
	tex.atlas = _atlas_tex
	tex.region = Rect2(float(r["x"]), float(r["y"]), float(r["w"]), float(r["h"]))
	return tex


static func make_panel_style(bg: Color = TEAL_DARK, border: Color = GOLD, radius: int = 16, border_w: int = 2) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(border_w)
	s.set_corner_radius_all(radius)
	s.content_margin_left = 10
	s.content_margin_right = 10
	s.content_margin_top = 8
	s.content_margin_bottom = 8
	return s


static func make_button_style(bg: Color, border: Color, radius: int = 14) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(2)
	s.set_corner_radius_all(radius)
	s.content_margin_left = 8
	s.content_margin_right = 8
	s.content_margin_top = 6
	s.content_margin_bottom = 6
	return s


static func get_theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font_size = 16
	t.set_stylebox("panel", "PanelContainer", make_panel_style())
	t.set_stylebox("normal", "Button", make_button_style(TEAL_MID, Color(0.96, 0.75, 0.20, 0.55)))
	t.set_stylebox("hover", "Button", make_button_style(TEAL_LIGHT, GOLD))
	t.set_stylebox("pressed", "Button", make_button_style(ORANGE, CREAM))
	t.set_color("font_color", "Button", CREAM)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", Color.WHITE)
	t.set_color("font_color", "Label", CREAM)
	_theme = t
	return _theme
