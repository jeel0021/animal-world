extends Node
## Only the engine thread consumes commands and changes scene state.

var world: Node
var ui: CanvasLayer
var host: Object
var screen := "splash"
var studio: CanvasLayer
var elapsed := 0.0
var last_controls := 0


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	process_physics_priority = -100
	world = get_parent()
	ui = world.ui
	host = Engine.get_singleton("JungleCityHost")
	ui.notice.connect(func(message: String, duration: float):
		host.call("publish", "notice", JSON.stringify({"message": message, "duration": duration}))
	)
	_publish()


func _screen(next: String) -> void:
	if next not in ["play", "phone", "creator", "pause"]:
		return
	screen = next
	host.call("clearControls")
	_apply(0)
	get_tree().paused = screen != "play"
	world.pacing.set_playing(screen == "play")
	if screen == "creator":
		if studio == null:
			studio = CanvasLayer.new()
			add_child(studio)
			ui.build_turntable(studio)
		var p: Node = world.player
		ui.preview_hero(p.current_char, p.current_palette, p.current_eyes, p.show_antlers)
		ui.rotate_preview(0.0)
	elif studio != null:
		studio.queue_free()
		studio = null


func _command(cmd: Dictionary) -> void:
	var value: Variant = cmd.get("value")
	match cmd.get("action"):
		"screen": _screen(str(value))
		"spawn":
			if value in ["motorcycle", "auto_rickshaw"]:
				ui.spawn_vehicle_requested.emit(value)
		"rocket": ui.toggle_booster_requested.emit()
		"monster": ui.toggle_monster_requested.emit()
		"weather":
			if value in ["sunny", "monsoon", "night"]:
				ui.weather_requested.emit(value)
		"garage": ui.teleport_garage_requested.emit()
		"stunt": ui.teleport_stunt_requested.emit()
		"quality":
			if value in [0, 1, 2]:
				ui.quality_requested.emit(int(value))
		"enter":
			_apply(0)
			host.call("clearControls")
			ui.enter_exit_requested.emit()
		"jump": world.player.trigger_jump()
		"roar": ui.emote_requested.emit()
		"horn": ui.horn_requested.emit()
		"reset": ui.camera_reset_requested.emit()
		"turn":
			if studio != null and value is float:
				ui.rotate_preview(value)
			return
		"preview", "apply":
			if studio == null or not value is Dictionary:
				return
			if value.get("hero") not in ui.PORTRAITS or value.get("palette") not in ["default", "alt"]:
				return
			if value.get("eyes") not in ["default", "amber", "jade"] or not value.get("antlers") is bool:
				return
			if cmd.action == "apply":
				ui.character_selected.emit(value.hero, value.palette, value.eyes, value.antlers)
				_screen("play")
			else:
				ui.preview_hero(value.hero, value.palette, value.eyes, value.antlers)
		_: return
	world.audio_mgr.play_sfx("ui_tap", -10.0)
	_publish()


func _axis(bits: int) -> float:
	return float(((bits & 1023) ^ 512) - 512) / 511.0


func _apply(bits: int) -> void:
	var vehicle: Node = world.active_vehicle
	if vehicle != null:
		vehicle.steer_input = _axis(bits)
		vehicle.throttle_input = _axis(bits >> 10)
		vehicle.brake_input = bool(bits & (1 << 40))
		vehicle.boost_held = bool(bits & (1 << 41))
	else:
		world.player.move_input = Vector2(_axis(bits >> 20), _axis(bits >> 30))
	if bits != last_controls:
		last_controls = bits
		host.call("publish", "input", str(bits))


func _physics_process(_delta: float) -> void:
	if screen == "play":
		_apply(host.call("readControls"))


func _process(delta: float) -> void:
	if screen == "splash" and world._splash_done:
		_screen("play")
		_publish()
	if screen != "splash":
		for i in 32:
			var raw: String = host.call("pollCommand")
			if raw.is_empty():
				break
			var cmd: Variant = JSON.parse_string(raw)
			if cmd is Dictionary:
				_command(cmd)
	elapsed += delta
	if elapsed >= 0.125:
		elapsed = fmod(elapsed, 0.125)
		_publish()


func _publish() -> void:
	var p: Node = world.player
	var driving: bool = world.active_vehicle != null
	var v: Node = world.active_vehicle if driving else world._nearest_vehicle(12.0)
	var state := {
		"screen": screen, "driving": driving,
		"rocket": v != null and v.rocket_enabled, "monster": v != null and v.monster_enabled,
		"speed": roundi(v.get_speed_kmh()) if driving else 0, "heat": v.boost_heat if driving else 0,
		"weather": world.weather_mgr.current_mood, "quality": world.weather_mgr.current_quality,
		"fps": Engine.get_frames_per_second(), "hero": p.current_char,
		"palette": p.current_palette, "eyes": p.current_eyes, "antlers": p.show_antlers,
	}
	host.call("publish", "state", JSON.stringify(state))
