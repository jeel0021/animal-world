extends CanvasLayer
## Mobile-ready Sheet 09 UI: Splash, HUD, In-game Phone & Live 3D Character Creator.

signal notice(message: String, duration: float)
var external_hud := false

signal spawn_vehicle_requested(kind: String)
signal toggle_booster_requested
signal toggle_monster_requested
signal weather_requested(mood: String)
signal teleport_garage_requested
signal teleport_stunt_requested
signal enter_exit_requested
signal camera_reset_requested
signal emote_requested
signal horn_requested
signal quality_requested(level: int)
signal character_selected(cname: String, palette: String, eyes: String, antlers: bool)

const UITheme := preload("res://assets/ui_fonts/ui_theme.gd")

const PORTRAITS := {
	"Tiger": "res://assets/ui_icons/textures/Tiger.webp",
	"Tigress": "res://assets/ui_icons/textures/Tigress.webp",
	"Bear": "res://assets/ui_icons/textures/Bear.webp",
	"SheBear": "res://assets/ui_icons/textures/SheBear.webp",
	"Stag": "res://assets/ui_icons/textures/Stag.webp",
	"Doe": "res://assets/ui_icons/textures/Doe.webp",
}

var hud_root: Control
var phone_panel: PanelContainer
var creator_panel: PanelContainer
var splash_root: Control
var splash_bar: ProgressBar
var speed_label: Label
var boost_bar: ProgressBar
var status_label: Label
var enter_btn: Button
var boost_btn: Button
var horn_btn: Button
var emote_btn: Button
var jump_btn: Button
var weather_btn: Button
var toast_label: Label
var _toast_timer := 0.0

var steer_left_down := false
var steer_right_down := false
var accel_down := false
var brake_down := false
var boost_down := false
var joy_vec := Vector2.ZERO
var _in_vehicle := false
var _rocket_on := false
var _monster_on := false
var _audio_mgr: Node

# Live 3D preview inside Character Creator
var _preview_vp: SubViewport
var _preview_holder: Node3D
var _preview_char: Node3D
var _selected_char := "Tiger"
var _selected_palette := "default"
var _selected_eyes := "default"
var _selected_antlers := true
var _char_buttons: Dictionary = {}


func _ready() -> void:
	layer = 10
	if external_hud:
		hide()
		set_process(false)
		return
	UITheme.ensure_loaded()
	_build_hud()
	_build_phone()
	_build_creator()
	_build_splash()


func set_audio(mgr: Node) -> void:
	_audio_mgr = mgr


func _tap() -> void:
	if _audio_mgr != null:
		_audio_mgr.call("play_sfx", "ui_tap", -10.0)


func show_toast(msg: String, duration: float = 2.4) -> void:
	if external_hud:
		notice.emit(msg, duration)
		return
	if toast_label == null:
		return
	toast_label.text = msg
	toast_label.visible = true
	_toast_timer = duration


func hide_splash() -> void:
	if splash_root != null:
		splash_root.visible = false


func update_state(in_veh: bool, speed_kmh: float, boost_heat: float, booster_on: bool, monster_on: bool, mood: String, fps: float, dc: int, prim: int) -> void:
	_in_vehicle = in_veh
	_rocket_on = booster_on
	_monster_on = monster_on

	if speed_label != null:
		speed_label.visible = in_veh
		speed_label.text = "%d km/h" % int(round(speed_kmh))
	if boost_bar != null:
		boost_bar.visible = in_veh and booster_on
		boost_bar.value = boost_heat * 100.0
	if enter_btn != null:
		var ico: AtlasTexture = UITheme.icon("exit_vehicle" if in_veh else "enter_vehicle")
		if ico != null:
			enter_btn.icon = ico
	if boost_btn != null:
		boost_btn.visible = in_veh and booster_on
	if horn_btn != null:
		horn_btn.visible = in_veh
	if emote_btn != null:
		emote_btn.visible = not in_veh
	if jump_btn != null:
		jump_btn.visible = not in_veh
	if weather_btn != null:
		var wico: AtlasTexture = UITheme.icon(mood)
		if wico != null:
			weather_btn.icon = wico
	if status_label != null:
		status_label.text = "%.0f FPS | %d DC | %dk tris | %s" % [fps, dc, int(prim / 1000.0), mood.capitalize()]


