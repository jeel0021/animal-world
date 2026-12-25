extends Node
## Only the engine thread consumes commands and changes scene state.

var world: Node
var commands: Node
var host: Object
var screen := "splash"
var studio: CanvasLayer
var elapsed := 0.0
var last_controls := 0
var publishes := 0
var _previous := {}
var _patch := {}
var eye: Camera3D  ## only in a test
var seen := ""
var probe: RefCounted


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	process_physics_priority = -100
	world = get_parent()
	commands = world.commands
	host = Engine.get_singleton("JungleCityHost")
	commands.notice.connect(func(message: String, duration: float):
		host.call("publish", "notice", JSON.stringify({"message": message, "duration": duration}))
	)
	host.call("graphics", RenderingServer.get_video_adapter_name())
	_publish()


func _screen(next: String) -> void:
	if next not in ["play", "phone", "map", "creator", "pause"]:
		return
	screen = next
	world.missions.dirty = true
	host.call("clearControls")
	_apply(0)
	get_tree().paused = screen != "play"
	world.pacing.set_playing(screen == "play")
	if screen == "creator":
		if studio == null:
			studio = CanvasLayer.new()
			add_child(studio)
			commands.build_turntable(studio)
		host.call("publish", "skins", JSON.stringify(commands.Heroes.Skins.menu(world.save_mgr.get_value("skins", []))))
		var p: Node = world.player
		commands.preview_hero(p.current_char if p.skin == "" else p.current_char + ":" + p.skin)
		commands.rotate_preview(0.0)
		world.pacing.set_close_look(true)
	elif studio != null:
		commands.close_turntable()
		studio.queue_free()
		studio = null
		world.pacing.set_close_look(false)


func _command(cmd: Dictionary) -> void:
	var value: Variant = cmd.get("value")
	if host.call("probeEnabled"):   # a test can see afterwards what was really pressed
		print("JC command ", cmd.get("action"), " ", value, " on ", screen)
	match cmd.get("action"):
		"screen": _screen(str(value))
		"shop":
			if screen == "play" and world.crowd.shops.use(world, str(value)):
				_screen("creator")
		"mission":
			_screen("play")
			world.missions.select(str(value))
		"mission_end": world.missions.end()
		"spawn":
			if world.Vehicles.VEHICLES.has(value):
				commands.spawn_vehicle_requested.emit(value)
		"rocket": commands.toggle_booster_requested.emit()
		"monster": commands.toggle_monster_requested.emit()
		"weather":
			if value in ["sunny", "monsoon", "night"]:
				commands.weather_requested.emit(value)
		"go":
			if value is float and int(value) in range(world.Island.places.size()):
				world.go(int(value))
				_screen("play")
		"garage": commands.teleport_garage_requested.emit()
		"stunt": commands.teleport_stunt_requested.emit()
		"quality":
			if value is float and int(value) in [0, 1, 2]:  # JSON numbers are always float
				commands.quality_requested.emit(int(value))
		"music":
			if value is bool:
				commands.music_requested.emit(value)
		"sound":
			if value is bool:
				commands.sound_requested.emit(value)
		"enter":
			_apply(0)
			host.call("clearControls")
			commands.enter_exit_requested.emit()
		"attack":
			commands.attack_requested.emit()
			return
		"dodge":
			commands.dodge_requested.emit()
			return
		"wave": commands.wave_requested.emit()
		"practice": commands.practice_requested.emit()
		"jump":
			world.player.trigger_jump()
			return
		"roar":
			commands.emote_requested.emit()
			return
		"horn": commands.horn_requested.emit()
		"view": commands.camera_view_requested.emit()
		"less":
			world.island.keep_less()
			return
		"turn":
			if studio != null and value is float:
				commands.rotate_preview(value)
			return
		"preview", "apply":
			if studio == null or not value is Dictionary:
				return
			var look := str(value.get("hero"))
			var skins: Script = commands.Heroes.Skins
			if not commands.Heroes.playable(skins.model_of(look)) or (":" in look and not skins.open(look, world.save_mgr.get_value("skins", []))):
				return
			if cmd.action == "apply":
				commands.character_selected.emit(look)
				_screen("play")
			else:
				commands.preview_hero(look)
		_: return
	world.audio_mgr.play("tap")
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
		world.player.jump_held = bool(bits & (1 << 42))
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
		_take_commands()  # before the bodies move, so a press counts in this very step


func _process(delta: float) -> void:
	if screen == "play":
		_look()
	if screen == "splash" and world.loading == 1.0:
		_screen("play")
		_publish()
	if screen != "splash":
		_take_commands()
	elapsed += delta
	if elapsed >= 0.125:
		elapsed = fmod(elapsed, 0.125)
		_test_view()
		_publish()


