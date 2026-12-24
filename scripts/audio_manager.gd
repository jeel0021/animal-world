extends Node
## Plays every sound. Sounds are made by scripts/sound, see doc/sound.md.
## What happens to the player is heard at both ears. What happens to others is heard from where they are.

const Engines := preload("res://scripts/engine_sound.gd")
const Music := preload("res://scripts/music.gd")
const Places := preload("res://scripts/place_sound.gd")

const PATH := "res://assets/sound/"
## key: file, number of takes, volume in dB, how far it carries in metres
const SOUNDS := {
	"step_hard": ["step/hard_", 4, -3.0, 14.0], "step_grass": ["step/grass_", 4, -3.0, 14.0], "step_soil": ["step/soil_", 4, -3.0, 14.0],
	"step_sand": ["step/sand_", 4, -3.0, 14.0], "step_wet": ["step/wet_", 4, -3.0, 14.0],
	"jump": ["act/jump_", 2, 0.0, 16.0], "land": ["act/land_", 3, -2.0, 20.0], "grab": ["act/grab_", 2, -1.0, 16.0],
	"swing": ["act/swing_", 3, -1.0, 16.0], "punch": ["act/punch_", 3, -3.0, 32.0], "heavy": ["act/heavy_", 2, -2.0, 38.0],
	"block": ["act/block_", 3, -2.0, 30.0], "wing": ["act/wing_", 3, -4.0, 20.0], "power": ["act/power", 0, -2.0, 45.0],
	"crash": ["act/crash_", 3, -2.0, 60.0], "crate": ["act/crate_", 2, -3.0, 35.0], "splash": ["act/splash_", 2, -2.0, 30.0],
	"wrench": ["act/wrench", 0, 0.0, 20.0], "door": ["act/door", 0, 0.0, 20.0],
	"tap": ["ui/tap", 0, 0.0, 0.0], "open": ["ui/open", 0, 0.0, 0.0], "close": ["ui/close", 0, 0.0, 0.0],
	"point": ["ui/point", 0, -2.0, 0.0], "stunt": ["ui/stunt", 0, -1.0, 0.0],
	"horn_bike": ["vehicle/horn_bike", 0, -2.0, 70.0], "horn_auto": ["vehicle/horn_auto", 0, -2.0, 70.0],
	"horn_car": ["vehicle/horn_car", 0, -2.0, 80.0], "horn_truck": ["vehicle/horn_truck", 0, -2.0, 110.0],
	"temple_bell": ["place/temple_bell", 0, 0.0, 140.0], "cycle_bell": ["place/cycle_bell", 0, -2.0, 45.0],
	"ship_horn": ["place/ship_horn", 0, 2.0, 420.0], "thunder": ["place/thunder_", 3, -3.0, 0.0],
}
const BLOWS := ["punch", "heavy", "block"]
const MENU := ["tap", "open", "close", "point", "stunt"]  ## also heard while the game is paused
const VOICES := 8  ## sounds at once, for each of the two kinds

var music := Music.new()
var places := Places.new()
var engines := Engines.new()
var _takes := {}  # key -> streams
var _last := {}  # key -> take played last
var _near: Array[AudioStreamPlayer] = []
var _far: Array[AudioStreamPlayer3D] = []
var _menu: AudioStreamPlayer
var _started := {}  # player -> when, so the oldest gives way
var _game: Node3D


func _init() -> void:
	process_mode = PROCESS_MODE_ALWAYS


func _ready() -> void:
	for key: String in SOUNDS:
		var entry: Array = SOUNDS[key]
		var takes: Array[AudioStream] = []
		for i in maxi(1, entry[1]):
			takes.append(stream(entry[0] + (str(i) if entry[1] else ""), false))
		_takes[key] = takes
	var world := Node3D.new()
	world.process_mode = PROCESS_MODE_PAUSABLE  # the world is silent behind a menu
	add_child(world)
	for i in VOICES:
		var close := AudioStreamPlayer.new()
		close.bus = &"Sound"
		world.add_child(close)
		_near.append(close)
		var away := AudioStreamPlayer3D.new()
		away.bus = &"Sound"
		away.attenuation_filter_cutoff_hz = 20500.0  # no filter for every voice, it costs too much on a cheap phone
		world.add_child(away)
		_far.append(away)
	_menu = AudioStreamPlayer.new()
	_menu.bus = &"Sound"
	_menu.max_polyphony = 3
	add_child(_menu)
	add_child(music)
	world.add_child(places)
	world.add_child(engines)


