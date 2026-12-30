extends Node3D
## Wires the save, audio, weather, camera, player, vehicles and app commands together on the current ground.

signal witnessed_red_light(position: Vector3)

const SaveMgrScript := preload("res://scripts/save_manager.gd")
const AudioMgrScript := preload("res://scripts/audio_manager.gd")
const WeatherMgrScript := preload("res://scripts/weather_manager.gd")
const CameraRigScript := preload("res://scripts/camera_rig.gd")
const PlayerScript := preload("res://scripts/player_controller.gd")
const VehicleScript := preload("res://scripts/vehicle_controller.gd")
const Vehicles := preload("res://scripts/vehicles.gd")
const BystanderScript := preload("res://scripts/bystander.gd")
const BumpsScript := preload("res://scripts/bumps.gd")
const PatrolScript := preload("res://scripts/patrol.gd")
const Commands := preload("res://scripts/commands.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Ground := preload("res://world/old_city.gd")
const Island := preload("res://world/island.gd")

const ENTER_REACH := 6.8  ## metres
const HORN_REACH := 7.0
const AWAKE_REACH := 48.0  ## people further away sleep
const SLEEP_REACH := 180.0  ## vehicles further away stand still, because the ground there is not loaded
const PEOPLE_SEEN := 90.0  ## from here a person is less than ten points tall
const VEHICLES_SEEN := 170.0
const FOE_REACH := 7.0  ## the app shows the guard button within this

var _aloft := 0.0  ## 0 to 1 within three seconds of flight
var save_mgr: Node
var audio_mgr: Node
var weather_mgr: Node
var cam_rig: Node3D
var player: CharacterBody3D
var commands: Node
var pacing := preload("res://host/frame_pacing.gd").new()

var vehicles: Array[CharacterBody3D] = []
var active_vehicle: CharacterBody3D = null
var _borrowed: CharacterBody3D
var _enter_until := 0  ## Enter was pressed while hurt or striking: get in once free, up to this time
var bystanders: Array[CharacterBody3D] = []  ## the two practice partners
var people: Array[CharacterBody3D] = []  ## everyone else in the street
var _observed_car := 0
var _last_front := Vector3.ZERO
var police := preload("res://world/police.gd").new()
var patrol: Node  ## the officer driving the police car, until somebody takes it

var street_lights := preload("res://world/street_lights.gd").new()
var traffic := preload("res://world/traffic.gd").new()
var missions := preload("res://world/missions.gd").new()
var crowd := preload("res://world/crowd.gd").new()
var seating := preload("res://world/seating.gd").new()
var rock_throw := preload("res://world/rock_throw.gd").new()
var _groups: Array[Array] = [bystanders, people, crowd.pool]
var life := preload("res://world/small_life.gd").new()
var island: Node3D
var _dry := Ground.SPAWN  ## the last place on land
var _dry_yaw := 0.0

var loading := 0.0  ## 0 to 1, the game can be played at 1
var telescope: Camera3D
var telescope_at := Vector3.INF
var looking := false
var telescope_zoom := 1
var _telescope_yaw := 0.0
var _telescope_pitch := -0.12
var _telescope_home := 0.0


func telescope_near() -> bool:
	return not looking and active_vehicle == null and telescope_at != Vector3.INF and player.global_position.distance_to(telescope_at) < 3.2


func telescope_start() -> void:
	if not telescope_near():
		return
	looking = true
	var outward: Vector3 = Vector3(40.0 - telescope_at.x, 0.0, -20.0 - telescope_at.z).normalized()
	# Start beyond the tube and above the rampart, even on the low camera quality.
	telescope.global_position = telescope_at + outward * 25.0 + Vector3.UP * 28.0
	_telescope_home = atan2(telescope.global_position.x - 40.0, telescope.global_position.z + 20.0)
	_telescope_yaw = _telescope_home
	_telescope_pitch = -0.025
	telescope_zoom = 1
	telescope.fov = 18.0
	_telescope_aim()
	telescope.make_current()


func telescope_stop() -> void:
	if looking:
		looking = false
		cam_rig.camera.make_current()


func telescope_look(swipe: Vector2) -> void:
	if not looking:
		return
	_telescope_yaw = clampf(_telescope_yaw - swipe.x * 0.004 / float(telescope_zoom), _telescope_home - 0.9, _telescope_home + 0.9)
	_telescope_pitch = clampf(_telescope_pitch - swipe.y * 0.004 / float(telescope_zoom), -0.18, 0.18)
	_telescope_aim()


func telescope_zoom_step(direction: int) -> void:
	if not looking:
		return
	telescope_zoom = clampi(telescope_zoom * 2 if direction > 0 else int(telescope_zoom / 2), 1, 8)
	telescope.fov = 18.0 / float(telescope_zoom)


func _telescope_aim() -> void:
	telescope.rotation = Vector3(_telescope_pitch, _telescope_yaw, 0.0)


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
	var saved_weather := str(save_mgr.get_value("weather", "auto"))
	weather_mgr.current_mood = "sunny" if saved_weather == "auto" else saved_weather
	weather_mgr.auto_enabled = saved_weather == "auto"
	weather_mgr.current_quality = clampi(int(save_mgr.get_value("quality", 0)), 0, 2)
	add_child(pacing)
	pacing.set_quality(weather_mgr.current_quality)
	weather_mgr.quality_changed.connect(pacing.set_quality)
	add_child(weather_mgr)
	weather_mgr.setup(env_node, sun, cam_rig.camera)
	audio_mgr.set_weather(weather_mgr.current_mood)
	audio_mgr.set_music(bool(save_mgr.get_value("music", true)))
	audio_mgr.set_sound(bool(save_mgr.get_value("sound", true)))

	island = Island.new()
	add_child(island)
	island.set_quality(weather_mgr.current_quality)
	if pacing.memory() < 2500:
		island.keep_less()
		life.calm()
	add_child(life)
	weather_mgr.quality_changed.connect(island.set_quality)
	island.follow(Ground.SPAWN, true)
	# Read the actual generated prop position so the activity stays attached
	# if the fort dressing is moved by a later map generation.
	for i in int(island.data.things):
		if island.data.sorts[int(island._plants[i * 6])] == "Telescope":
			telescope_at = Vector3(island._plants[i * 6 + 1], island._plants[i * 6 + 2], island._plants[i * 6 + 3])
			break
	telescope = Camera3D.new()
	telescope.fov = 18.0
	telescope.far = 3000.0
	add_child(telescope)
	var ground := Ground.new()
	add_child(ground)
	island.add_trees(ground.trees)
	var houses: Array = ground.houses.filter(func(house: Array) -> bool: return house[0] in Island.MODELS)
	island.join_far(houses)
	island.join_near(houses)
	add_child(street_lights)
	street_lights.build(island,ground.lamps)
	weather_mgr.apply_weather(weather_mgr.current_mood)
	var clock := Timer.new()
	clock.timeout.connect(func() -> void:
		if loading == 1.0:
			crowd.tick(self)
		if _borrowed != null and active_vehicle != _borrowed and _borrowed.global_position.distance_to(player.global_position)>SLEEP_REACH:
			_return_vehicle()
		for v in vehicles:
			if v != active_vehicle:
				v.process_mode = PROCESS_MODE_INHERIT if v.global_position.distance_to(player.global_position) < SLEEP_REACH and island.ground_ready(v.global_position) else PROCESS_MODE_DISABLED
		_keep_dry())
	add_child(clock)
	clock.start(1.0)
	_build_player_and_vehicles()
	seating.build(self, ground)
	_build_bystanders()
	add_child(rock_throw)
	rock_throw.build(self)
	_connect_commands()
	audio_mgr.follow(self)

	cam_rig.rider = player
	cam_rig.set_target(player, 4.8, 1.45, false)
	cam_rig.reset_behind_target()
	cam_rig.set_first(bool(save_mgr.get_value("first_person", false)))
	missions.build(self)
	if Engine.has_singleton("JungleCityHost"):
		var bridge := preload("res://host/bridge.gd").new()
		add_child(bridge)
		crowd.shops.service.dressed.connect(bridge._screen.bind("creator"))
	crowd.build(self)
	_warm_up([ground, player] + bystanders + people + vehicles)


## Shows the world piece by piece. The phone prepares each new material the first time it is drawn, which takes
## time, so doing it in steps lets the app show real progress.
func _warm_up(parts: Array) -> void:
	var tree := get_tree()
	var ids := PackedInt64Array()
	for part: Node3D in parts:
		part.visible = false
		ids.append(part.get_instance_id())
	parts.clear()
	get_viewport().use_occlusion_culling = false  # every material must be drawn once, also behind a wall
	var looks := preload("res://world/first_look.gd").new()
	cam_rig.camera.add_child(looks)
	var all := looks.count() + ids.size() + 1.0
	for i in looks.count():
		looks.show_one(i)
		await tree.process_frame
		if not is_inside_tree() or is_queued_for_deletion():
			return
		loading = (i + 1.0) / all
	looks.show_one(-1)
	weather_mgr.quality_changed.connect(func(_level: int) -> void: looks.again())
	for i in ids.size():
		for frame in 2:
			await tree.process_frame
			if not is_inside_tree() or is_queued_for_deletion():
				return
		loading = (looks.count() + i + 1.0) / all
		var part := instance_from_id(ids[i]) as Node3D
		if part != null and not part.is_queued_for_deletion():
			part.visible = true
	for frame in 2:
		await tree.process_frame
		if not is_inside_tree() or is_queued_for_deletion():
			return
	get_viewport().use_occlusion_culling = true  # from now on only what the camera can see, world/cover.gd
	crowd.tick(self)
	loading = 1.0
	pacing.set_playing(true)
	print("JC playable")


func _watch_driver() -> void:
	if active_vehicle == null:
		_observed_car = 0
		return
	var front: Vector3 = active_vehicle.global_position - active_vehicle.global_basis.z * active_vehicle.half_size.z
	var previous := _last_front
	_last_front = front
	var car_id: int = active_vehicle.get_instance_id()
	if _observed_car != car_id:
		_observed_car = car_id
		return
	if island.signals.ran_red(previous,front) and police.sees(front):
		witnessed_red_light.emit(front)


func _physics_process(delta: float) -> void:
	if loading == 1.0:
		crowd.shops.clock += delta
		missions.update(delta)
		_watch_driver()
		police.tick(delta)
		street_lights.follow(player.global_position,weather_mgr.current_mood)
	var aloft: bool = player.flight.active and active_vehicle == null
	island.ripple(player)
	island.follow(player.global_position, false, player.velocity if aloft else Vector3.ZERO)
	_aloft = move_toward(_aloft, 1.0 if aloft else 0.0, delta / 3.0)
	weather_mgr.set_air(smoothstep(0.0, 1.0, _aloft))
	if _aloft == 0.0 or _aloft == 1.0:  # a short hop never changes the picture size
		pacing.set_air(_aloft == 1.0)
	player.foe = _angry_near() if active_vehicle == null else null
	cam_rig.fight = player.foe != null
	var fight := player.global_position if player.reactions.winding_up() else Vector3.INF
	life.follow(delta, player.global_position, vehicles, player.foe.global_position if cam_rig.fight else fight)
	if _enter_until > 0 and player.reactions.rank <= player.Reactions.Rank.EMOTE:
		var late := Time.get_ticks_msec() > _enter_until
		_enter_until = 0
		if active_vehicle == null and not late:
			_on_enter_exit()


## A vehicle that sinks comes back to the last dry place. On foot the hero swims.
func _keep_dry() -> void:
	var actor: CharacterBody3D = active_vehicle if active_vehicle != null else player
	var at := actor.global_position
	if (active_vehicle != null and Island.drowning(at)) or at.y < Island.height(at.x, at.z) - 12.0:
		audio_mgr.play("splash")
		_teleport_actor(_dry, _dry_yaw)
		commands.say("Out of the water")
	elif actor.is_on_floor() and at.y > Island.sea + 0.3:
		_dry = at
		_dry_yaw = actor.global_rotation.y


## Travel to a place of the map.
func go(index: int) -> void:
	telescope_stop()
	var p: Array = Island.places[index]
	_teleport_actor(Vector3(p[4], 0.0, p[5]), island.data.arrival_yaw[index])
	commands.say(p[0])


## Load game is offered once something was played.
func has_save() -> bool:
	var data: Dictionary = save_mgr.data
	return data.at.size() == 3 or data.points > 0 or not data.finished.is_empty()


func keep_place() -> void:
	if loading < 1.0:
		return
	var body: Node3D = active_vehicle if active_vehicle != null else player
	var at := body.global_position
	save_mgr.data.at = [snappedf(at.x, 0.1), snappedf(at.y, 0.1), snappedf(at.z, 0.1)]
	save_mgr.set_value("yaw", body.global_rotation.y)


## Back to the place where the player left.
func resume() -> void:
	var at: Array = save_mgr.get_value("at", [])
	if at.size() == 3:
		_teleport_actor(Vector3(at[0], at[1], at[2]), float(save_mgr.get_value("yaw", 0.0)))


## New game: points and jobs are forgotten, costumes and settings stay.
func start_over() -> void:
	missions.end()
	save_mgr.data.points = 0
	save_mgr.data.finished = []
	save_mgr.data.best_times = {}
	save_mgr.set_value("at", [])
	missions.refresh()
	_teleport_actor(Ground.SPAWN, 0.0)


func _build_player_and_vehicles() -> void:
	player = PlayerScript.new()
	player.name = "Player"
	player.cab_entered.connect(_drive_vehicle)
	var saved_hero := str(save_mgr.get_value("character", "Tiger"))
	player.current_char = saved_hero if Heroes.playable(Heroes.Skins.model_of(saved_hero)) else "Tiger"
	player.audio_mgr = audio_mgr
	player.weather_mgr = weather_mgr
	player.camera_ref = cam_rig.camera
	player.seat_camera = cam_rig
	player.reactions.jolt.connect(cam_rig.jolt)
	player.position = Ground.SPAWN
	add_child(player)

	var bike := _create_vehicle("motorcycle", Ground.SPAWN + Vector3(-3.0, 0.0, -3.0), 0.0)
	_create_vehicle("auto_rickshaw", Ground.SPAWN + Vector3(3.5, 0.0, -3.0), 0.0).set_rocket_booster(true)
	_create_vehicle("hatchback", Ground.SPAWN + Vector3(7.0, 0.0, -3.0), 0.0)
	_create_vehicle("jeep", Ground.SPAWN + Vector3(-7.0, 0.0, -3.0), 0.0)
	_create_vehicle("police_car", Ground.PATROL[0], PI / 2.0)
	bike.set_rocket_booster(bool(save_mgr.get_value("rocket_booster", false)))
	bike.set_monster_tyres(bool(save_mgr.get_value("monster_tyres", false)))


## Two practice partners, a bear that hits back and a doe that runs away, and the people of the street.
func _build_bystanders() -> void:
	for entry in [["Bear", true, Vector3(0.0, 0.0, -2.2), PI], ["Doe", false, Vector3(3.0, 0.0, -3.0), PI]]:
		bystanders.append(_add_person("Practice" + entry[0], entry[0], entry[1], Ground.PRACTICE + entry[2], entry[3]))
		bystanders.back().alone = true
	for i in Ground.PEOPLE.size():
		var entry: Array = Ground.PEOPLE[i]
		people.append(_add_person("Person%d" % i, entry[0], entry[1], entry[2], entry[3], entry[4], entry[5] if entry.size() > 5 else null))
	# Fixed sightseeing roles use the same nearby-only visibility and triangle
	# budget as every other person. The pool can fill any remaining slots.
	var fort_visitors: Array = [
		["Macaque",Vector2(89,-1168),"sell"], ["Peahen",Vector2(99,-1152),"look_around"],
		["Goat",Vector2(103,-1172),"idle"], ["Fox",Vector2(112,-1147),"look_around"],
		["Nilgai",Vector2(119,-1155),"idle"], ["SheGoat",Vector2(123,-1171),"talk"],
		["Fox",Vector2(117,-1180),"look_around"], ["Peahen",Vector2(122,-1177),"idle"],
		["Wolf",Vector2(138,-1147),"look_around"], ["Macaque",Vector2(136,-1183),"sell"],
		["Peahen",Vector2(145,-1170),"look_around"], ["Goat",Vector2(148,-1203),"idle"],
		["Fox",Vector2(160,-1198),"look_around"], ["SheWolf",Vector2(167,-1176),"talk"],
		["Macaque",Vector2(159,-1179),"look_around"], ["Nilgai",Vector2(141,-1209),"idle"]]
	for i in fort_visitors.size():
		var visitor: Array = fort_visitors[i]
		var point: Vector2 = visitor[1]
		var at: Vector3 = Vector3(point.x, Island.height(point.x, point.y), point.y)
		people.append(_add_person("FortVisitor%d" % i, visitor[0], false, at, float(i) * 1.7, visitor[2]))
	for i in int(island.data.houses):
		var k: int = i * 5
		if island.data.kinds[int(island._built[k])] == "fort_gate":
			var gate_yaw: float = island._built[k + 4]
			var gate: Vector3 = Vector3(island._built[k + 1], island._built[k + 2], island._built[k + 3])
			var post: Vector3 = gate + Basis(Vector3.UP, gate_yaw) * Vector3(9.0, 0.0, 9.0)
			post.y = Island.height(post.x, post.z)
			people.append(_add_person("FortGuard", "Wolf", true, post, gate_yaw, "wait"))
			break
	patrol = PatrolScript.new()
	patrol.vehicle = vehicles.back()
	patrol.officer = _add_person("Officer", "Lion", true, Ground.PATROL[0], 0.0)
	patrol.signals = island.signals
	patrol.route = Ground.PATROL
	patrol.vehicles = vehicles
	patrol.listener = player
	add_child(patrol)
	var bumps := BumpsScript.new()
	bumps.vehicles = vehicles
	add_child(traffic)
	traffic.build(self, bumps.traffic)
	add_child(bumps)
	police.build(self,bumps)


func _add_person(title: String, who: String, brave: bool, at: Vector3, yaw: float, habit := "idle", walk_to: Variant = null, person: CharacterBody3D = BystanderScript.new()) -> CharacterBody3D:
	person.name = title
	person.current_char = who
	person.brave = brave
	person.position = at
	person.rotation.y = yaw
	person.habit = habit
	if walk_to != null:
		person.route.assign([walk_to, at])
	person.player = player
	person.audio_mgr = audio_mgr
	add_child(person)
	_seen_within(person, PEOPLE_SEEN)
	return person


## Draws somebody or something only within this distance.
func _seen_within(who: Node, far: float) -> void:
	for part: GeometryInstance3D in who.find_children("*", "GeometryInstance3D", true, false):
		if part.visibility_range_end == 0.0:
			part.visibility_range_end = far


func _create_vehicle(kind: String, pos: Vector3, yaw: float) -> CharacterBody3D:
	var v: CharacterBody3D = VehicleScript.new()
	v.vehicle_kind = kind
	v.name = "Vehicle_" + kind
	v.audio_mgr = audio_mgr
	v.weather_mgr = weather_mgr
	v.position = pos
	v.rotation.y = yaw
	add_child(v)
	_seen_within(v, VEHICLES_SEEN)
	vehicles.append(v)
	v.vehicle_hit.connect(police.incident)
	return v


func _connect_commands() -> void:
	commands = Commands.new()
	commands.name = "Commands"
	add_child(commands)
	commands.spawn_vehicle_requested.connect(_on_spawn_vehicle)
	commands.toggle_booster_requested.connect(_on_toggle_booster)
	commands.toggle_monster_requested.connect(_on_toggle_monster)
	commands.weather_requested.connect(func(mood: String):
		weather_mgr.select_weather(mood)
		audio_mgr.set_weather(weather_mgr.current_mood)
		save_mgr.set_value("weather", mood)
	)
	commands.teleport_garage_requested.connect(func():
		_teleport_actor(Ground.SPAWN, 0.0)
		commands.say("Start point")
	)
	commands.teleport_stunt_requested.connect(func():
		_teleport_actor(Ground.STUNT, PI / 2.0)
		commands.say("Stunt park, ride straight on!")
	)
	commands.practice_requested.connect(func():
		_teleport_actor(Ground.PRACTICE, 0.0)
		for person in bystanders:
			person.reset()
		commands.say("The bear fights back. The doe runs away.")
	)
	commands.enter_exit_requested.connect(_on_enter_exit)
	commands.camera_view_requested.connect(func():
		cam_rig.set_first(not cam_rig.first)
		save_mgr.set_value("first_person", cam_rig.first)
	)
	commands.attack_requested.connect(func(): player.trigger_attack())
	commands.emote_requested.connect(func(): player.trigger_special())
	commands.dodge_requested.connect(func(): player.trigger_dodge())
	commands.wave_requested.connect(func(): player.trigger_wave())
	commands.horn_requested.connect(func():
		if active_vehicle != null:
			active_vehicle.honk()
			get_tree().call_group("bystanders", "hear", active_vehicle.global_position, HORN_REACH)
	)
	commands.music_requested.connect(func(on: bool):
		audio_mgr.set_music(on)
		save_mgr.set_value("music", on)
	)
	commands.sound_requested.connect(func(on: bool):
		audio_mgr.set_sound(on)
		save_mgr.set_value("sound", on)
	)
	commands.quality_requested.connect(func(lvl: int):
		weather_mgr.apply_quality(lvl)
		save_mgr.set_value("quality", lvl)
		commands.say("Quality: %s" % ["Low", "Medium", "High"][lvl])
	)
	commands.character_selected.connect(func(cname: String):
		missions.end()
		crowd.shops.service.hero_changing(player)
		player.set_character(cname)
		missions.refresh()
		save_mgr.set_value("character", cname)
		var kept: Array = save_mgr.get_value("skins", [])
		if player.skin != "" and cname not in kept:
			save_mgr.set_value("skins", kept + [cname])
		var clothes: bool = player.skin != "" or Heroes.OUTFITS.has(cname) or Heroes.COLOURS.has(cname)
		commands.say("New clothes" if clothes else "Hero: %s" % player.current_char)
	)


func _on_spawn_vehicle(kind: String) -> void:
	cancel_cab()
	var target_veh: CharacterBody3D = null
	for v in vehicles:
		if v.vehicle_kind == kind:
			target_veh = v
			break
	var ref_node: Node3D = active_vehicle if active_vehicle != null else player
	var yaw := ref_node.global_rotation.y
	var fwd := -ref_node.global_transform.basis.z
	var box: Vector3 = Vehicles.VEHICLES[kind].box
	var ahead: float = 2.2 + box.z / 2.0 + (ref_node.half_size.z if active_vehicle != null else 0.0)
	var spawn_at := _free_place(ref_node.global_position + fwd * ahead, yaw, box, target_veh)
	spawn_at.y = _ground_at(spawn_at, ref_node.global_position.y) + 0.25
	if target_veh == null:
		var shared: bool = Vehicles.VEHICLES[kind].has("part")
		if shared and _borrowed != null:
			_return_vehicle()
		target_veh = _create_vehicle(kind, spawn_at, yaw)
		if shared:
			_borrowed = target_veh
	else:
		if active_vehicle == target_veh:
			_on_enter_exit()
		_take_from_police(target_veh)
		target_veh.global_position = spawn_at
		target_veh.global_rotation = Vector3(0.0, yaw, 0.0)
		target_veh.process_mode = PROCESS_MODE_INHERIT  # it may sleep where it was left
		target_veh.stand_still()
	audio_mgr.play("wrench")
	save_mgr.set_value("vehicle", kind)
	commands.say("Spawned %s" % Vehicles.VEHICLES[kind].say)


func _take_from_police(v: CharacterBody3D) -> void:
	if v.patrolled:
		police.taken(v)


func _on_toggle_booster() -> void:
	var v: CharacterBody3D = active_vehicle if active_vehicle != null else _nearest_vehicle(12.0)
	if v == null:
		commands.say("Move near a vehicle first")
		return
	var next_on := not bool(v.upgrades.rocket)
	v.set_rocket_booster(next_on)
	save_mgr.set_value("rocket_booster", next_on)
	audio_mgr.play("wrench")
	commands.say("Rocket Booster: %s" % ("ON" if next_on else "OFF"))


func _on_toggle_monster() -> void:
	var v: CharacterBody3D = active_vehicle if active_vehicle != null else _nearest_vehicle(12.0)
	if v == null:
		commands.say("Move near a vehicle first")
		return
	var next_on := not bool(v.upgrades.monster)
	v.set_monster_tyres(next_on)
	save_mgr.set_value("monster_tyres", next_on)
	audio_mgr.play("wrench")
	commands.say("Monster Tyres: %s" % ("ON" if next_on else "OFF"))


func _nearest_vehicle(max_dist: float) -> CharacterBody3D:
	var best: CharacterBody3D = null
	var best_d := max_dist
	for v in vehicles:
		var d := player.global_position.distance_to(v.global_position)
		if d < best_d:
			best_d = d
			best = v
	return best


func _return_vehicle() -> void:
	var car := _borrowed
	_borrowed = null
	if active_vehicle == car:
		_on_enter_exit()
	_forget_vehicle(car)
	car.queue_free()


func _forget_vehicle(car: CharacterBody3D) -> void:
	if player.cab_vehicle == car:
		cancel_cab()
	vehicles.erase(car)
	crowd.shops.service.vehicle_leaving(car)
	preload("res://scripts/road_users.gd").renew()


func _nearby_ride() -> CharacterBody3D:
	var near := _nearest_vehicle(ENTER_REACH)
	var reach := ENTER_REACH
	if near != null:
		reach = player.global_position.distance_to(near.global_position)
	var stopped := traffic.stopped_near(player.global_position,reach)
	if stopped == null:
		return near
	if _borrowed != null:
		_return_vehicle()
	var pose := stopped.global_transform
	traffic.release(stopped)
	_borrowed = _create_vehicle(stopped.kind,pose.origin,pose.basis.get_euler().y)
	_borrowed.reset_physics_interpolation()
	return _borrowed


func cancel_cab() -> void:
	_enter_until = 0
	player.cancel_cab()


func _on_enter_exit() -> void:
	if player.cab_vehicle != null:
		cancel_cab()
		return
	if active_vehicle != null:
		var exit_pos: Vector3 = active_vehicle.global_position + active_vehicle.global_transform.basis.x * (active_vehicle.half_size.x + 0.7) + Vector3(0.0, 0.2, 0.0)
		var door := active_vehicle.model.get_node_or_null("Socket_Door") as Node3D
		if door != null:
			exit_pos = door.global_position + active_vehicle.global_basis.x*.8 + Vector3.UP*.2
		var yaw := active_vehicle.global_rotation.y
		missions.air.reset(player)
		active_vehicle.set_driver_active(false)
		player.dismount_vehicle(self, exit_pos, yaw)
		if active_vehicle.model.has_node("Cab_Start"):
			player.start_cab(active_vehicle,false)
		active_vehicle = null
		cam_rig.set_target(player, 4.8, 1.45, false)
		return
	if player.reactions.rank > player.Reactions.Rank.EMOTE:
		_enter_until = Time.get_ticks_msec() + 2500
		return
	_enter_until = 0
	var near := _nearby_ride()
	if near == null:
		commands.say("No vehicle nearby")
		return
	_take_from_police(near)
	if near.model.has_node("Cab_Start"):
		player.start_cab(near,true)
	else:
		_drive_vehicle(near)


func _drive_vehicle(near: CharacterBody3D) -> void:
	active_vehicle = near
	near.process_mode = PROCESS_MODE_INHERIT
	player.flight.stop()
	player.mount_vehicle(near, near.seat_driver, near.get_drive_anim())
	near.set_driver_active(true)
	if near.data.lean == 0:
		audio_mgr.play("door")
	cam_rig.set_target(near, near.data.view, 1.55, true)
	cam_rig.reset_behind_target()


func _angry_near() -> CharacterBody3D:
	var best: CharacterBody3D = null
	var reach := FOE_REACH * FOE_REACH
	for group in _groups:
		for person: CharacterBody3D in group:
			if person.mood != BystanderScript.Mood.ANGRY:
				continue
			var far := person.global_position.distance_squared_to(player.global_position)
			if far < reach:
				best = person
				reach = far
	return best


func foe_near() -> bool:
	for group in _groups:
		for person: CharacterBody3D in group:
			if person.visible and person.global_position.distance_squared_to(player.global_position) < FOE_REACH * FOE_REACH:
				return true
	return false


## The nearest person who is hurt, as name and health, for the app. Null when there is none.
func rival() -> Variant:
	var best: CharacterBody3D = null
	var reach := FOE_REACH * FOE_REACH
	for group in _groups:
		for person: CharacterBody3D in group:
			if not person.visible or person.reactions.grit >= person.reactions.tough:
				continue
			var far := person.global_position.distance_squared_to(player.global_position)
			if far < reach:
				best = person
				reach = far
	return [best.current_char, snappedf(maxf(0.0, best.reactions.grit) / best.reactions.tough, 0.05)] if best != null else null


## The nearest place where nothing stands yet, so nothing ends up on top of something else.
func _free_place(at: Vector3, yaw: float, size: Vector3, who: CollisionObject3D) -> Vector3:
	var shape := BoxShape3D.new()
	shape.size = Vector3(size.x + 0.4, 1.0, size.z + 0.4)
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.collision_mask = 1 | 2 | 4 | 8
	if who != null:
		query.exclude = [who.get_rid()]
	var turn := Basis(Vector3.UP, yaw)
	for ring in 6:
		for step: Vector2 in [Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0), Vector2(1, -1), Vector2(-1, -1), Vector2(0, 1)]:
			var place := at + turn * Vector3(step.x, 0.0, step.y) * ring * 1.6
			query.transform = Transform3D(turn, Vector3(place.x, _ground_at(place, at.y) + 0.85, place.z))
			if get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty():
				return place
	return at