func _process(delta: float) -> void:
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_timer <= 0.0 and toast_label != null:
			toast_label.visible = false
	if creator_panel != null and creator_panel.visible and _preview_holder != null:
		_preview_holder.rotation.y += delta * 0.75


func _make_icon_btn(icon_name: String, size_px: Vector2, tooltip: String = "", bg: Color = UITheme.TEAL_DARK) -> Button:
	var b := Button.new()
	b.custom_minimum_size = size_px
	b.tooltip_text = tooltip
	b.expand_icon = true
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_stylebox_override("normal", UITheme.make_button_style(bg, Color(0.96, 0.75, 0.20, 0.65), 18))
	b.add_theme_stylebox_override("hover", UITheme.make_button_style(UITheme.TEAL_LIGHT, UITheme.GOLD, 18))
	b.add_theme_stylebox_override("pressed", UITheme.make_button_style(UITheme.ORANGE, UITheme.CREAM, 18))
	var ico: AtlasTexture = UITheme.icon(icon_name)
	if ico != null:
		b.icon = ico
	return b


func _build_hud() -> void:
	hud_root = Control.new()
	hud_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud_root.theme = UITheme.get_theme()
	add_child(hud_root)

	# Top-left compact perf/mood pill
	var pill := PanelContainer.new()
	pill.position = Vector2(14, 12)
	pill.add_theme_stylebox_override("panel", UITheme.make_panel_style(Color(0.04, 0.16, 0.20, 0.78), UITheme.GOLD, 12, 1))
	status_label = Label.new()
	status_label.text = "60 FPS | Sunny"
	status_label.add_theme_font_size_override("font_size", 14)
	pill.add_child(status_label)
	hud_root.add_child(pill)

	# Top-center toast banner (stunt jump / attach feedback)
	toast_label = Label.new()
	toast_label.set_anchors_preset(Control.PRESET_CENTER_TOP)
	toast_label.offset_left = -220
	toast_label.offset_right = 220
	toast_label.offset_top = 18
	toast_label.offset_bottom = 56
	toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast_label.add_theme_font_size_override("font_size", 22)
	toast_label.add_theme_color_override("font_color", UITheme.GOLD)
	toast_label.add_theme_color_override("font_outline_color", Color.BLACK)
	toast_label.add_theme_constant_override("outline_size", 5)
	toast_label.visible = false
	hud_root.add_child(toast_label)

	# Top-right quick buttons: Weather, Camera Reset, Phone (all >= 56x56 touch targets)
	var top_bar := HBoxContainer.new()
	top_bar.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	top_bar.offset_left = -236
	top_bar.offset_right = -14
	top_bar.offset_top = 12
	top_bar.offset_bottom = 78
	top_bar.add_theme_constant_override("separation", 10)
	hud_root.add_child(top_bar)

	weather_btn = _make_icon_btn("sun", Vector2(64, 64), "Weather")
	weather_btn.pressed.connect(func():
		_tap()
		var order := ["sunny", "monsoon", "night"]
		var cur_idx := 0
		if status_label.text.contains("Monsoon"):
			cur_idx = 1
		elif status_label.text.contains("Night"):
			cur_idx = 2
		weather_requested.emit(order[(cur_idx + 1) % 3])
	)
	top_bar.add_child(weather_btn)

	var cam_btn := _make_icon_btn("camera_reset", Vector2(64, 64), "Reset Camera")
	cam_btn.pressed.connect(func():
		_tap()
		camera_reset_requested.emit()
	)
	top_bar.add_child(cam_btn)

	var phone_btn := _make_icon_btn("phone_open", Vector2(64, 64), "Phone", UITheme.ORANGE)
	phone_btn.pressed.connect(func():
		_tap()
		phone_panel.visible = not phone_panel.visible
		if phone_panel.visible:
			creator_panel.visible = false
	)
	top_bar.add_child(phone_btn)

	# Bottom-left steering pad (works seamlessly for both foot & vehicles)
	var left_pad := HBoxContainer.new()
	left_pad.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	left_pad.offset_left = 20
	left_pad.offset_right = 200
	left_pad.offset_top = -112
	left_pad.offset_bottom = -20
	left_pad.add_theme_constant_override("separation", 14)
	hud_root.add_child(left_pad)

	var btn_l := _make_icon_btn("steer_left", Vector2(82, 82), "Left")
	btn_l.button_down.connect(func(): steer_left_down = true)
	btn_l.button_up.connect(func(): steer_left_down = false)
	left_pad.add_child(btn_l)

	var btn_r := _make_icon_btn("steer_right", Vector2(82, 82), "Right")
	btn_r.button_down.connect(func(): steer_right_down = true)
	btn_r.button_up.connect(func(): steer_right_down = false)
	left_pad.add_child(btn_r)

	# Bottom-center speedometer & boost bar
	var center_box := VBoxContainer.new()
	center_box.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	center_box.offset_left = -90
	center_box.offset_right = 90
	center_box.offset_top = -86
	center_box.offset_bottom = -16
	center_box.alignment = BoxContainer.ALIGNMENT_END
	hud_root.add_child(center_box)

	speed_label = Label.new()
	speed_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	speed_label.add_theme_font_size_override("font_size", 24)
	speed_label.add_theme_color_override("font_color", UITheme.CREAM)
	speed_label.add_theme_color_override("font_outline_color", Color.BLACK)
	speed_label.add_theme_constant_override("outline_size", 5)
	speed_label.visible = false
	center_box.add_child(speed_label)

	boost_bar = ProgressBar.new()
	boost_bar.custom_minimum_size = Vector2(150, 14)
	boost_bar.show_percentage = false
	boost_bar.max_value = 100.0
	boost_bar.visible = false
	center_box.add_child(boost_bar)

	# Bottom-right action cluster (Enter/Exit, Emote/Horn, Jump/Boost, Brake/Accel)
	var right_grid := VBoxContainer.new()
	right_grid.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	right_grid.offset_left = -280
	right_grid.offset_right = -18
	right_grid.offset_top = -196
	right_grid.offset_bottom = -18
	right_grid.add_theme_constant_override("separation", 10)
	right_grid.alignment = BoxContainer.ALIGNMENT_END
	hud_root.add_child(right_grid)

	var row1 := HBoxContainer.new()
	row1.alignment = BoxContainer.ALIGNMENT_END
	row1.add_theme_constant_override("separation", 10)
	right_grid.add_child(row1)

	emote_btn = _make_icon_btn("emote_roar", Vector2(68, 68), "Roar Emote")
	emote_btn.pressed.connect(func():
		_tap()
		emote_requested.emit()
	)
	row1.add_child(emote_btn)

	horn_btn = _make_icon_btn("horn", Vector2(68, 68), "Horn")
	horn_btn.visible = false
	horn_btn.pressed.connect(func():
		horn_requested.emit()
	)
	row1.add_child(horn_btn)

	boost_btn = _make_icon_btn("rocket_boost", Vector2(72, 72), "Rocket Boost", UITheme.ORANGE)
	boost_btn.visible = false
	boost_btn.button_down.connect(func(): boost_down = true)
	boost_btn.button_up.connect(func(): boost_down = false)
	row1.add_child(boost_btn)

	enter_btn = _make_icon_btn("enter_vehicle", Vector2(72, 72), "Enter/Exit", Color(0.14, 0.44, 0.34, 0.94))
	enter_btn.pressed.connect(func():
		_tap()
		enter_exit_requested.emit()
	)
	row1.add_child(enter_btn)

	var row2 := HBoxContainer.new()
	row2.alignment = BoxContainer.ALIGNMENT_END
	row2.add_theme_constant_override("separation", 10)
	right_grid.add_child(row2)

	jump_btn = _make_icon_btn("jump", Vector2(78, 78), "Jump")
	jump_btn.pressed.connect(func():
		_tap()
		Input.action_press("ui_accept")
		get_tree().create_timer(0.05).timeout.connect(func(): Input.action_release("ui_accept"))
	)
	row2.add_child(jump_btn)

	var brk_btn := _make_icon_btn("brake", Vector2(78, 78), "Brake / Back")
	brk_btn.button_down.connect(func(): brake_down = true)
	brk_btn.button_up.connect(func(): brake_down = false)
	row2.add_child(brk_btn)

	var gas_btn := _make_icon_btn("accel", Vector2(88, 88), "Go / Gas", UITheme.ORANGE)
	gas_btn.button_down.connect(func(): accel_down = true)
	gas_btn.button_up.connect(func(): accel_down = false)
	row2.add_child(gas_btn)


