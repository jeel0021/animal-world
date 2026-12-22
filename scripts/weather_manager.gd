extends Node
## Fast zero-stutter Sunny / Monsoon / Night weather & Low/Med/High quality presets.

signal weather_changed(mood: String)
signal quality_changed(level: int)

const MOODS := ["sunny", "monsoon", "night"]

var current_mood := "sunny"
var current_quality := 0

var world_env: WorldEnvironment
var sun: DirectionalLight3D
var rain_particles: CPUParticles3D
var splash_particles: CPUParticles3D
var lamp_mat: StandardMaterial3D
var headlight_mat: StandardMaterial3D
var night_lights: Array[OmniLight3D] = []
var grass_batches: Array[MultiMeshInstance3D] = []
var camera_ref: Camera3D

var _sky_mat: ProceduralSkyMaterial
var _env: Environment


func setup(env_node: WorldEnvironment, sun_node: DirectionalLight3D, cam: Camera3D) -> void:
	world_env = env_node
	sun = sun_node
	camera_ref = cam

	_env = Environment.new()
	_sky_mat = ProceduralSkyMaterial.new()
	var sky := Sky.new()
	sky.sky_material = _sky_mat
	_env.background_mode = Environment.BG_SKY
	_env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_exposure = 0.82
	_env.fog_enabled = true
	world_env.environment = _env

	if ResourceLoader.exists("res://assets/baked_shared/LampGlass.tres"):
		lamp_mat = load("res://assets/baked_shared/LampGlass.tres") as StandardMaterial3D
	if ResourceLoader.exists("res://assets/baked_shared/Headlight.tres"):
		headlight_mat = load("res://assets/baked_shared/Headlight.tres") as StandardMaterial3D

	_build_rain_vfx()
	apply_quality(current_quality)
	apply_weather(current_mood)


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
	if camera_ref == null or rain_particles == null:
		return
	if rain_particles.emitting:
		var cp := camera_ref.global_position
		rain_particles.global_position = Vector3(cp.x, cp.y + 10.0, cp.z)
		splash_particles.global_position = Vector3(cp.x, 0.04, cp.z)


func cycle_weather() -> String:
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
			_sky_mat.sky_top_color = Color(0.16, 0.44, 0.84)
			_sky_mat.sky_horizon_color = Color(0.62, 0.78, 0.90)
			_sky_mat.ground_horizon_color = Color(0.56, 0.60, 0.50)
			_sky_mat.ground_bottom_color = Color(0.24, 0.28, 0.18)
			sun.rotation_degrees = Vector3(-46.0, 34.0, 0.0)
			sun.light_color = Color(1.0, 0.94, 0.82)
			sun.light_energy = 0.92
			_env.ambient_light_color = Color(0.66, 0.76, 0.88)
			_env.ambient_light_energy = 0.32
			_env.fog_light_color = Color(0.70, 0.80, 0.88)
			_env.fog_density = 0.0012
			RenderingServer.global_shader_parameter_set("monsoon_wetness", 0.0)
			RenderingServer.global_shader_parameter_set("monsoon_night", 0.0)
			_set_rain(false)
			_set_night_lights(false)
		"monsoon":
			_sky_mat.sky_top_color = Color(0.24, 0.30, 0.37)
			_sky_mat.sky_horizon_color = Color(0.56, 0.62, 0.66)
			_sky_mat.ground_horizon_color = Color(0.42, 0.46, 0.46)
			_sky_mat.ground_bottom_color = Color(0.18, 0.22, 0.20)
			sun.rotation_degrees = Vector3(-62.0, -25.0, 0.0)
			sun.light_color = Color(0.76, 0.84, 0.94)
			sun.light_energy = 0.78
			_env.ambient_light_color = Color(0.54, 0.62, 0.68)
			_env.ambient_light_energy = 0.72
			_env.fog_light_color = Color(0.52, 0.58, 0.62)
			_env.fog_density = 0.0068
			RenderingServer.global_shader_parameter_set("monsoon_wetness", 1.0)
			RenderingServer.global_shader_parameter_set("monsoon_night", 0.2)
			_set_rain(true)
			_set_night_lights(false)
		"night":
			_sky_mat.sky_top_color = Color(0.03, 0.05, 0.13)
			_sky_mat.sky_horizon_color = Color(0.10, 0.15, 0.26)
			_sky_mat.ground_horizon_color = Color(0.07, 0.09, 0.14)
			_sky_mat.ground_bottom_color = Color(0.02, 0.03, 0.05)
			sun.rotation_degrees = Vector3(-35.0, -140.0, 0.0)
			sun.light_color = Color(0.58, 0.70, 0.96)
			sun.light_energy = 0.42
			_env.ambient_light_color = Color(0.24, 0.30, 0.46)
			_env.ambient_light_energy = 0.55
			_env.fog_light_color = Color(0.08, 0.12, 0.22)
			_env.fog_density = 0.0042
			RenderingServer.global_shader_parameter_set("monsoon_wetness", 0.25)
			RenderingServer.global_shader_parameter_set("monsoon_night", 1.0)
			_set_rain(false)
			_set_night_lights(true)

	weather_changed.emit(mood)


func _set_rain(enabled: bool) -> void:
	if rain_particles != null:
		rain_particles.emitting = enabled
		rain_particles.visible = enabled
	if splash_particles != null:
		var sp_on := enabled and current_quality >= 1
		splash_particles.emitting = sp_on
		splash_particles.visible = sp_on


func _set_night_lights(enabled: bool) -> void:
	if lamp_mat != null:
		lamp_mat.emission_energy_multiplier = 3.2 if enabled else 0.0
	if headlight_mat != null:
		headlight_mat.emission_energy_multiplier = 3.5 if enabled else 1.2
	var max_lights := 4 if current_quality == 0 else (6 if current_quality == 1 else 8)
	for i in range(night_lights.size()):
		var l := night_lights[i]
		if is_instance_valid(l):
			l.visible = enabled and (i < max_lights)


func apply_quality(level: int) -> void:
	current_quality = clampi(level, 0, 2)
	if sun != null:
		sun.shadow_enabled = current_quality >= 1
		if current_quality == 1:
			sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
			sun.directional_shadow_max_distance = 75.0
		elif current_quality == 2:
			sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
			sun.directional_shadow_max_distance = 135.0
	if rain_particles != null:
		rain_particles.amount = 140 if current_quality == 0 else (240 if current_quality == 1 else 360)
	if splash_particles != null:
		splash_particles.emitting = (current_mood == "monsoon" and current_quality >= 1)
	if camera_ref != null:
		camera_ref.far = 220.0 if current_quality == 0 else (300.0 if current_quality == 1 else 420.0)
	for g in grass_batches:
		if is_instance_valid(g) and g.multimesh != null:
			g.multimesh.visible_instance_count = -1
			g.visibility_range_end = 18.0 if current_quality == 0 else (40.0 if current_quality == 1 else 80.0)
	_set_night_lights(current_mood == "night")
	quality_changed.emit(current_quality)