## Height of the ground, road or bridge at a place. from: about how high to look.
func _ground_at(at: Vector3, from: float) -> float:
	var top := maxf(from, Island.height(at.x, at.z)) + 6.0
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(at.x, top, at.z), Vector3(at.x, top - 40.0, at.z), 1))
	return hit.position.y if hit else Island.height(at.x, at.z)


func _teleport_actor(pos: Vector3, yaw: float, mission_start := false) -> void:
	player.stand_up()
	cancel_cab()
	if not mission_start:
		missions.end()
	island.follow(pos, true)
	await get_tree().physics_frame  # the new ground is solid from the next step
	if not is_inside_tree() or is_queued_for_deletion():
		return
	cancel_cab()  # a command can start another climb while the ground is pending
	player.climb.cancel()
	player.special.stop()
	var actor := active_vehicle if active_vehicle != null else player
	var box: Vector3 = active_vehicle.half_size * 2.0 if active_vehicle != null else Vector3(0.7, 1.7, 0.7)
	var to := _free_place(pos, yaw, box, actor)
	to.y = _ground_at(to, pos.y) + 0.15
	actor.global_position = to
	actor.global_rotation = Vector3(0.0, yaw, 0.0)
	actor.velocity = Vector3.ZERO
	if active_vehicle != null:
		missions.air.reset(player)
		active_vehicle.stand_still()
	actor.reset_physics_interpolation()
	cam_rig.reset_behind_target()
	crowd.arrive(self, Vector3.FORWARD.rotated(Vector3.UP, yaw))


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var k := (event as InputEventKey).keycode
		if k == KEY_E:
			_on_enter_exit()
		elif k == KEY_SPACE and active_vehicle == null:
			player.trigger_jump()
		elif k == KEY_R:
			player.trigger_special()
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
		elif k == KEY_C:
			var heroes: Array = Heroes.HEROES.keys() + Heroes.PEOPLE.keys()
			commands.character_selected.emit(heroes[(heroes.find(Heroes.COLOURS.get(player.current_char, player.current_char)) + 1) % heroes.size()])
