extends Node
## Fast zero-stutter Sunny / Monsoon / Night weather & Low/Med/High quality presets.

signal weather_changed(mood: String)
signal quality_changed(level: int)

const VIEW := [1500.0, 2600.0, 4200.0]  ## metres, for Low, Medium and High
const AIR_VIEW := [950.0, 1500.0, 2400.0]
const MOODS := ["sunny", "monsoon", "night"]

const SECOND_PASS := {"sunny": 0.23, "monsoon": 0.32, "night": 0.60}  ## measured on the start square, so that Low, Medium and High are equally bright
var current_mood := "sunny"
var current_quality := 0
var _sunshine := 1.32

var world_env: WorldEnvironment
var sun: DirectionalLight3D
var rain_particles: CPUParticles3D
var splash_particles: CPUParticles3D
var grass_batches: Array[MultiMeshInstance3D] = []
var camera_ref: Camera3D

var _sky_mat: ShaderMaterial
var _env: Environment
var _air := 0.0  ## 0 on the ground, 1 for a bird in the air
var auto_enabled := true
var _cycle_time := 0.0
var _blend_tick := 0.0
var _last_stage := -1
var _blend_from: Dictionary = {}
var _blend_to: Dictionary = {}
const AUTO_STAGES := ["morning", "noon", "evening", "night", "monsoon"]
const STAGE_SECONDS := 108.0
const BLEND_SECONDS := 24.0


func setup(env_node: WorldEnvironment, sun_node: DirectionalLight3D, cam: Camera3D) -> void:
	world_env = env_node
	sun = sun_node
	camera_ref = cam

	_env = Environment.new()
	_sky_mat = ShaderMaterial.new()
	_sky_mat.shader = preload("res://assets/island/EveningSky.gdshader")
	var sky := Sky.new()
	_sky_mat.set_shader_parameter("puffs", _cloud_noise())
	sky.sky_material = _sky_mat
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR  # no copy of the moving sky is made for light
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_exposure = 0.94
	_env.fog_enabled = true
	_env.fog_mode = Environment.FOG_MODE_DEPTH
	_env.fog_density = 1.0
	_env.fog_sky_affect = 0.0
	world_env.environment = _env

	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # rain follows the camera every frame
	_build_rain_vfx()
	apply_quality(current_quality)
	apply_weather(current_mood)


## One small noise picture that joins with itself. The sky shader makes its clouds from it.
func _cloud_noise() -> NoiseTexture2D:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = 0.018
	noise.fractal_octaves = 4
	var picture := NoiseTexture2D.new()
	picture.width = 256
	picture.height = 256
	picture.seamless = true
	picture.noise = noise
	return picture


func _build_rain_vfx() -> void:
	rain_particles = CPUParticles3D.new()
	rain_particles.name = "MonsoonRain"
	rain_particles.emitting = false
	rain_particles.amount = 180
	rain_particles.lifetime = 0.72
	rain_particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	rain_particles.emission_box_extents = Vector3(16.0, 2.0, 16.0)
	rain_particles.direction = Vector3(0.08, -1.0, 0.04)
	rain_particles.spread = 3.0
	rain_particles.gravity = Vector3(0.0, -28.0, 0.0)
	rain_particles.initial_velocity_min = 18.0
	rain_particles.initial_velocity_max = 22.0
	rain_particles.local_coords = false
	var drop := BoxMesh.new()
	drop.size = Vector3(0.018, 0.52, 0.018)
	var drop_mat := StandardMaterial3D.new()
	drop_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	drop_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	drop_mat.albedo_color = Color(0.76, 0.86, 0.96, 0.42)
	drop.material = drop_mat
	rain_particles.mesh = drop
	add_child(rain_particles)

	splash_particles = CPUParticles3D.new()
	splash_particles.name = "MonsoonSplashes"
	splash_particles.emitting = false
	splash_particles.amount = 48
	splash_particles.lifetime = 0.25
	splash_particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	splash_particles.emission_box_extents = Vector3(12.0, 0.1, 12.0)
	splash_particles.gravity = Vector3.ZERO
	var ring := CylinderMesh.new()
	ring.top_radius = 0.14
	ring.bottom_radius = 0.14
	ring.height = 0.01
	ring.radial_segments = 8
	var rmat := StandardMaterial3D.new()
	rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rmat.albedo_color = Color(0.82, 0.90, 0.98, 0.28)
	ring.material = rmat
	splash_particles.mesh = ring
	add_child(splash_particles)


func _process(_delta: float) -> void:
	if auto_enabled:
		_cycle_time = fmod(_cycle_time + _delta, STAGE_SECONDS * AUTO_STAGES.size())
		_blend_tick += _delta
		var stage := int(_cycle_time / STAGE_SECONDS)
		if stage != _last_stage or _blend_tick >= 0.25:
			_last_stage = stage
			_blend_tick = 0.0
			_apply_auto_stage(stage, fmod(_cycle_time, STAGE_SECONDS))
	if camera_ref == null or rain_particles == null:
		return
	if rain_particles.emitting:
		var cp := camera_ref.global_position
		rain_particles.global_position = Vector3(cp.x, cp.y + 10.0, cp.z)
		splash_particles.global_position = Vector3(cp.x, cp.y - 2.0, cp.z)