func _build_phone() -> void:
	phone_panel = PanelContainer.new()
	phone_panel.theme = UITheme.get_theme()
	phone_panel.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	phone_panel.offset_left = -336
	phone_panel.offset_right = -18
	phone_panel.offset_top = -255
	phone_panel.offset_bottom = 255
	phone_panel.visible = false
	phone_panel.add_theme_stylebox_override("panel", UITheme.make_panel_style(UITheme.TEAL_DARK, UITheme.GOLD, 24, 3))
	add_child(phone_panel)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	phone_panel.add_child(vb)

	var header := HBoxContainer.new()
	var title := Label.new()
	title.text = "JUGAAD PHONE"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.add_theme_font_size_override("font_size", 18)
	title.add_theme_color_override("font_color", UITheme.GOLD)
	header.add_child(title)
	var close_b := _make_icon_btn("close", Vector2(48, 48), "Close", UITheme.ORANGE)
	close_b.pressed.connect(func():
		_tap()
		phone_panel.visible = false
	)
	header.add_child(close_b)
	vb.add_child(header)

	# Vehicles
	vb.add_child(_section_label("SPAWN VEHICLE"))
	var vrow := HBoxContainer.new()
	vrow.add_theme_constant_override("separation", 8)
	vrow.add_child(_phone_btn("motorcycle", "Bike", func(): spawn_vehicle_requested.emit("motorcycle")))
	vrow.add_child(_phone_btn("auto_rickshaw", "Auto", func(): spawn_vehicle_requested.emit("auto_rickshaw")))
	vb.add_child(vrow)

	# Jugaad attachments
	vb.add_child(_section_label("JUGAAD PARTS"))
	var jrow := HBoxContainer.new()
	jrow.add_theme_constant_override("separation", 8)
	jrow.add_child(_phone_btn("rocket_booster", "Rocket", func(): toggle_booster_requested.emit()))
	jrow.add_child(_phone_btn("monster_tyres", "Monster", func(): toggle_monster_requested.emit()))
	vb.add_child(jrow)

	# Weather
	vb.add_child(_section_label("WEATHER"))
	var wrow := HBoxContainer.new()
	wrow.add_theme_constant_override("separation", 6)
	wrow.add_child(_phone_btn("sun", "Sun", func(): weather_requested.emit("sunny")))
	wrow.add_child(_phone_btn("monsoon", "Rain", func(): weather_requested.emit("monsoon")))
	wrow.add_child(_phone_btn("night", "Night", func(): weather_requested.emit("night")))
	vb.add_child(wrow)

	# Teleport & Character
	vb.add_child(_section_label("WORLD & AVATAR"))
	var trow := HBoxContainer.new()
	trow.add_theme_constant_override("separation", 8)
	trow.add_child(_phone_btn("garage", "Garage", func():
		phone_panel.visible = false
		teleport_garage_requested.emit()
	))
	trow.add_child(_phone_btn("pin", "Stunt", func():
		phone_panel.visible = false
		teleport_stunt_requested.emit()
	))
	trow.add_child(_phone_btn("character", "Hero", func():
		phone_panel.visible = false
		creator_panel.visible = true
		_refresh_preview()
	))
	vb.add_child(trow)

	# Quality
	vb.add_child(_section_label("GRAPHICS PRESET"))
	var qrow := HBoxContainer.new()
	qrow.add_theme_constant_override("separation", 6)
	for pair in [["Low", 0], ["Med", 1], ["High", 2]]:
		var qb := Button.new()
		qb.text = pair[0]
		qb.custom_minimum_size = Vector2(82, 48)
		qb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var lvl: int = pair[1]
		qb.pressed.connect(func():
			_tap()
			quality_requested.emit(lvl)
		)
		qrow.add_child(qb)
	vb.add_child(qrow)


