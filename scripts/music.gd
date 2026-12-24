extends Node
## Chooses the music. Each part of the island has its own piece, which rests now and then so the place itself is heard.
## Driving far, a chase and a fight have theirs and come in at once.

const Sounds := preload("res://scripts/audio_manager.gd")
const PATH := "res://assets/sound/music/"
const OF_PLACE := {
	"Hill fort": "jungle", "Pahadi Hills": "jungle", "Waterfall": "jungle", "Lake": "jungle", "Dam": "jungle", "Jungle reserve": "jungle",
	"Port Bandar": "coast", "Farmland": "old_city", "Old City": "old_city", "Suryanagar": "city", "Stadium": "city", "Beach island": "coast",
	"Industrial area": "factory", "Airport": "city", "Runway": "city", "Wetlands": "jungle", "Fishing village": "coast",
	"Southern islands": "coast", "Lighthouse": "coast", "Sea": "coast",
}
const TURNS := 2  ## a piece plays this often, then rests
const REST := Vector2(40.0, 75.0)
const LOUD := {"chase": 0.0, "fight": 0.0, "drive": -1.5}
const QUIET := -60.0
const FAST := 9.0  ## m/s
const FIGHT := 7.0  ## seconds a fight goes on after the last blow

var game: Node3D
var night := false
var now := ""  ## the piece that plays, or nothing
var _place := "jungle"
var _players: Array[AudioStreamPlayer] = []
var _on := 0
var _ending: AudioStreamPlayer
var _level: Array[float] = [QUIET, QUIET]
var _goal: Array[float] = [QUIET, QUIET]
var _pace: Array[float] = [20.0, 20.0]  # dB in a second
var _loading := ""
var _rest := 4.0
var _left := 0.0  # seconds this piece still plays
var _fast := 0.0
var _fight := 0.0
var _chase := 0.0
var _low := 0.0  # dB the music steps back
var _tick := 0.0


func _ready() -> void:
	for i in 2:
		var player := AudioStreamPlayer.new()
		player.bus = &"Music"
		add_child(player)
		_players.append(player)
	_ending = AudioStreamPlayer.new()
	_ending.bus = &"Music"
	add_child(_ending)


## A blow landed near the player.
func fought() -> void:
	_fight = FIGHT


## A short piece: start, won or lost. The rest steps back for it.
func ending(title: String) -> void:
	_ending.stream = load(PATH + title + ".ogg")
	_ending.volume_db = 1.0
	_ending.play()


func _process(delta: float) -> void:
	if game == null:
		return
	var paused := get_tree().paused
	_low = move_toward(_low, -14.0 if _ending.playing else -7.0 if paused else 0.0, delta * 24.0)
	for i in 2:
		_level[i] = move_toward(_level[i], _goal[i], delta * _pace[i])
		_players[i].volume_db = _level[i] + _low
		if _level[i] <= QUIET and _players[i].playing:
			_players[i].stop()
			_players[i].stream = null  # gives the memory back
	if _loading != "":
		_arrive()
	_tick -= delta
	if _tick <= 0.0:
		_tick = 0.25
		if not paused:
			_choose(0.25)


func _choose(delta: float) -> void:
	_fight -= delta
	var car: CharacterBody3D = game.active_vehicle
	_fast = clampf(_fast + (delta if car != null and car.get_speed_kmh() > FAST * 3.6 else -delta), 0.0, 8.0)
	_chase = 4.0 if game.police.level > 0 else _chase - delta
	var here: String = OF_PLACE.get(game.island.place(game.player.global_position if car == null else car.global_position), "")
	if here != "":
		_place = here
	var want := "night" if night else _place
	if _fast >= 5.0 or (now == "drive" and _fast > 0.0):
		want = "drive"
	if _fight > 0.0:
		want = "fight"
	if _chase > 0.0:
		want = "chase"
	var urgent := want == "chase" or want == "fight"
	if now == "" and not urgent:
		_rest -= delta
		if _rest > 0.0:
			return
	if want != now:
		if _loading == "":
			_start(want)
		return
	_left -= delta
	if _left <= 0.0 and not urgent:
		_fade(_on, QUIET, 12.0)
		now = ""
		_rest = randf_range(REST.x, REST.y)


func _start(title: String) -> void:
	_loading = title
	ResourceLoader.load_threaded_request(PATH + title + ".ogg")


func _arrive() -> void:
	var path := PATH + _loading + ".ogg"
	if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return
	var piece := ResourceLoader.load_threaded_get(path) as AudioStreamOggVorbis
	var urgent := _loading == "chase" or _loading == "fight"
	var hurry := urgent or now == "chase" or now == "fight"
	_fade(_on, QUIET, 45.0 if hurry else 15.0)
	_on = 1 - _on
	now = _loading
	_loading = ""
	Sounds.set_loop(piece)
	_left = piece.get_length() * TURNS
	_level[_on] = -6.0 if urgent else -30.0
	_fade(_on, LOUD.get(now, -3.0), 30.0 if urgent else 9.0)
	_players[_on].stream = piece
	_players[_on].volume_db = _level[_on]
	_players[_on].play(Sounds.LEAD)


func _fade(which: int, goal: float, pace: float) -> void:
	_goal[which] = goal
	_pace[which] = pace
