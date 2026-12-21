extends Node3D

@export_range(1.,120.,1.) var cycle_minutes := 20.
@export_range(0.,24.,.1) var hour := 9.
var paused := false
@onready var sun: DirectionalLight3D = $DirectionalLight3D
@onready var environment: Environment = $WorldEnvironment.environment
@onready var sky: ShaderMaterial = environment.sky.sky_material

func _ready():
 set_hour(hour)

func _unhandled_key_input(event):
 if not event.pressed or event.echo:return
 if OS.has_feature("android") and get_node("../Quality").level==0:return
 match event.keycode:
  KEY_T:set_hour(hour+3.)
  KEY_P:paused=not paused

func _process(delta):
 if not paused:set_hour(hour+delta*24./(60.*cycle_minutes))

func set_hour(value:float):
 hour=wrapf(value,0.,24.)
 var angle=(hour-6.)*TAU/24.
 var direction=Vector3(cos(angle),sin(angle)*.9,sin(angle)*.436).normalized()
 var day=smoothstep(-.14,.26,direction.y)
 var dusk=1.-smoothstep(.02,.32,absf(direction.y))
 var night=Color(.32,.48,.85)
 var gold=Color(1.,.48,.19)
 # Reuse the shadow map for moonlight. Flip only at zero direct light.
 sun.look_at(global_position+(-direction if direction.y>=0. else direction),Vector3.UP)
 sun.light_energy=1.6*smoothstep(.0,.46,direction.y)+.46*smoothstep(.0,.4,-direction.y)
 sun.light_color=Color(1.,.91,.73).lerp(gold,dusk) if direction.y>=0. else night
 environment.ambient_light_color=Color(.52,.66,.91).lerp(Color(.71,.84,1.),day).lerp(Color(1.,.65,.48),dusk*.48)
 environment.ambient_light_energy=lerpf(.51,.87,day)
 environment.fog_light_color=Color(.19,.28,.45).lerp(Color(.52,.71,.72),day).lerp(Color(.97,.49,.27),dusk*.72)
 environment.fog_light_energy=lerpf(.48,.59,day)
 environment.fog_density=.018+.006*dusk
 sky.set_shader_parameter("sun_dir",direction)
 sky.set_shader_parameter("daylight",day)
 sky.set_shader_parameter("twilight",dusk)
