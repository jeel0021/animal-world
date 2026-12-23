extends Node
## Only the engine thread consumes commands and changes scene state.

var world: Node
var commands: Node
var host: Object
var screen := "splash"
var studio: CanvasLayer
var elapsed := 0.0
var last_controls := 0


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	process_physics_priority = -100
	world = get_parent()
	commands = world.commands
	host = Engine.get_singleton("JungleCityHost")
	commands.notice.connect(func(message: String, duration: float):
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
			commands.build_turntable(studio)
		commands.preview_hero(world.player.current_char)
		commands.rotate_preview(0.0)
	elif studio != null:
		studio.queue_free()
		studio = null


func _command(cmd: Dictionary) -> void:
	var value: Variant = cmd.get("value")
	match cmd.get("action"):
		"screen": _screen(str(value))
		"spawn":
			if world.Vehicles.VEHICLES.has(value):
				commands.spawn_vehicle_requested.emit(value)
		"rocket": commands.toggle_booster_requested.emit()
		"monster": commands.toggle_monster_requested.emit()
		"weather":
			if value in ["sunny", "monsoon", "night"]:
				commands.weather_requested.emit(value)
		"garage": commands.teleport_garage_requested.emit()
		"stunt": commands.teleport_stunt_requested.emit()
		"quality":
			if value is float and int(value) in [0, 1, 2]:  # JSON numbers are always float
				commands.quality_requested.emit(int(value))
		"enter":
			_apply(0)
			host.call("clearControls")
			commands.enter_exit_requested.emit()
		"attack": commands.attack_requested.emit()
		"dodge": commands.dodge_requested.emit()
		"wave": commands.wave_requested.emit()
		"practice": commands.practice_requested.emit()
		"jump": world.player.trigger_jump()
		"roar": commands.emote_requested.emit()
		"horn": commands.horn_requested.emit()
		"reset": commands.camera_reset_requested.emit()
		"turn":
			if studio != null and value is float:
				commands.rotate_preview(value)
			return
		"preview", "apply":
			if studio == null or not value is Dictionary:
				return
			if not commands.Heroes.playable(str(value.get("hero"))):
				return
			if cmd.action == "apply":
				commands.character_selected.emit(value.hero)
				_screen("play")
			else:
				commands.preview_hero(value.hero)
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
		world.player.guard_held = bool(bits & (1 << 40))
		world.player.sprint_held = bool(bits & (1 << 41))
	if bits != last_controls:
		last_controls = bits
		host.call("publish", "input", str(bits))


## Finger travel since the last call: two signed 16-bit counts of 1/16 dp.
func _look() -> void:
	var bits: int = host.call("takeLook")
	if bits != 0:
		world.cam_rig.look(Vector2(((bits & 65535) ^ 32768) - 32768, ((bits >> 16) ^ 32768) - 32768) / 16.0)


func _physics_process(_delta: float) -> void:
	if screen == "play":
		_apply(host.call("readControls"))


func _process(delta: float) -> void:
	if screen == "play":
		_look()
	if screen == "splash" and world.loading == 1.0:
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
		"foe": not driving and world.foe_near(), "grit": snappedf(maxf(0.0, p.reactions.grit) / p.Reactions.GRIT, 0.05),
		"place": world.Ground.place(p.global_position), "rival": world.rival(),
		"others": world.bystanders.map(func(person): return person._current_anim),
		"near": not driving and world._nearest_vehicle(world.ENTER_REACH) != null,
		"rocket": v != null and v.upgrades.rocket, "monster": v != null and v.upgrades.monster,
		"speed": roundi(v.get_speed_kmh()) if driving else 0, "heat": v.upgrades.heat if driving else 0, "gap": snappedf(v.wheel_gap() * 100.0, 0.1) if driving else 0.0, "miss": snappedf(p.contact.miss * 100.0, 0.1) if driving else 0.0, "backward": driving and v._speed < -0.3,
		"weather": world.weather_mgr.current_mood, "quality": world.weather_mgr.current_quality,
		"fps": Engine.get_frames_per_second(), "hero": p.current_char, "loading": world.loading,
		"clip": p._current_anim, "yaw": roundi(rad_to_deg(world.cam_rig.yaw)), "arm": snappedf(world.cam_rig.arm, 0.1),
		"patrol": [roundi(world.patrol.vehicle.position.x), roundi(world.patrol.vehicle.position.z)] if world.patrol != null else null, "objects": int(Performance.get_monitor(Performance.OBJECT_COUNT)),
	}
	host.call("publish", "state", JSON.stringify(state))
