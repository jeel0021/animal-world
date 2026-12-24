extends SceneTree
## Run check_memory.sh on the real main scene with a stand-in for the Android host.

const Things := preload("res://scripts/things.gd")
const Lifetime := preload("res://scripts/world/check_lifetimes.gd")
const LOOKS := ["Bear", "TigerKurta", "Stag", "TigressJacket", "Doe", "Tiger", "SheBear"]
const WEATHER := ["sunny", "monsoon", "night"]
const GARAGE := ["motorcycle", "auto_rickshaw", "hatchback", "jeep"]
# A settled sample may still contain a different traffic model or shop queue.
# Check growth from the same low-quality, sunny garage after 20 warm rounds.
const MAX_GROWTH := [120, 48, 0, 64, 4 * 1048576]

class Host extends Lifetime.Host:
	var controls := 0

	func readControls() -> int:
		return controls

	func clearControls() -> void:
		controls = 0

	func probeEnabled() -> bool:
		return false

	func memory() -> int:
		return 1536

	func highestRate() -> int:
		return 60

	func setTargetFrameRate(_fps: int) -> void:
		pass

	func renderPixels(_pixels: int) -> void:
		pass


var _game: Node
var _bridge: Node
var _host := Host.new()
var _assets := PackedStringArray()
var _drives := 0
var _mounts := 0
var _drive_metres := 0.0
var _reference := {}
var _failed := false


func _initialize() -> void:
	_run.call_deferred()


func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _command(action: String, value: Variant = null) -> void:
	_bridge._command({"action": action, "value": value})


func _dress(i: int, apply: bool) -> void:
	_command("screen", "creator")
	_command("preview", {"hero": LOOKS[i % LOOKS.size()]})
	await _frames(2)
	if apply:
		_command("apply", {"hero": LOOKS[i % LOOKS.size()]})
	else:
		_command("screen", "play")


func _fight() -> void:
	_command("practice")
	await _frames(5)
	for i in 8:
		_command("attack")
		await _frames(22)


func _mount(i: int) -> CharacterBody3D:
	var kind: String = GARAGE[i % GARAGE.size()]
	for car: CharacterBody3D in _game.vehicles:
		if car.vehicle_kind != kind:
			continue
		_game.player.reactions.stop()
		_game.player.global_position = car.global_position + car.global_basis.x
		# A passing traffic car could otherwise win the nearest-door search.
		_game._drive_vehicle(car)
		return car
	push_error("The selected soak vehicle is missing: " + kind)
	_failed = true
	return null


func _drive(i: int, spawn: bool) -> void:
	if spawn:
		_command("spawn", GARAGE[i % GARAGE.size()])
	var car := _mount(i)
	if car == null:
		return
	_drives += 1
	var start := car.global_position
	_host.controls = 511 << 10
	await _frames(300)
	_drive_metres += start.distance_to(car.global_position)
	_host.controls = 513 << 10
	await _frames(180)
	_command("enter")


func _exercise(action: String, i: int) -> void:
	match action:
		"hero": _game.commands.character_selected.emit(LOOKS[i % LOOKS.size()])
		"picker": await _dress(i, false)
		"weather": _command("weather", WEATHER[i % WEATHER.size()])
		"quality": _command("quality", float(i % 3))
		"fight": await _fight()
		"run":
			_host.controls = (513 << 30) | (1 << 41)
			await _frames(240)
			_host.controls = 0
			_command("garage")
		"start": _command("garage")
		"spawn": _command("spawn", GARAGE[i % GARAGE.size()])
		"borrow": _command("spawn", "van" if i % 2 == 0 else "taxi")
		"drive": await _drive(i, false)
		"mount":
			if _mount(i) != null:
				_mounts += 1
				await _frames(2)
				_command("enter")
		"pause":
			_command("screen", "pause")
			await _frames(2)
			_command("screen", "play")
		"travel":
			var place: Array = _game.Island.places[i % _game.Island.places.size()]
			await _game._teleport_actor(Vector3(place[4], 0, place[5]), 0.0)
			await _frames(18)
		"round":
			await _dress(i, true)
			_command("weather", WEATHER[i % WEATHER.size()])
			_command("quality", float(i / 2 % 3))
			await _fight()
			_host.controls = (513 << 30) | (1 << 41)
			await _frames(240)
			_host.controls = 0
			_command("garage")
			await _frames(5)
			await _drive(i, true)
			await _exercise("pause", i)
	await _frames(5)


func _scan_paths(folder: String) -> void:
	for entry in ResourceLoader.list_directory(folder):
		var path := folder + entry
		if entry.ends_with("/"):
			_scan_paths(path)
		elif entry.get_extension() in ["glb", "res", "tres", "webp", "jpg", "ogg", "wav"]:
			_assets.append(path)


func _nodes(node: Node, classes: Dictionary) -> void:
	var key := node.get_class()
	classes[key] = classes.get(key, 0) + 1
	for child in node.get_children(true):
		_nodes(child, classes)