func cycle_weather() -> String:
	auto_enabled = false
	var idx := MOODS.find(current_mood)
	var next_mood: String = MOODS[(idx + 1) % MOODS.size()]
	apply_weather(next_mood)
	return next_mood


func apply_weather(mood: String) -> void:
	if not (mood in MOODS):
		mood = "sunny"
	current_mood = mood

	match mood:
		"sunny":
			_set_sky(Color(0.13, 0.42, 0.80), Color(0.96, 0.80, 0.62), Color(0.70, 0.74, 0.72), Color(1.0, 0.91, 0.78), 0.95, 1.0)
			sun.rotation_degrees = Vector3(-24.0, 34.0, 0.0)
			sun.light_color = Color(1.0, 0.78, 0.50)
			_sunshine = 1.82
			_env.ambient_light_color = Color(0.56, 0.66, 0.80)
			_env.ambient_light_energy = 0.74
			_env.fog_light_color = Color(0.70, 0.74, 0.72)
			RenderingServer.global_shader_parameter_set("monsoon_wetness", 0.0)
			RenderingServer.global_shader_parameter_set("monsoon_night", 0.0)
			_set_rain(false)
		"monsoon":
			_set_sky(Color(0.22, 0.29, 0.37), Color(0.53, 0.59, 0.63), Color(0.39, 0.47, 0.49), Color(0.69, 0.73, 0.75), 0.85, 0.0)
			sun.rotation_degrees = Vector3(-62.0, -25.0, 0.0)
			sun.light_color = Color(0.80, 0.86, 0.94)
			_sunshine = 0.95
			_env.ambient_light_color = Color(0.52, 0.61, 0.70)
			_env.ambient_light_energy = 0.90
			_env.fog_light_color = Color(0.54, 0.61, 0.66)
			RenderingServer.global_shader_parameter_set("monsoon_wetness", 1.0)
			RenderingServer.global_shader_parameter_set("monsoon_night", 0.2)
			_set_rain(true)
		"night":
			_set_sky(Color(0.025, 0.045, 0.11), Color(0.10, 0.16, 0.27), Color(0.06, 0.10, 0.17), Color(0.18, 0.22, 0.34), 0.18, 0.0)
			sun.rotation_degrees = Vector3(-35.0, -140.0, 0.0)
			sun.light_color = Color(0.60, 0.72, 0.98)
			_sunshine = 0.55
			_env.ambient_light_color = Color(0.22, 0.29, 0.46)
			_env.ambient_light_energy = 0.70
			_env.fog_light_color = Color(0.09, 0.14, 0.25)
			RenderingServer.global_shader_parameter_set("monsoon_wetness", 0.25)
			RenderingServer.global_shader_parameter_set("monsoon_night", 1.0)
			_set_rain(false)

	_set_sunshine()
	_set_haze()
	weather_changed.emit(mood)


func select_weather(mood: String) -> void:
	if mood == "auto":
		auto_enabled = true
		_last_stage = -1
		return
	auto_enabled = false
	apply_weather(mood)


func _apply_auto_stage(stage: int, elapsed: float) -> void:
	var mood: String = AUTO_STAGES[stage]
	var base := "sunny" if stage < 3 else mood
	if current_mood != base:
		_blend_from = _light_state()
		apply_weather(base)
		_blend_to = _light_state()
		_apply_light_state(_blend_from)
	# Reuse the same sun and sky. Only their uniforms and light properties change.
	if stage < 3:
		var angle: float = [-16.0, -58.0, -24.0][stage]
		var warmth: Color = [Color(1.0, 0.86, 0.68), Color(1.0, 0.96, 0.84), Color(1.0, 0.82, 0.60)][stage]
		var edge: Color = [Color(0.93, 0.83, 0.72), Color(0.76, 0.87, 0.95), Color(0.96, 0.80, 0.62)][stage]
		var next_stage := (stage + 1) % AUTO_STAGES.size()
		var t := smoothstep(0.0, BLEND_SECONDS, max(0.0, elapsed - STAGE_SECONDS + BLEND_SECONDS))
		if next_stage < 3:
			angle = lerpf(angle, [-16.0, -58.0, -24.0][next_stage], t)
			warmth = warmth.lerp([Color(1.0, 0.86, 0.68), Color(1.0, 0.96, 0.84), Color(1.0, 0.82, 0.60)][next_stage], t)
			edge = edge.lerp([Color(0.93, 0.83, 0.72), Color(0.76, 0.87, 0.95), Color(0.96, 0.80, 0.62)][next_stage], t)
		sun.rotation_degrees.x = angle
		sun.light_color = warmth
		_sky_mat.set_shader_parameter("horizon", Vector3(edge.r, edge.g, edge.b))
		# Far land fades into a cooler shade of the horizon, so there is no hard band between them.
		var haze: Color = edge.lerp(Color(0.52, 0.70, 0.86), 0.35)
		_env.fog_light_color = haze
		_sky_mat.set_shader_parameter("lower", Vector3(haze.r, haze.g, haze.b))
	if not _blend_from.is_empty() and elapsed < BLEND_SECONDS:
		var blend := smoothstep(0.0, BLEND_SECONDS, elapsed)
		var state: Dictionary = {}
		for key in _blend_to:
			state[key] = lerp(_blend_from[key], _blend_to[key], blend)
		_apply_light_state(state)
	elif elapsed >= BLEND_SECONDS:
		_blend_from.clear()