func _section_label(text: String) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", 12)
	l.add_theme_color_override("font_color", Color(0.96, 0.85, 0.56, 0.88))
	return l


func _phone_btn(icon_name: String, label_text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = label_text
	b.custom_minimum_size = Vector2(86, 54)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.expand_icon = true
	b.icon = UITheme.icon(icon_name)
	b.add_theme_font_size_override("font_size", 13)
	b.pressed.connect(func():
		_tap()
		cb.call()
	)
	return b


func _build_creator() -> void:
	creator_panel = PanelContainer.new()
	creator_panel.theme = UITheme.get_theme()
	creator_panel.set_anchors_preset(Control.PRESET_CENTER)
	creator_panel.offset_left = -430
	creator_panel.offset_right = 430
	creator_panel.offset_top = -255
	creator_panel.offset_bottom = 255
	creator_panel.visible = false
	creator_panel.add_theme_stylebox_override("panel", UITheme.make_panel_style(UITheme.TEAL_DARK, UITheme.GOLD, 22, 3))
	add_child(creator_panel)

	var hbox := HBoxContainer.new()
	hbox.add_theme_constant_override("separation", 18)
	creator_panel.add_child(hbox)

	build_turntable(hbox)

	# Right: portrait grid + customization options
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 10)
	hbox.add_child(right)

	var title_row := HBoxContainer.new()
	var t := Label.new()
	t.text = "CHOOSE CHARACTER (Equal Abilities)"
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.add_theme_font_size_override("font_size", 19)
	t.add_theme_color_override("font_color", UITheme.GOLD)
	title_row.add_child(t)
	var xbtn := _make_icon_btn("close", Vector2(48, 48), "Close", UITheme.ORANGE)
	xbtn.pressed.connect(func():
		_tap()
		creator_panel.visible = false
	)
	title_row.add_child(xbtn)
	right.add_child(title_row)

	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	right.add_child(grid)

	for cname in ["Tiger", "Tigress", "Bear", "SheBear", "Stag", "Doe"]:
		var b := Button.new()
		b.custom_minimum_size = Vector2(150, 120)
		b.text = cname
		b.icon = load(PORTRAITS[cname]) as Texture2D
		b.expand_icon = true
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		var cn: String = cname
		b.pressed.connect(func():
			_tap()
			_selected_char = cn
			_refresh_preview()
		)
		grid.add_child(b)
		_char_buttons[cname] = b

	# Palette / Eyes / Antlers toggles
	var opt_row := HBoxContainer.new()
	opt_row.add_theme_constant_override("separation", 8)
	var pal_btn := Button.new()
	pal_btn.text = "Outfit: Default / Swap"
	pal_btn.custom_minimum_size = Vector2(160, 48)
	pal_btn.pressed.connect(func():
		_tap()
		_selected_palette = "alt" if _selected_palette == "default" else "default"
		_refresh_preview()
	)
	opt_row.add_child(pal_btn)

	var eye_btn := Button.new()
	eye_btn.text = "Eyes: Amber / Jade"
	eye_btn.custom_minimum_size = Vector2(150, 48)
	eye_btn.pressed.connect(func():
		_tap()
		_selected_eyes = "jade" if _selected_eyes == "amber" else "amber"
		_refresh_preview()
	)
	opt_row.add_child(eye_btn)

	var ant_btn := Button.new()
	ant_btn.text = "Antlers"
	ant_btn.custom_minimum_size = Vector2(100, 48)
	ant_btn.pressed.connect(func():
		_tap()
		_selected_antlers = not _selected_antlers
		_refresh_preview()
	)
	opt_row.add_child(ant_btn)
	right.add_child(opt_row)

	var apply_btn := Button.new()
	apply_btn.text = "PLAY AS SELECTED HERO"
	apply_btn.custom_minimum_size = Vector2(0, 56)
	apply_btn.add_theme_stylebox_override("normal", UITheme.make_button_style(UITheme.ORANGE, UITheme.CREAM, 14))
	apply_btn.add_theme_font_size_override("font_size", 18)
	apply_btn.pressed.connect(func():
		_tap()
		character_selected.emit(_selected_char, _selected_palette, _selected_eyes, _selected_antlers)
		creator_panel.visible = false
	)
	right.add_child(apply_btn)


