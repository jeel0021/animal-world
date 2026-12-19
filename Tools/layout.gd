extends RefCounted
var scene=Node3D.new()
var noise=FastNoiseLite.new()
func add(n):
 scene.add_child(n,true)
 n.owner=scene
func obj(id,p,size,angle=0.):
 var n=MeshInstance3D.new()
 n.set_meta("form",id)
 n.name=id
 n.position=p
 n.rotation.y=angle
 n.scale=size
 add(n)
func bank(z): return 5.+1.4*sin(z*.24)+.7*sin(z*.51)
func h(x,z):
 var d=abs(x)-bank(z)
 var f=noise.get_noise_2d(x,z)
 return clampf(d*.54,-1.5,2.)+maxf(d,0.)*(.17+.22*f)+smoothstep(11,12,-z)*5.5+smoothstep(32,89,-z)*(15+6*f)
func layout():
 seed(447)
 scene.name="Monsoon"
 noise.frequency=.045
 var b=load("res://Tools/forms.gd").new()
 b.mat=load("res://Kit/Forest.tres")
 b.begin()
 for x in range(-82,82):
  for z in range(-106,69):
   var a=Vector3(x,h(x,z),z)
   var c=Vector3(x+1,h(x+1,z),z)
   var d=Vector3(x,h(x,z+1),z+1)
   var e=Vector3(x+1,h(x+1,z+1),z+1)
   var col=Color(.21,.23,.092)
   b.tri(a,c,d,col)
   b.tri(c,e,d,col)
 var ground=MeshInstance3D.new()
 ground.name="ValleyFloor"
 ground.mesh=b.finish()
 add(ground)
 for i in 440:
  var x=randf_range(-67,67)
  var z=randf_range(-81,55)
  if abs(x)<bank(z)+5 and z> -24: continue
  if z< -20 and abs(x)<26: continue
  obj("Distant" if absf(x)>24 or z< -25 else "Evergreen",Vector3(x,h(x,z)-.48,z),Vector3.ONE*randf_range(.49,1.19),randf()*TAU)
 for i in 510:
  var x=randf_range(-29,29)
  var z=randf_range(-79,-29)
  obj("Distant",Vector3(x,h(x,z)-.25,z),Vector3.ONE*randf_range(.31,.63),randf()*TAU)
 for i in 560:
  var z=randf_range(-56,-14)
  var x=randf_range(-34,34)
  if abs(x)<5 and z> -23: continue
  obj("Distant",Vector3(x,h(x,z)-.33,z),Vector3.ONE*randf_range(.26,.65),randf()*TAU)
 for i in 30:
  var x=randf_range(4.2,6.1)*[-1,1].pick_random()
  var z=randf_range(7,13)
  obj("Fern",Vector3(x,maxf(.05,h(x,z)),z),Vector3.ONE*randf_range(.75,1.6),randf()*TAU)
 for i in 15:
  obj("Basalt",Vector3(i*9-60,22+3*sin(i*.55),-85+6*sin(i)),Vector3(8,11,11),randf())
 for i in range(-4,5):
  for j in 3:
   obj("Basalt",Vector3(i*3.4,.56+j*1.58,-11.8-j*.6),Vector3(2.18,1.87,2.1),randf_range(-.17,.17))
 for x in [-3.4,4.2]:
  obj("Cascade",Vector3(x,4.45,-10.65),Vector3(1 if x<0 else .72,1.04,1.15))
 for i in 650:
  var z=randf_range(-9.,44.)
  var x=(bank(z)+randf_range(-1.55,6.))*[-1,1].pick_random()
  var y=h(x,z)
  if i<235:
   obj("Boulder",Vector3(x,y,z),Vector3.ONE*randf_range(.32,1.87),randf()*TAU)
  elif y>.18: obj("Fern",Vector3(x,y-.12,z),Vector3.ONE*randf_range(.48,1.55),randf()*TAU)
 for i in 42:
  obj("Boulder",Vector3(randf_range(-5.,5.),-.28,randf_range(3.,6.)),Vector3.ONE*randf_range(.26,.95),randf()*TAU)
 obj("Banyan",Vector3(-6.35,1.12,11),Vector3.ONE,.2)
 for i in 16:
  var z=randf_range(-5,37)
  var x=bank(z)+randf_range(1.5,4.5)
  obj("Bamboo",Vector3(x,h(x,z)-.35,z),Vector3.ONE*randf_range(.78,1.31),randf()*TAU)
 for i in 6:
  var x=randf_range(-5.6,-2.5) if i%2 else randf_range(3.,5.4)
  obj("Cascade",Vector3(x,.12,-8.75+randf()),Vector3(.22,.036,.56),randf())
 for i in 140:
  var x=randf_range(6,22)*[-1,1].pick_random()
  var z=randf_range(-19,-12)
  obj("Distant",Vector3(x,h(x,z)-.4,z),Vector3.ONE*randf_range(.18,.39),randf()*TAU)
 for i in 92:
  var x=randf_range(3.1,6)*[-1,1].pick_random()
  var z=randf_range(6,13)
  var y=maxf(.04,h(x,z))
  obj("Boulder",Vector3(x,y-.17,z),Vector3.ONE*randf_range(.54,1.14),randf()*TAU)
  if i%2:obj("Fern",Vector3(x,y+.14,z),Vector3.ONE*randf_range(.62,1.27),randf()*TAU)
 for side in [-1,1]:
  for j in 24:
   var x=side*randf_range(6.5,24)
   var y=randf_range(2.3,5.7)
   obj("Basalt",Vector3(x,y,-10.6),Vector3(randf_range(.93,2.6),1.54,1.62),randf_range(-.22,.22))
   obj("Fern",Vector3(x,y+.72,-9.5),Vector3.ONE*randf_range(.81,1.71),randf()*TAU)
 for j in 45:
  var x=randf_range(-8.,8.)
  if absf(x+3.4)<2 or absf(x-4.2)<1.53:continue
  obj("Boulder",Vector3(x,randf_range(.08,.55),-8.9),Vector3.ONE*randf_range(.42,1.71),randf()*TAU)
 var water=MeshInstance3D.new()
 water.name="Pool"
 water.mesh=PlaneMesh.new()
 water.mesh.size=Vector2(32,80)
 water.position.z=28
 water.material_override=ShaderMaterial.new()
 water.material_override.shader=load("res://Assets/river.gdshader")
 water.material_override.set_shader_parameter("flow",load("res://Assets/Grain.res"))
 add(water)
 var light=DirectionalLight3D.new()
 light.rotation_degrees=Vector3(-47,32,0)
 light.light_color=Color(1,.88,.65)
 light.light_energy=1.6
 light.shadow_enabled=true
 light.directional_shadow_max_distance=66
 add(light)
 var env=Environment.new()
 env.background_mode=Environment.BG_SKY
 env.sky=Sky.new()
 env.sky.sky_material=ProceduralSkyMaterial.new()
 env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 env.ambient_light_color=Color(.78,.87,1)
 env.ambient_light_energy=.58
 env.fog_enabled=true
 env.fog_density=.004
 env.fog_light_color=Color(.72,.79,.78)
 var cam=Camera3D.new()
 cam.name="Explore"
 cam.environment=env
 cam.fov=49

 cam.look_at_from_position(Vector3(0,1.55,18),Vector3(0,4.2,-10))
 add(cam)
 b.free()
 return scene