func _light_state() -> Dictionary:
	return {
		"rotation": sun.rotation_degrees, "sun_color": sun.light_color,
		"sun_energy": sun.light_energy, "ambient": _env.ambient_light_color,
		"ambient_energy": _env.ambient_light_energy, "fog": _env.fog_light_color,
		"top": _sky_mat.get_shader_parameter("zenith"),
		"edge": _sky_mat.get_shader_parameter("horizon"),
		"lower": _sky_mat.get_shader_parameter("lower"),
		"cloud": _sky_mat.get_shader_parameter("cloud_color"),
		"cloud_amount": _sky_mat.get_shader_parameter("cloud_amount"),
		"glow": _sky_mat.get_shader_parameter("sun_glow")
	}


func _apply_light_state(state: Dictionary) -> void:
	sun.rotation_degrees = state.rotation
	sun.light_color = state.sun_color
	sun.light_energy = state.sun_energy
	_env.ambient_light_color = state.ambient
	_env.ambient_light_energy = state.ambient_energy
	_env.fog_light_color = state.fog
	_sky_mat.set_shader_parameter("zenith", state.top)
	_sky_mat.set_shader_parameter("horizon", state.edge)
	_sky_mat.set_shader_parameter("lower", state.lower)
	_sky_mat.set_shader_parameter("cloud_color", state.cloud)
	_sky_mat.set_shader_parameter("cloud_amount", state.cloud_amount)
	_sky_mat.set_shader_parameter("sun_glow", state.glow)


func _set_sky(top: Color, edge: Color, ground: Color, cloud: Color, amount: float, glow: float) -> void:
	_sky_mat.set_shader_parameter("zenith", Vector3(top.r, top.g, top.b))
	_sky_mat.set_shader_parameter("horizon", Vector3(edge.r, edge.g, edge.b))
	_sky_mat.set_shader_parameter("lower", Vector3(ground.r, ground.g, ground.b))
	_sky_mat.set_shader_parameter("cloud_color", Vector3(cloud.r, cloud.g, cloud.b))
	_sky_mat.set_shader_parameter("cloud_amount", amount)
	_sky_mat.set_shader_parameter("sun_glow", glow)


## A bird sees much more land at once and moves fast. The haze comes closer while it flies, so the phone draws
## less and everything that is still loading stays hidden.
func set_air(amount: float) -> void:
	if amount != _air:
		_air = amount
		_set_haze()


## Far land fades into the air before the view ends, so nothing pops up at its edge.
func _set_haze() -> void:
	camera_ref.far = lerpf(VIEW[current_quality], AIR_VIEW[current_quality], _air)
	var end := camera_ref.far * (0.58 if current_mood == "monsoon" else 0.88)
	_env.fog_depth_begin = end * lerpf(0.34, 0.40, _air)  # near land keeps its full colour
	_env.fog_depth_end = end
	_env.fog_depth_curve = 1.4


func _set_rain(enabled: bool) -> void:
	if rain_particles != null:
		rain_particles.emitting = enabled
		rain_particles.visible = enabled
	if splash_particles != null:
		var sp_on := enabled and current_quality >= 1
		splash_particles.emitting = sp_on
		splash_particles.visible = sp_on


## A sun with real shadows is drawn in a second pass and added to the finished picture, where the same strength comes out far brighter.
func _set_sunshine() -> void:
	sun.light_energy = _sunshine * (SECOND_PASS[current_mood] if sun.shadow_enabled else 1.0)


func apply_quality(level: int) -> void:
	current_quality = level if level in [0, 1, 2] else 0
	if sun != null:
		sun.shadow_enabled = current_quality >= 1
		_set_sunshine()
		if current_quality == 1:
			sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
			sun.directional_shadow_max_distance = 62.0
		elif current_quality == 2:
			sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
			sun.directional_shadow_max_distance = 75.0
	if rain_particles != null:
		rain_particles.amount = 100 if current_quality == 0 else 200
	if splash_particles != null:
		splash_particles.emitting = (current_mood == "monsoon" and current_quality >= 1)
	if camera_ref != null:
		_set_haze()
	for g in grass_batches:
		if is_instance_valid(g) and g.multimesh != null:
			g.multimesh.visible_instance_count = -1
			g.visibility_range_end = 16.0 if current_quality == 0 else (34.0 if current_quality == 1 else 64.0)
	_set_haze()
	quality_changed.emit(current_quality)