func _refresh_preview() -> void:
	if _preview_holder == null:
		return
	if _preview_char != null:
		_preview_holder.remove_child(_preview_char)
		_preview_char.queue_free()
		_preview_char = null
	var path := "res://assets/baked_chars/%s.tscn" % _selected_char
	var packed := load(path) as PackedScene
	if packed == null:
		return
	_preview_char = packed.instantiate() as Node3D
	_preview_holder.add_child(_preview_char)
	var PlayerScript := load("res://scripts/player_controller.gd")
	if PlayerScript != null:
		PlayerScript._apply_customization(_preview_char, _selected_char, _selected_palette, _selected_eyes, _selected_antlers)


func _build_splash() -> void:
	splash_root = Control.new()
	splash_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(splash_root)

	var bg := TextureRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.texture = load("res://assets/ui_branding/textures/splash.webp") as Texture2D
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	splash_root.add_child(bg)

	var logo := TextureRect.new()
	logo.texture = load("res://assets/ui_branding/textures/title.webp") as Texture2D
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	logo.set_anchors_preset(Control.PRESET_TOP_LEFT)
	logo.offset_left = 40
	logo.offset_top = 34
	logo.offset_right = 540
	logo.offset_bottom = 284
	splash_root.add_child(logo)

	splash_bar = ProgressBar.new()
	splash_bar.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	splash_bar.offset_left = 48
	splash_bar.offset_top = -76
	splash_bar.offset_right = 460
	splash_bar.offset_bottom = -42
	splash_bar.value = 100.0
	splash_bar.show_percentage = false
	splash_bar.add_theme_stylebox_override("background", UITheme.make_panel_style(Color(0.05, 0.18, 0.22, 0.90), UITheme.GOLD, 12, 2))
	splash_bar.add_theme_stylebox_override("fill", UITheme.make_panel_style(UITheme.ORANGE, UITheme.GOLD, 10, 0))
	splash_root.add_child(splash_bar)