## Called when the world is built.
func follow(game: Node3D) -> void:
	_game = game
	music.game = game
	places.build(game, self)
	engines.game = game


## A file as a stream. A loop is written longer on both sides, and the engine jumps at the exact sample. See scripts/sound/kit.py.
static func stream(file: String, loop: bool) -> AudioStream:
	var path := PATH + file
	var ogg := path + ".ogg"
	if ResourceLoader.exists(ogg):
		var long := load(ogg) as AudioStreamOggVorbis
		if loop:
			set_loop(long)
		return long
	var short := load(path + ".wav") as AudioStreamWAV
	if loop:
		short.loop_mode = AudioStreamWAV.LOOP_FORWARD
		short.loop_begin = 0
		short.loop_end = roundi(short.get_length() * short.mix_rate)
	return short


const LEAD := 0.1  ## seconds before a packed loop starts. Play it from here

static func set_loop(long: AudioStreamOggVorbis) -> void:
	long.loop = true
	long.loop_offset = LEAD
	long.beat_count = 1
	long.bpm = 60.0 * 44100.0 / (roundf((long.get_length() - LEAD) * 44100.0) + 0.25)


## at: where it happens, or nothing for the player's own sounds. softer: dB less.
func play(key: String, at := Vector3.INF, softer := 0.0) -> void:
	var entry: Array = SOUNDS[key]
	var takes: Array = _takes[key]
	if key in BLOWS and _game != null and at.distance_squared_to(_game.player.global_position) < 81.0:
		music.fought()
	var pick := 0
	if takes.size() > 1:
		pick = (int(_last.get(key, 0)) + randi_range(1, takes.size() - 1)) % takes.size()  # never the same twice in a row
		_last[key] = pick
	var player: Node
	if key in MENU:
		player = _menu
	elif at == Vector3.INF:
		player = _free(_near)
	elif _game != null and _game.active_vehicle == null and at.distance_squared_to(_game.player.global_position) < 0.01:
		player = _free(_near)
	else:
		if at.distance_to(_ear()) > entry[3]:
			return
		player = _free(_far)
		player.position = at
		player.max_distance = entry[3]
		player.unit_size = entry[3] * 0.16
	player.stream = takes[pick]
	player.volume_db = entry[2] - softer
	player.pitch_scale = 1.0 if key in MENU or key.begins_with("horn") else randf_range(0.95, 1.06)
	player.play()
	_started[player] = Time.get_ticks_msec()


func _ear() -> Vector3:
	var camera := get_viewport().get_camera_3d()
	return camera.global_position if camera != null else Vector3.ZERO


func _free(players: Array) -> Node:
	var oldest: Node = players[0]
	for player: Node in players:
		if not player.playing:
			return player
		if _started.get(player, 0) < _started.get(oldest, 0):
			oldest = player
	return oldest


## The step for what is under the feet. A run is louder than a walk.
func step(at: Vector3, speed: float) -> void:
	play("step_" + places.floor_at(at), at, clampf(6.0 - speed, 0.0, 5.0))


func set_weather(mood: String) -> void:
	places.mood = mood
	music.night = mood == "night"


func set_music(on: bool) -> void:
	_mute(&"Music", not on)


func set_sound(on: bool) -> void:
	_mute(&"Sound", not on)


func _mute(bus: StringName, off: bool) -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index(bus), off)


## Stops everything, for tests that close the game.
func silence() -> void:
	for player: Node in find_children("*", "AudioStreamPlayer", true, false) + find_children("*", "AudioStreamPlayer3D", true, false):
		player.stop()
