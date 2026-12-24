extends Node3D
## What a place sounds like: its own air, water nearby, the weather, and bells and ships from where they really are.

const Sounds := preload("res://scripts/audio_manager.gd")
const PATH := "res://assets/sound/place/"
const OF_PLACE := {
	"Hill fort": "jungle", "Pahadi Hills": "jungle", "Waterfall": "jungle", "Lake": "jungle", "Dam": "jungle", "Jungle reserve": "jungle",
	"Port Bandar": "factory", "Farmland": "field", "Old City": "old_city", "Suryanagar": "city", "Stadium": "city", "Beach island": "",
	"Industrial area": "factory", "Airport": "field", "Runway": "field", "Wetlands": "field", "Fishing village": "", "Southern islands": "jungle",
	"Lighthouse": "", "Sea": "", "Island road": "field",
}
const QUIET := -50.0
## Buildings that are heard now and then: sound, seconds between, how far away they may be
const CALLS := {"red_temple": ["temple_bell", 45.0, 140.0], "temple_tower": ["temple_bell", 60.0, 140.0], "cargo_ship": ["ship_horn", 70.0, 400.0], "shop_house": ["cycle_bell", 26.0, 45.0]}
const FLOORS := ["grass", "sand", "grass", "soil", "hard", "grass", "soil", "soil", "hard", "hard", "hard", "hard", "grass", "grass", "grass", "wet"]  ## in the order of SURFACES in scripts/world/island.py

var mood := "sunny"
var _game: Node3D
var _sounds: Node
var _beds := {}  # file -> player
var _goals := {}  # file -> dB
var _callers := []  # [place, sound, seconds, reach]
var _rivers := PackedVector3Array()
var _thunder := 8.0
var _call := 12.0
var _tick := 0.0


func build(game: Node3D, sounds: Node) -> void:
	_game = game
	_sounds = sounds
	var island: Node3D = game.island
	for i in int(island.data.houses):
		var kind: String = island.data.kinds[int(island._built[i * 5])]
		if CALLS.has(kind):
			_callers.append([Vector3(island._built[i * 5 + 1], island._built[i * 5 + 2] + 5.0, island._built[i * 5 + 3])] + CALLS[kind])
	for river: Dictionary in island.data.rivers:
		for i in range(0, river.line.size(), 9):  # every third point, about ten metres
			_rivers.append(Vector3(river.line[i], river.line[i + 1], river.line[i + 2]))


func _process(delta: float) -> void:
	if _game == null or _game.loading < 1.0:
		return
	_tick -= delta
	if _tick <= 0.0:
		_tick = 0.5
		_listen()
	for file: String in _beds:
		var player: AudioStreamPlayer = _beds[file]
		var goal: float = _goals.get(file, QUIET)
		player.volume_db = move_toward(player.volume_db, goal, delta * 14.0)
		if player.volume_db <= QUIET and player.playing:
			player.stop()
			player.stream = null
	if mood == "monsoon":
		_thunder -= delta
		if _thunder <= 0.0:
			_thunder = randf_range(14.0, 34.0)
			_sounds.play("thunder", Vector3.INF, randf_range(0.0, 9.0))
	_call -= delta
	if _call <= 0.0:
		_call = 4.0
		_call_out()


func _listen() -> void:
	var at := _at()
	_goals.clear()
	var bed: String = OF_PLACE.get(_game.island.place(at), "field")
	if bed != "":
		# At night the birds sleep and the streets empty, in the rain everybody is inside
		_goals[bed] = {"sunny": 0.0, "night": QUIET if bed in ["jungle", "field"] else -9.0, "monsoon": -10.0}[mood]
	if mood == "night":
		_goals["night"] = -5.0 if bed in ["city", "factory"] else 0.0
	elif mood == "monsoon":
		_goals["rain"] = 0.0
	var wet := 0
	var near := 200.0
	for reach: float in [15.0, 45.0, 90.0, 150.0]:
		for i in 8:
			var p := at + Vector3.FORWARD.rotated(Vector3.UP, i * TAU / 8.0) * reach
			if _game.island.height(p.x, p.z) < _game.island.sea - 0.2:
				wet += 1
				near = minf(near, reach)
	if wet >= 7:  # fewer is a river or a pool
		_goals["sea"] = lerpf(0.0, -20.0, clampf((near + maxf(0.0, at.y - 10.0)) / 150.0, 0.0, 1.0))
	var river := 90.0
	for p in _rivers:
		river = minf(river, p.distance_to(at))
	if river < 80.0:
		_goals["stream"] = lerpf(2.0, -26.0, clampf((river - 8.0) / 72.0, 0.0, 1.0))
	for file: String in _goals:
		if _goals[file] > QUIET:
			_open(file)


func _open(file: String) -> void:
	if not _beds.has(file):
		var player := AudioStreamPlayer.new()
		player.bus = &"Places"
		player.volume_db = QUIET + 0.1
		add_child(player)
		_beds[file] = player
	var bed: AudioStreamPlayer = _beds[file]
	if bed.stream != null:
		return
	var path := PATH + file + ".ogg"
	match ResourceLoader.load_threaded_get_status(path):
		ResourceLoader.THREAD_LOAD_LOADED:
			var air := ResourceLoader.load_threaded_get(path) as AudioStreamOggVorbis
			Sounds.set_loop(air)
			bed.stream = air
			bed.volume_db = QUIET + 0.1
			bed.play(randf_range(Sounds.LEAD, air.get_length() - 2.0))
		ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			ResourceLoader.load_threaded_request(path)


func _call_out() -> void:
	var at := _at()
	for caller: Array in _callers:
		var far := at.distance_to(caller[0])
		if far < caller[3] and randf() < 4.0 / caller[2] and not (mood == "night" and caller[1] == "cycle_bell"):
			_sounds.play(caller[1], caller[0])
			return  # one at a time


func _at() -> Vector3:
	var actor: Node3D = _game.active_vehicle if _game.active_vehicle != null else _game.player
	return actor.global_position


## What a foot stands on here.
func floor_at(at: Vector3) -> String:
	if _game == null:
		return "hard"
	var island: Node3D = _game.island
	if at.y < island.sea + 0.1:
		return "wet"
	var built: bool = at.y > island.height(at.x, at.z) + 0.03  # roads, paths and floors lie a little over the ground
	var under := "hard" if built else str(FLOORS[mini(island._ground_kind(at), FLOORS.size() - 1)])
	return "wet" if mood == "monsoon" and under != "grass" else under
