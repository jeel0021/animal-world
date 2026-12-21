# Isolated Mac inspection. Run godot --rendering-method gl_compatibility -s Sources/test_waterwheel.gd
extends SceneTree

const WHEEL := preload("res://Assets/Waterwheel/Waterwheel.tscn")
const MOODS := {
 "day": [Color(1,.84,.66), 2.7, Color(.30,.34,.39)],
 "rain": [Color(.7,.82,1), 1.1, Color(.23,.29,.34)],
 "night": [Color(.43,.62,1), .53, Color(.044,.07,.135)]
}
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var env := Environment.new()
var wheel := WHEEL.instantiate() as Node3D
var failed := false

func _initialize() -> void:
 call_deferred("_run")

func check(value: bool, label: String) -> void:
 if not value:
  failed = true
  push_error(label)

func settle() -> void:
 for i in 4:
  await RenderingServer.frame_post_draw

func stats(label: String) -> void:
 print(label, " draws=", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
  " primitives=", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))

func _run() -> void:
 print(RenderingServer.get_current_rendering_method(), " ", root.size)
 root.add_child(camera)
 camera.set_orthogonal(4.95, 0.05, 150.0)
 camera.look_at_from_position(Vector3(4.8,3.1,8), Vector3(0,-.14,0))
 camera.environment = env
 env.background_mode = Environment.BG_COLOR
 env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
 env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
 env.sky = Sky.new()
 var sky := ProceduralSkyMaterial.new()
 sky.sun_angle_max = 0.0
 env.sky.sky_material = sky
 root.add_child(sun)
 sun.look_at_from_position(Vector3(-3,6,4), Vector3.ZERO)
 await settle()
 stats("empty")
 root.add_child(wheel)
 await settle()
 var mat: ShaderMaterial = wheel.parts[0].mesh.surface_get_material(0)
 var atlas: Texture2D = mat.get_shader_parameter("atlas")
 var image := atlas.get_image()
 image.clear_mipmaps()
 var hash_ctx := HashingContext.new()
 hash_ctx.start(HashingContext.HASH_SHA256)
 hash_ctx.update(image.get_data())
 var digest := hash_ctx.finish().hex_encode()
 print("atlas ",digest)
 check(digest == "9c02025816db9658d46439c485847a5da5bfab36164557434d2f0805f0a1180a", "atlas mismatch")
 for mood in MOODS:
  var settings: Array = MOODS[mood]
  sun.light_color = settings[0].linear_to_srgb()
  sun.light_energy = settings[1] / PI * 0.45
  env.ambient_light_color = settings[2].linear_to_srgb()
  env.background_color = env.ambient_light_color
  # Cooler fill compensates for Compatibility lighting the teak in sRGB.
  env.ambient_light_color *= Color(.94,1.0,1.26)
  env.ambient_light_energy = 0.72 if mood != "night" else 0.55
  sky.sky_energy_multiplier = env.ambient_light_energy
  sky.ground_energy_multiplier = env.ambient_light_energy
  sky.sky_top_color = env.background_color
  sky.sky_horizon_color = env.background_color
  sky.ground_bottom_color = env.background_color
  sky.ground_horizon_color = env.background_color
  sun.shadow_enabled = true
  await settle()
  stats(mood)
  check(root.get_texture().get_image().save_png("res://build/gd_"+mood+".png") == OK, "save failed")
 sun.light_color = Color.WHITE
 sun.light_energy = 0.48
 env.ambient_light_color = Color(.56,.60,.63)
 env.background_color = env.ambient_light_color
 env.ambient_light_energy = 0.72
 sun.shadow_enabled = false
 camera.set_perspective(75, .05, 150)
 var direction := camera.position.normalized()
 camera.look_at(Vector3.ZERO)
 var expected_level := 0
 for distance in [10, 32, 55]:
  camera.position = direction * distance
  await settle()
  check(wheel.lod == expected_level, "wrong distance level")
  expected_level += 1
  stats("LOD%d" % wheel.lod)
  var triangles := 0
  for part in wheel.parts:
   triangles += part.mesh.surface_get_array_index_len(0) / 3
   check(part.mesh.surface_get_material(0) == mat, "material split")
  print("mesh triangles ",triangles)
  check(triangles == [8012,2972,848][wheel.lod], "triangle count")
  sun.shadow_enabled = true
  await settle()
  stats("with shadows")
  sun.shadow_enabled = false
 for distance in wheel.CUTS:
  for offset in [-6,6]:
   camera.position = direction * (distance + offset)
   await settle()
   camera.position = direction * distance
   await settle()
   root.get_texture().get_image().save_png("res://build/switch_%d_%d.png" % [distance,wheel.lod])
 await check_lods(direction)
 await check_motion()
 print("FAIL" if failed else "PASS")
 quit(1 if failed else 0)

func check_lods(direction: Vector3) -> void:
 var previous: int = wheel.lod
 var changes: Array[int] = []
 for d in [55,46,41,40,44,48,28,22,21,24,26,27,24,22,32,44,49,50,46,41]:
  camera.position = direction * d
  await process_frame
  await process_frame
  if wheel.lod != previous:
   print("transition ",d," m to ",wheel.lod)
   changes.append(wheel.lod)
   previous = wheel.lod
 check(changes == [1,0,1,2], "unexpected switches")

func check_motion() -> void:
 var bearing_a: Transform3D = wheel.parts[2].global_transform
 var bearing_b: Transform3D = wheel.parts[3].global_transform
 var guard: StaticBody3D = wheel.get_node("Guard")
 var before := guard.global_transform
 wheel.set_process(false)
 wheel.spin_rpm = 15.0
 wheel._process(1.0)
 check(wheel.parts[0].global_basis.x.is_equal_approx(Vector3.UP), "wheel quarter turn")
 check(wheel.parts[1].global_basis.x.is_equal_approx(Vector3.UP), "axle quarter turn")
 check(wheel.parts[2].global_transform == bearing_a, "moving support A")
 check(wheel.parts[3].global_transform == bearing_b, "moving support B")
 check(guard.global_transform == before, "moving guard")
 await physics_frame
 for x in [0.0, .811, -.811]:
  var query := PhysicsRayQueryParameters3D.create(Vector3(0,3,x),Vector3(0,-3,x))
  var hit := root.world_3d.direct_space_state.intersect_ray(query)
  check(hit.get("collider") == guard, "guard ray missed")
  if hit.size() > 0:
   var expected := 1.81 if x == 0.0 else 0.195
   check(absf(hit.position.y - expected) < .01, "collision height")
 print("rotation and guard checks complete")
