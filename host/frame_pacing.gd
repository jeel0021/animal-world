extends Node
## Picture rate and size. Reduce the 3D viewport internally; keep Android's SurfaceView buffer at its laid-out size.
## Scaled MSAA can leak memory in every frame on Android (Godot 4.7, issue 126228), so turn it off below full scale.
## Low aims at the highest rate the screen can show. If the phone cannot hold it, the picture first loses pixels,
## then the target falls to a steady lower rate.

const PIXELS := [400000.0, 760000.0, 921600.0]  ## Low about 940x420 on a long screen
const STRONG_PIXELS := [800000.0, 1100000.0, 1500000.0]  ## for phones with much memory
const STRONG := 5500  ## MB
const MENU_PIXELS := 1200000.0  ## the hero turntable is looked at closely
const SMALLEST := 0.5
const AIR := 0.75  ## share of the pixels while a bird flies. Speed hides it, and the phone keeps room for loading
const ROUGH := [3.0, 1.5, 1.0]  ## points a simpler version of a model may differ from the full one
const MENU_RATE := 30
const STEADY := [120, 90, 60]  ## targets to fall back to
var _level := 0
var _target := 60
var _low := 0  ## bad readings in a row
var _factor := 1.0
var _air := false
var _frames := 0
var _start := 0
var _drawing := 0  ## when the last picture began and ended, for the freeze report
var _drawn := 0
var _last := 0
var _held := {}
var _host: Object = Engine.get_singleton("JungleCityHost") if Engine.has_singleton("JungleCityHost") else null


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	RenderingServer.frame_pre_draw.connect(func() -> void: _drawing = Time.get_ticks_usec())
	RenderingServer.frame_post_draw.connect(func() -> void: _drawn = Time.get_ticks_usec())
	set_playing(false)


## Memory of the phone in MB.
func memory() -> int:
	return _host.call("memory") if _host != null else 4000


func set_quality(level: int) -> void:
	_level = level if level in [0, 1, 2] else 0
	_factor = 1.0
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED if _level == 0 else Viewport.MSAA_2X
	get_viewport().mesh_lod_threshold = ROUGH[_level]
	_target = highest() if _level == 0 else 60
	if is_processing():
		_request(_target)
	_reset()
	_resize()


func set_playing(playing: bool) -> void:
	_request(_target if playing else MENU_RATE)
	set_process(playing)
	_last = 0
	_reset()


func set_air(on: bool) -> void:
	if on != _air:
		_air = on
		_resize()


## The hero turntable is open.
func set_close_look(on: bool) -> void:
	if on:
		_ask(MENU_PIXELS)
	else:
		_resize()


func highest() -> int:
	return maxi(60, _host.call("highestRate")) if _host != null else 60


func _request(rate: int) -> void:
	Engine.max_fps = rate
	if _host != null:
		_host.call("setTargetFrameRate", rate)


func _reset() -> void:
	_low = 0
	_frames = 0
	_start = Time.get_ticks_usec()


func _resize() -> void:
	_ask((STRONG_PIXELS if memory() >= STRONG else PIXELS)[_level] * _factor * (AIR if _air else 1.0))


func _ask(pixels: float) -> void:
	var viewport := get_viewport()
	var size := get_window().size
	if size.x <= 0 or size.y <= 0:
		return
	var scale := clampf(sqrt(pixels / (size.x * size.y)), SMALLEST, 1.0)
	viewport.scaling_3d_scale = scale
	viewport.msaa_3d = Viewport.MSAA_DISABLED if scale < 0.999 else (Viewport.MSAA_DISABLED if _level == 0 else Viewport.MSAA_2X)


## One line in the log for every frame that froze: how long the scripts, the drawing and the waiting took, and what was new.
func _freeze(now: int) -> void:
	var held := {"nodes": Performance.get_monitor(Performance.OBJECT_NODE_COUNT), "things": Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT),
		"MB": roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0), "draws": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)}
	if _last > 0 and now - _last > 120000:
		var new := {}
		for key: String in held:
			new[key] = held[key] - _held.get(key, 0)
		var eye := get_viewport().get_camera_3d()
		print("FREEZE %d ms: scripts %d, drawing %d, after %d, new %s at %s" % [(now - _last) / 1000, (_drawing - _last) / 1000, (_drawn - _drawing) / 1000,
			(now - _drawn) / 1000, new, eye.global_position.round() if eye != null else Vector3.ZERO])
	_held = held
	_last = now


func _process(_delta: float) -> void:
	_frames += 1
	var now := Time.get_ticks_usec()
	_freeze(now)
	var elapsed := now - _start
	if elapsed < 2000000:
		return
	var fps := _frames * 1000000.0 / elapsed
	_start = now
	_frames = 0
	_low = _low + 1 if fps < _target * 0.8 else 0
	if _low < 3:
		return
	_low = 0  # six slow seconds: a new size costs one frame, so it changes rarely and only downwards
	if _factor > SMALLEST:
		_factor = maxf(SMALLEST, _factor - 0.2)
		_resize()
	elif _target > 60:
		_target = STEADY.filter(func(rate: int) -> bool: return rate < _target)[0]
		_request(_target)