func _take_commands() -> void:
	for i in 32:
		var raw: String = host.call("pollCommand")
		if raw.is_empty():
			return
		var cmd: Variant = JSON.parse_string(raw)
		if cmd is Dictionary:
			_command(cmd)


func _place(at: Vector3) -> String:
	var here: String = world.Ground.place(at)
	return here if here != "" else world.Island.place(at)


## A test may look at the island from a fixed place.
func _test_view() -> void:
	var text: String = host.call("view")
	if text == seen:
		return
	seen = text
	if eye != null:
		eye.queue_free()
		eye = null
		world.cam_rig.camera.make_current()
	if text.begins_with("test:"):
		if host.call("probeEnabled"):
			if probe == null:
				probe = preload("res://host/app_probe.gd").new()
			probe.visit(world, text)
		return
	if text.is_empty():
		return
	var n := text.split_floats(" ")
	eye = Camera3D.new()
	world.add_child(eye)
	eye.far = 6000.0
	eye.fov = 50.0
	eye.look_at_from_position(Vector3(n[0], n[1], n[2]), Vector3(n[3], n[4], n[5]))
	eye.make_current()
	world.player.global_position = Vector3(n[3], 300.0, n[5])
	world.player.set_physics_process(false)


## What a bird in the air has to know: height over the ground, airspeed and how fresh its wings are.
func _air(p: Node) -> Dictionary:
	var at: Vector3 = p.global_position
	return {"height": maxi(0, roundi(at.y - world.Island.height(at.x, at.z))), "speed": roundi(p.velocity.length() * 3.6),
		"strength": snappedf(p.flight.strength, 0.05), "folded": p.flight.folded}


func _publish() -> void:
	var p: Node = world.player
	var driving: bool = world.active_vehicle != null
	var v: Node = world.active_vehicle if driving else world._nearest_vehicle(12.0)
	if world.missions.dirty:
		host.call("publish", "jobs", JSON.stringify(world.missions.menu))
		world.missions.dirty = false
	var state := {
		"mission": world.missions.state(), "shop": world.crowd.shops.action(world),
		"police": world.police.level,
		"screen": screen, "driving": driving,
		"foe": not driving and world.foe_near(), "grit": snappedf(maxf(0.0, p.reactions.grit) / p.reactions.tough, 0.05),
		"place": _place(p.global_position), "at": [roundi(p.global_position.x), roundi(p.global_position.y), roundi(p.global_position.z)], "rival": world.rival(),
		"others": world.bystanders.map(func(person): return person._current_anim),
		"near": not driving and world._nearest_vehicle(world.ENTER_REACH) != null,
		"rocket": v != null and v.upgrades.rocket, "monster": v != null and v.upgrades.monster,
		"speed": roundi(v.get_speed_kmh()) if driving else 0, "heat": v.upgrades.heat if driving else 0, "gap": snappedf(v.wheel_gap() * 100.0, 0.1) if driving else 0.0, "miss": snappedf(p.contact.miss * 100.0, 0.1) if driving else 0.0, "backward": driving and v._speed < -0.3,
		"weather": world.weather_mgr.current_mood, "quality": world.weather_mgr.current_quality, "music": world.save_mgr.get_value("music", true), "sound": world.save_mgr.get_value("sound", true),
		"fps": Engine.get_frames_per_second(), "hero": p.current_char, "skin": p.skin, "loading": world.loading,
		"clip": p._current_anim, "power": p.gifts.move, "charge": snappedf(p.special.ready(), 0.1), "fly": _air(p) if p.flight.active else null, "swim": p.swim.active and not driving, "first": world.cam_rig.first, "yaw": roundi(rad_to_deg(world.cam_rig.yaw)), "arm": snappedf(world.cam_rig.arm, 0.1),
		"patrol": [roundi(world.patrol.vehicle.position.x), roundi(world.patrol.vehicle.position.z)] if world.patrol != null else null, "objects": int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		"draws": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), "tris": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
		"pictures": int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0),  # MB
		"cpu": snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.1), "phys": snappedf(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, 0.1),
	}
	if probe != null:
		probe.add_state(world, state)
	# The first update is complete. Keep explicit nulls when a mission or patrol ends.
	_patch.clear()
	for key: String in state:
		if not _previous.has(key) or typeof(state[key]) != typeof(_previous[key]) or state[key] != _previous[key]:
			_patch[key] = state[key]
	_previous = state
	if not _patch.is_empty():
		host.call("publish", "state", JSON.stringify(_patch, "", false))
	publishes += 1
	if publishes % 40 == 1:  # every five seconds, for the close report
		host.call("doing", "%s %s %s %s q%d %dfps %dobj at %d,%d" % [screen, p.current_char, "drive" if driving else "walk",
			state.weather, state.quality, state.fps, state.objects, roundi(p.global_position.x), roundi(p.global_position.z)])
