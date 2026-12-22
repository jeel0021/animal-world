extends Node
## Adaptive 3D pixel budget + crisp anti-aliasing (keeps edges smooth without tanking GPU).

# Low ~960x540 (520k px), Med ~1160x653 (760k px), High ~1280x720 (921.6k px).
const PIXELS := [520000.0, 760000.0, 921600.0]
const MIN_SCALE := [0.64, 0.72, 0.80]
var _level := 0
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
	_reset()
	_resize()


func set_playing(playing: bool) -> void:
	Engine.max_fps = 60 if playing else 30
	if Engine.has_singleton("JungleCityHost"):
		Engine.get_singleton("JungleCityHost").call("setTargetFrameRate", Engine.max_fps)
	set_process(playing)
	_reset()


func _reset() -> void:
	_stable = 0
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
	_stable = _stable + 1 if fps >= 56.0 else 0
	if fps < 48.0:
		_factor = maxf(0.72, _factor - 0.1)
	elif _stable >= 4:
		_factor = minf(1.0, _factor + 0.1)
		_stable = 0
	if previous != _factor:
		_resize()
