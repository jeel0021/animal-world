extends Node
## Pooled procedural audio manager for ambience, vehicles, and UI/action SFX.

var _ambience: AudioStreamPlayer
var _engine: AudioStreamPlayer
var _rocket: AudioStreamPlayer
var _wind: AudioStreamPlayer
var _skid: AudioStreamPlayer
var _sfx_pool: Array[AudioStreamPlayer] = []
var _sfx_idx := 0

var _streams: Dictionary = {}
var _active_weather := ""
var _thunder_timer := 6.0


func _ready() -> void:
	_ambience = _make_player(-12.0)
	_engine = _make_player(-10.0)
	_rocket = _make_player(-6.0)
	_wind = _make_player(-30.0)
	_skid = _make_player(-14.0)
	for i in range(6):
		_sfx_pool.append(_make_player(-6.0))

	_load("sunny", "res://assets/audio_ambience/sunny_ambience.wav", true)
	_load("monsoon", "res://assets/audio_ambience/monsoon_rain.wav", true)
	_load("thunder", "res://assets/audio_ambience/thunder.wav", false)
	_load("night", "res://assets/audio_ambience/night_crickets.wav", true)

	_load("bike_engine", "res://assets/audio_vehicles/bike_engine.wav", true)
	_load("auto_engine", "res://assets/audio_vehicles/auto_engine.wav", true)
	_load("bike_horn", "res://assets/audio_vehicles/bike_horn.wav", false)
	_load("auto_horn", "res://assets/audio_vehicles/auto_horn.wav", false)
	_load("rocket_loop", "res://assets/audio_vehicles/rocket_loop.wav", true)
	_load("skid", "res://assets/audio_vehicles/skid.wav", true)
	_load("crash", "res://assets/audio_vehicles/crash.wav", false)

	_load("step_dry", "res://assets/audio_ui_sfx/footstep_dry.wav", false)
	_load("step_wet", "res://assets/audio_ui_sfx/footstep_wet.wav", false)
	_load("jump", "res://assets/audio_ui_sfx/jump.wav", false)
	_load("land", "res://assets/audio_ui_sfx/land.wav", false)
	_load("ui_tap", "res://assets/audio_ui_sfx/ui_tap.wav", false)
	_load("wrench", "res://assets/audio_ui_sfx/wrench_clank.wav", false)
	_load("stunt", "res://assets/audio_ui_sfx/stunt_ding.wav", false)
	_load("crate", "res://assets/audio_ui_sfx/crate_break.wav", false)
	_load("swing", "res://assets/audio_ui_sfx/swing.wav", false)
	_load("punch", "res://assets/audio_ui_sfx/punch.wav", false)
	_load("block", "res://assets/audio_ui_sfx/block.wav", false)
	_load("roar", "res://assets/audio_ui_sfx/roar.wav", false)


func _make_player(vol_db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.volume_db = vol_db
	add_child(p)
	return p


func _load(key: String, path: String, loop: bool) -> void:
	if not ResourceLoader.exists(path):
		return
	var s := load(path) as AudioStream
	if s == null:
		return
	if s is AudioStreamWAV and loop:
		var wav := s as AudioStreamWAV
		wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
		wav.loop_begin = 0
		wav.loop_end = int(wav.get_length() * wav.mix_rate)
	_streams[key] = s


func _process(delta: float) -> void:
	if _active_weather == "monsoon":
		_thunder_timer -= delta
		if _thunder_timer <= 0.0:
			play_sfx("thunder", -11.0, randf_range(0.85, 1.12))
			_thunder_timer = randf_range(10.0, 22.0)


func set_weather(mood: String) -> void:
	if _active_weather == mood:
		return
	_active_weather = mood
	var s: AudioStream = _streams.get(mood)
	if s != null:
		_ambience.stream = s
		_ambience.volume_db = -11.0 if mood == "monsoon" else -16.0
		_ambience.play()
	_thunder_timer = randf_range(5.0, 12.0)


## The soft hiss under the rain, pitched down as air rushes past the wings.
func wind(speed: float) -> void:
	if speed < 4.0:
		_wind.stop()
		return
	if not _wind.playing:
		_wind.stream = _streams.get("monsoon")
		if _wind.stream != null:
			_wind.play()
	_wind.pitch_scale = 0.55 + speed * 0.012
	_wind.volume_db = -38.0 + speed * 0.65


func stop_vehicle() -> void:
	for player in [_engine, _rocket, _skid]:
		player.stop()


## vehicle: its line in scripts/vehicles.gd. effort: 0 standing, 1 at top speed.
func drive_vehicle(vehicle: Dictionary, effort: float, boosting: bool, skidding: bool) -> void:
	var sound: AudioStream = _streams.get(vehicle.engine)
	if _engine.stream != sound:
		_engine.stream = sound
	if sound != null and not _engine.playing:
		_engine.play()
	_engine.pitch_scale = clampf(0.75 + effort * 1.45, 0.72, 2.35) * vehicle.pitch
	_engine.volume_db = lerpf(-16.0, -7.0, clampf(effort, 0.0, 1.0))

	if boosting:
		if _rocket.stream != _streams.get("rocket_loop"):
			_rocket.stream = _streams.get("rocket_loop")
		if _rocket.stream != null and not _rocket.playing:
			_rocket.play()
	elif _rocket.playing:
		_rocket.stop()

	if skidding:
		if _skid.stream != _streams.get("skid"):
			_skid.stream = _streams.get("skid")
		if _skid.stream != null and not _skid.playing:
			_skid.play()
	elif _skid.playing:
		_skid.stop()


func play_sfx(key: String, vol_db: float = -6.0, pitch: float = 1.0) -> void:
	var s: AudioStream = _streams.get(key)
	if s == null or _sfx_pool.is_empty():
		return
	var p := _sfx_pool[_sfx_idx % _sfx_pool.size()]
	_sfx_idx += 1
	p.stream = s
	p.volume_db = vol_db
	p.pitch_scale = pitch
	p.play()