func _anchor() -> void:
	_command("weather", "sunny")
	_command("quality", 0.0)
	_game.commands.character_selected.emit("Tiger")
	# Approach from beyond tile retention distance to make every checkpoint comparable.
	var hill: Array = _game.Island.places[0]
	await _game._teleport_actor(Vector3(hill[4], 0, hill[5]), 0.0)
	_command("garage")
	var island: Node = _game.island
	for tick in 720:
		await process_frame
		if tick > 60 and island._steps.is_empty() and island._waiting.is_empty():
			return
	_failed = true
	push_error("The island did not settle at the memory checkpoint")


func _sample(action: String, i: int) -> void:
	var counts := [
		int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),
		OS.get_static_memory_usage()
	]
	if counts[2] != 0:
		_failed = true
		push_error("%s %d left orphan nodes" % [action, i])
	if action.ends_with("_home") and i >= 20:
		if not _reference.has(action):
			_reference[action] = counts
		else:
			for metric in counts.size():
				if counts[metric] - _reference[action][metric] > MAX_GROWTH[metric]:
					_failed = true
					push_error("%s %d exceeded memory bound at metric %d" % [action, i, metric])
	var nodes := {}
	_nodes(root, nodes)
	var resources := {}
	for path in _assets:
		if ResourceLoader.has_cached(path):
			var resource := ResourceLoader.get_cached_ref(path)
			if resource:
				var key := resource.get_class()
				resources[key] = resources.get(key, 0) + 1
	var island: Node = _game.island
	island._lock.lock()
	var hulls: Array = island._rock_hulls.values()
	island._lock.unlock()
	var hull_bytes := 0
	for shapes: Array in hulls:
		hull_bytes += shapes[0][0].points.size() * 12
	var caches := {"tiles": island._tiles.size(), "pending": island._steps.size() - island._head,
		"reads": island._asked.size(), "meshes": island._meshes.size(), "paints": island._paints.size(),
		"solids": island._solids.size(), "rock_hulls": hulls.size(), "vehicles": _game.vehicles.size(),
		"crowd": _game.crowd.pool.size(), "traffic": _game.traffic.pool.size(),
		"traffic_models": _game.traffic._models.size(), "board_variants": island._highway._variants.size(),
		"prop_meshes": Things._meshes.size(), "prop_sets": Things.SETS.size(), "hull_point_bytes": hull_bytes,
		"motion_sizes": _game.Heroes._motion.size(), "vehicle_parts": _game.Vehicles._parts.size(),
		"audio_streams": _game.audio_mgr._streams.size(), "sfx_players": _game.audio_mgr._sfx_pool.size()}
	print("MEMORY ", action, " ", i, " ", JSON.stringify(counts), " ", JSON.stringify(nodes), " ", JSON.stringify(resources), " ", JSON.stringify(caches))


func _run() -> void:
	print("MEMORY_FIELDS OBJECT_COUNT OBJECT_NODE_COUNT OBJECT_ORPHAN_NODE_COUNT OBJECT_RESOURCE_COUNT STATIC_BYTES")
	seed(248)
	_game = (load("res://world/main.tscn") as PackedScene).instantiate()
	_game.pacing._host = _host
	root.add_child(_game)
	while _game.loading < 1.0:
		await process_frame
	var trial := Lifetime.Probe.TrialSave.new()
	_game.add_child(trial)
	_game.save_mgr = trial
	_bridge = Lifetime.Bridge.new()
	_game.add_child(_bridge)
	_bridge.host = _host
	_scan_paths("res://assets/")
	var actions := ["hero", "picker", "weather", "quality", "fight", "run", "start", "spawn", "borrow", "drive", "pause", "travel", "round", "mount"]
	var selected := OS.get_cmdline_user_args()
	if not selected.is_empty():
		for action in selected:
			if action not in actions:
				push_error("Unknown memory soak action " + action)
				_failed = true
		if _failed:
			quit(1)
			return
		actions = Array(selected)
	for action: String in actions:
		_command("garage")
		_command("weather", "sunny")
		_command("quality", 0.0)
		await _frames(65)
		_sample(action, 0)
		for i in (60 if action == "round" else 100):
			await _exercise(action, i)
			if (i + 1) % 10 == 0:
				_sample(action, i + 1)
				if action in ["round", "travel"]:
					await _anchor()
					_sample(action + "_home", i + 1)
	if "drive" in actions or "round" in actions:
		if _drives != (100 if "drive" in actions else 0) + (60 if "round" in actions else 0) or _drive_metres < 25.0:
			_failed = true
			push_error("The soak did not exercise enough driving")
	if "mount" in actions and _mounts != 100:
		_failed = true
		push_error("The mount soak did not complete 100 entry and exit cycles")
	for child in _game.audio_mgr.get_children():
		if child is AudioStreamPlayer:
			child.stop()
	_game.queue_free()
	for i in 8:
		OS.delay_msec(20)
		await process_frame
	print("Memory soak completed. Drives ", _drives, ", metres ", roundi(_drive_metres))
	quit(1 if _failed else 0)