func build_turntable(parent: Node) -> void:
	# Left: live 3D turntable preview
	var pvc := SubViewportContainer.new()
	if external_hud:
		pvc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		pvc.anchor_right = 0.46
	else:
		pvc.custom_minimum_size = Vector2(280, 440)
	pvc.stretch = true
	parent.add_child(pvc)

	_preview_vp = SubViewport.new()
	_preview_vp.size = Vector2i(280, 440)
	_preview_vp.own_world_3d = true
	_preview_vp.transparent_bg = false
	pvc.add_child(_preview_vp)

	var env_node := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.08, 0.28, 0.32)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.82, 0.86, 0.90)
	env.ambient_light_energy = 0.85
	env_node.environment = env
	_preview_vp.add_child(env_node)

	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-32, 38, 0)
	light.light_energy = 1.4
	_preview_vp.add_child(light)

	var cam := Camera3D.new()
	cam.fov = 42.0
	_preview_vp.add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 1.05, 3.0), Vector3(0.0, 0.95, 0.0), Vector3.UP)

	_preview_holder = Node3D.new()
	_preview_vp.add_child(_preview_holder)


func preview_hero(hero: String, palette: String, eyes: String, antlers: bool) -> void:
	_selected_char = hero
	_selected_palette = palette
	_selected_eyes = eyes
	_selected_antlers = antlers
	_refresh_preview()


func rotate_preview(angle: float) -> void:
	_preview_holder.rotation.y = angle
