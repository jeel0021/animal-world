extends Node3D
## Wires the save, audio, weather, camera, player, vehicles and UI together on the current ground.

const SaveMgrScript := preload("res://scripts/save_manager.gd")
const AudioMgrScript := preload("res://scripts/audio_manager.gd")
const WeatherMgrScript := preload("res://scripts/weather_manager.gd")
const CameraRigScript := preload("res://scripts/camera_rig.gd")
const PlayerScript := preload("res://scripts/player_controller.gd")
const VehicleScript := preload("res://scripts/vehicle_controller.gd")
const GameUIScript := preload("res://scripts/game_ui.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Ground := preload("res://world/test_ground.gd")

var save_mgr: Node
var audio_mgr: Node
var weather_mgr: Node
var cam_rig: Node3D
var player: CharacterBody3D
var ui: CanvasLayer
var external_hud := false
var pacing := preload("res://host/frame_pacing.gd").new()

var vehicles: Array[CharacterBody3D] = []
var active_vehicle: CharacterBody3D = null

var _fps_accum := 0.0
var _fps_frames := 0
var _fps_display := 60.0
var _splash_timer := 0.65
var _splash_done := false
var _ui_tick := 0.0


func _ready() -> void:
	save_mgr = SaveMgrScript.new()
	save_mgr.name = "SaveManager"
	save_mgr.load_save()
	add_child(save_mgr)

	audio_mgr = AudioMgrScript.new()
	audio_mgr.name = "AudioManager"
	add_child(audio_mgr)

	var env_node := WorldEnvironment.new()
	env_node.name = "WorldEnvironment"
	add_child(env_node)

	var sun := DirectionalLight3D.new()
	sun.name = "SunLight"
	add_child(sun)

	cam_rig = CameraRigScript.new()
	cam_rig.name = "CameraRig"
	add_child(cam_rig)

	weather_mgr = WeatherMgrScript.new()
	weather_mgr.name = "WeatherManager"
	weather_mgr.current_mood = str(save_mgr.get_value("weather", "sunny"))
	var saved: Variant = save_mgr.get_value("quality", 0)
	weather_mgr.current_quality = int(saved) if saved in [0, 1, 2] else 0
	external_hud = Engine.has_singleton("JungleCityHost")
	add_child(pacing)
	pacing.set_quality(weather_mgr.current_quality)
	weather_mgr.quality_changed.connect(pacing.set_quality)
	add_child(weather_mgr)
	weather_mgr.setup(env_node, sun, cam_rig.camera)
	audio_mgr.set_weather(weather_mgr.current_mood)

	var ground := Ground.new()
	add_child(ground)
	weather_mgr.night_lights = ground.lamps
	weather_mgr.apply_weather(weather_mgr.current_mood)
	_build_player_and_vehicles()
	_build_ui()

	cam_rig.set_target(player, 4.8, 1.45, true)
	cam_rig.reset_behind_target()
	if external_hud:
		add_child(preload("res://host/bridge.gd").new())


func _build_player_and_vehicles() -> void:
	player = PlayerScript.new()
	player.name = "Player"
	var saved_hero := str(save_mgr.get_value("character", "Tiger"))
	player.current_char = saved_hero if Heroes.HEROES.has(saved_hero) else "Tiger"
	player.audio_mgr = audio_mgr
	player.weather_mgr = weather_mgr
	player.camera_ref = cam_rig.camera
	player.position = Ground.SPAWN
	add_child(player)

	var bike := _create_vehicle("motorcycle", Ground.SPAWN + Vector3(-3.0, 0.0, -3.0), 0.0)
	var auto_v := _create_vehicle("auto_rickshaw", Ground.SPAWN + Vector3(3.5, 0.0, -3.0), 0.0)
	bike.set_rocket_booster(bool(save_mgr.get_value("rocket_booster", false)))
	bike.set_monster_tyres(bool(save_mgr.get_value("monster_tyres", false)))
	auto_v.set_rocket_booster(true)


func _create_vehicle(kind: String, pos: Vector3, yaw: float) -> CharacterBody3D:
	var v: CharacterBody3D = VehicleScript.new()
	v.vehicle_kind = kind
	v.name = "Vehicle_" + kind
	v.audio_mgr = audio_mgr
	v.weather_mgr = weather_mgr
	v.camera_ref = cam_rig.camera
	v.position = pos
	v.rotation.y = yaw
	v.stunt_landed.connect(func(air_t: float, dist: float):
		ui.show_toast("STUNT! %.1f m  (%.1fs air)" % [dist, air_t], 2.8)
	)
	add_child(v)
	vehicles.append(v)
	return v


func _build_ui() -> void:
	ui = GameUIScript.new()
	ui.name = "GameUI"
	ui.external_hud = external_hud
	add_child(ui)
	ui.set_audio(audio_mgr)
	if not external_hud:
		ui.phone_panel.visibility_changed.connect(_menu_pacing)
		ui.creator_panel.visibility_changed.connect(_menu_pacing)

	ui.spawn_vehicle_requested.connect(_on_spawn_vehicle)
	ui.toggle_booster_requested.connect(_on_toggle_booster)
	ui.toggle_monster_requested.connect(_on_toggle_monster)
	ui.weather_requested.connect(func(mood: String):
		weather_mgr.apply_weather(mood)
		audio_mgr.set_weather(mood)
		save_mgr.set_value("weather", mood)
	)
	ui.teleport_garage_requested.connect(func():
		_teleport_actor(Ground.SPAWN, 0.0)
		ui.show_toast("Start point")
	)
	ui.teleport_stunt_requested.connect(func():
		_teleport_actor(Ground.STUNT, 0.0)
		ui.show_toast("Stunt ramp, go north!")
	)
	ui.enter_exit_requested.connect(_on_enter_exit)
	ui.camera_reset_requested.connect(func(): cam_rig.reset_behind_target())
	ui.emote_requested.connect(func(): player.trigger_emote("emote_roar"))
	ui.horn_requested.connect(func():
		if active_vehicle != null:
			active_vehicle.honk()
	)
	ui.quality_requested.connect(func(lvl: int):
		weather_mgr.apply_quality(lvl)
		save_mgr.set_value("quality", lvl)
		ui.show_toast("Quality: %s" % ["Low", "Medium", "High"][lvl])
	)
	ui.character_selected.connect(func(cname: String):
		player.set_character(cname)
		save_mgr.set_value("character", cname)
		ui.show_toast("Hero: %s" % cname)
	)


func _menu_pacing() -> void:
	pacing.set_playing(_splash_done and not ui.phone_panel.visible and not ui.creator_panel.visible)


func _on_spawn_vehicle(kind: String) -> void:
	var target_veh: CharacterBody3D = null
	for v in vehicles:
		if v.vehicle_kind == kind:
			target_veh = v
			break
	var ref_node: Node3D = active_vehicle if active_vehicle != null else player
	var fwd := -ref_node.global_transform.basis.z
	var spawn_at := ref_node.global_position + fwd * 3.8
	spawn_at.y = 0.25
	if target_veh == null:
		target_veh = _create_vehicle(kind, spawn_at, ref_node.global_rotation.y)
	else:
		if active_vehicle == target_veh:
			_on_enter_exit()
		target_veh.global_position = spawn_at
		target_veh.global_rotation = Vector3(0.0, ref_node.global_rotation.y, 0.0)
	audio_mgr.play_sfx("wrench", -8.0)
	save_mgr.set_value("vehicle", kind)
	ui.show_toast("Spawned %s" % ("Motorcycle" if kind == "motorcycle" else "Auto-Rickshaw"))


func _on_toggle_booster() -> void:
	var v: CharacterBody3D = active_vehicle if active_vehicle != null else _nearest_vehicle(12.0)
	if v == null:
		ui.show_toast("Move near a vehicle first")
		return
	var next_on := not bool(v.rocket_enabled)
	v.set_rocket_booster(next_on)
	save_mgr.set_value("rocket_booster", next_on)
	audio_mgr.play_sfx("wrench", -7.0)
	ui.show_toast("Rocket Booster: %s" % ("ON" if next_on else "OFF"))


func _on_toggle_monster() -> void:
	var v: CharacterBody3D = active_vehicle if active_vehicle != null else _nearest_vehicle(12.0)
	if v == null:
		ui.show_toast("Move near a vehicle first")
		return
	var next_on := not bool(v.monster_enabled)
	v.set_monster_tyres(next_on)
	save_mgr.set_value("monster_tyres", next_on)
	audio_mgr.play_sfx("wrench", -7.0)
	ui.show_toast("Monster Tyres: %s" % ("ON" if next_on else "OFF"))


func _nearest_vehicle(max_dist: float) -> CharacterBody3D:
	var best: CharacterBody3D = null
	var best_d := max_dist
	for v in vehicles:
		var d := player.global_position.distance_to(v.global_position)
		if d < best_d:
			best_d = d
			best = v
	return best


func _on_enter_exit() -> void:
	if active_vehicle != null:
		var exit_pos := active_vehicle.global_position + active_vehicle.global_transform.basis.x * -1.7 + Vector3(0.0, 0.2, 0.0)
		var yaw := active_vehicle.global_rotation.y
		active_vehicle.set_driver_active(false)
		player.dismount_vehicle(self, exit_pos, yaw)
		active_vehicle = null
		cam_rig.set_target(player, 4.8, 1.45, true)
		return
	var near := _nearest_vehicle(6.8)
	if near == null:
		ui.show_toast("No vehicle nearby")
		return
	active_vehicle = near
	player.mount_vehicle(near, near.seat_driver, near.get_drive_anim())
	near.set_driver_active(true)
	var dist := 4.4 if near.vehicle_kind == "motorcycle" else 5.6
	cam_rig.set_target(near, dist, 1.55, true)
	cam_rig.reset_behind_target()


func _teleport_actor(pos: Vector3, yaw: float) -> void:
	if active_vehicle != null:
		active_vehicle.global_position = pos + Vector3(0.0, 0.15, 0.0)
		active_vehicle.global_rotation = Vector3(0.0, yaw, 0.0)
		active_vehicle.velocity = Vector3.ZERO
	else:
		player.global_position = pos
		player.global_rotation = Vector3(0.0, yaw, 0.0)
		player.velocity = Vector3.ZERO
	cam_rig.reset_behind_target()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var k := (event as InputEventKey).keycode
		if k == KEY_E:
			_on_enter_exit()
		elif k == KEY_SPACE and active_vehicle == null:
			player.trigger_jump()
		elif k == KEY_R:
			player.trigger_emote("emote_roar")
		elif k == KEY_H and active_vehicle != null:
			active_vehicle.honk()
		elif k == KEY_M:
			var next_m: String = weather_mgr.cycle_weather()
			audio_mgr.set_weather(next_m)
			save_mgr.set_value("weather", next_m)
		elif k == KEY_F1:
			weather_mgr.apply_quality(0)
		elif k == KEY_F2:
			weather_mgr.apply_quality(1)
		elif k == KEY_F3:
			weather_mgr.apply_quality(2)
		elif k == KEY_B:
			_on_toggle_booster()
		elif k == KEY_T:
			_on_toggle_monster()
		elif k == KEY_C and not external_hud:
			ui.creator_panel.visible = not ui.creator_panel.visible
			if ui.creator_panel.visible:
				ui._refresh_preview()


func _process(delta: float) -> void:
	if not _splash_done:
		_splash_timer -= delta
		if _splash_timer <= 0.0:
			_splash_done = true
			ui.hide_splash()
			pacing.set_playing(true)
			print("JC playable")

	if external_hud:
		return
	# Feed touch controls into player or active vehicle.
	if active_vehicle != null:
		active_vehicle.steer_input = float(ui.steer_left_down) - float(ui.steer_right_down)
		active_vehicle.throttle_input = float(ui.accel_down) - float(ui.brake_down)
		active_vehicle.brake_input = ui.brake_down and active_vehicle.throttle_input < 0.0
		active_vehicle.boost_held = ui.boost_down
	else:
		player.move_input = Vector2(
			float(ui.steer_right_down) - float(ui.steer_left_down),
			float(ui.brake_down) - float(ui.accel_down)
		)
		if Input.is_action_just_pressed("ui_accept") and not ui.creator_panel.visible:
			player.trigger_jump()

	_fps_accum += delta
	_fps_frames += 1
	_ui_tick += delta
	if _fps_accum >= 0.4:
		_fps_display = _fps_frames / _fps_accum
		_fps_accum = 0.0
		_fps_frames = 0
	if _ui_tick >= 0.12:
		_ui_tick = 0.0
		var dc := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		var prim := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		var spd: float = float(active_vehicle.get_speed_kmh()) if active_vehicle != null else 0.0
		var heat: float = float(active_vehicle.boost_heat) if active_vehicle != null else 0.0
		var rkt: bool = bool(active_vehicle.rocket_enabled) if active_vehicle != null else false
		var mst: bool = bool(active_vehicle.monster_enabled) if active_vehicle != null else false
		ui.update_state(active_vehicle != null, spd, heat, rkt, mst, weather_mgr.current_mood, _fps_display, dc, prim)
