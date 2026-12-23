extends Node
## Picture rate and 3D pixel budget. Low aims at the highest rate the screen can show, 120 or more on a fast screen.
## If the phone cannot hold it, the picture first loses pixels, then the target falls to a steady lower rate.

# Low ~960x540 (520k px), Med ~1160x653 (760k px), High ~1280x720 (921.6k px).
const PIXELS := [520000.0, 760000.0, 921600.0]
const MIN_SCALE := [0.64, 0.72, 0.80]
const ROUGH := [3.0, 1.5, 1.0]  ## points a simpler version of a model may differ from the full one
const MENU_RATE := 30
const STEADY := [120, 90, 60]  ## targets to fall back to
var _level := 0
var _target := 60
var _low := 0  ## bad readings in a row at the smallest picture
var _factor := 1.0
var _stable := 0
var _frames := 0
var _start := 0


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	get_viewport().size_changed.connect(_resize)
	get_viewport().msaa_3d = Viewport.MSAA_2X
	set_playing(false)


func set_quality(level: int) -> void:
	_level = level if level in [0, 1, 2] else 0
	_factor = 1.0
	get_viewport().mesh_lod_threshold = ROUGH[_level]
	_target = highest() if _level == 0 else 60
	if is_processing():
		_request(_target)
	_reset()
	_resize()


func set_playing(playing: bool) -> void:
	_request(_target if playing else MENU_RATE)
	set_process(playing)
	_reset()


func highest() -> int:
	return maxi(60, Engine.get_singleton("JungleCityHost").call("highestRate")) if Engine.has_singleton("JungleCityHost") else 60


func _request(rate: int) -> void:
	Engine.max_fps = rate
	if Engine.has_singleton("JungleCityHost"):
		Engine.get_singleton("JungleCityHost").call("setTargetFrameRate", rate)


func _reset() -> void:
	_stable = 0
	_low = 0
	_frames = 0
	_start = Time.get_ticks_usec()


func _resize() -> void:
	var size := DisplayServer.window_get_size()
	var pixels := maxf(1.0, size.x * size.y)
	var target_scale := sqrt(PIXELS[_level] * _factor / pixels)
	get_viewport().scaling_3d_scale = clampf(target_scale, MIN_SCALE[_level], 1.0)


func _process(_delta: float) -> void:
	_frames += 1
	var now := Time.get_ticks_usec()
	var elapsed := now - _start
	if elapsed < 2000000:
		return
	var fps := _frames * 1000000.0 / elapsed
	_start = now
	_frames = 0
	var previous := _factor
	_stable = _stable + 1 if fps >= _target * 0.93 else 0
	if fps < _target * 0.8:
		if _factor <= 0.72:
			_low += 1
			if _low >= 5 and _target > 60:
				_target = STEADY.filter(func(rate: int) -> bool: return rate < _target)[0]
				_request(_target)
				_low = 0
		_factor = maxf(0.72, _factor - 0.1)
	elif _stable >= 4:
		_factor = minf(1.0, _factor + 0.1)
		_stable = 0
	if fps >= _target * 0.8:
		_low = 0
	if previous != _factor:
		_resize()
