extends Node3D

const MOODS=["Morning","Rainy","Night"]
var mood:=0
var rain:=0.
var wind:=Vector2(.6,.24)
var flow:=1.
var power:=0.
var elapsed:=0.
var phase:=0.
var drift:=Vector2.ZERO
var flash:=0.
var storm_timer:=7.
var audio_timer:=0.
var loops={}
var warming:=true
var drops:=CPUParticles3D.new()
var thunder:=AudioStreamPlayer.new()
@onready var clock=$"../Light"
@onready var quality=$"../Quality"
@onready var eye=$"../Player/Explore"
@onready var pool=$"../River/Pool".material_override

func _ready():
 clock.sky.set_shader_parameter("clouds",preload("res://Assets/Grain.res"))
 var streak=BoxMesh.new()
 streak.size=Vector3(.011,.34,.011)
 var mat=StandardMaterial3D.new()
 mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
 mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
 mat.albedo_color=Color(.76,.89,.97,.43)
 streak.material=mat
 drops.mesh=streak
 drops.emitting=true
 drops.preprocess=.85
 mat.albedo_color.a=0.
 drops.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 drops.emission_shape=CPUParticles3D.EMISSION_SHAPE_BOX
 drops.emission_box_extents=Vector3(9,.2,9)
 drops.direction=Vector3.DOWN
 drops.spread=2.
 drops.initial_velocity_min=13.
 drops.initial_velocity_max=16.
 drops.lifetime=1.05
 drops.gravity=Vector3(0,-3,0)
 drops.particle_flag_align_y=true
 add_child(drops)
 for key in ["rain","river","birds","cicadas","falls","wind"]:
  var audio=AudioStreamPlayer.new()
  audio.stream=load("res://Assets/ThirdParty/NOX/"+key+".ogg")
  audio.stream.loop=true
  audio.volume_db=-70
  add_child(audio)
  loops[key]=audio
 thunder.stream=preload("res://Assets/ThirdParty/CluckFox/thunder.wav")
 add_child(thunder)
 quality.changed.connect(configure)
 configure(quality.level)
 # Exercise the rain material before leaving shelter, without visible drops.
 for i in 5:await RenderingServer.frame_post_draw
 warming=false

func mood_label():
 return MOODS[mood]

func _unhandled_key_input(event):
 if event.pressed and not event.echo and event.keycode==KEY_M:next_mood()

func next_mood():
 mood=(mood+1)%3
 set_mood()

func configure(level):
 drops.amount=[260,520,920][level]
 set_mood()

func set_mood():
 clock.paused=quality.level==0 and OS.has_feature("android")
 clock.set_hour([9.,14.,22.][mood])
 storm_timer=5.
 flash=0.
 rain=1. if mood==1 else 0.
 audio_timer=0.
 update_sky()

func update_sky():
 var cloud=lerpf(.21,.97,rain)
 clock.sky.set_shader_parameter("cover",cloud)
 var env=clock.environment
 env.fog_density=.016+rain*.012
 env.fog_light_color=env.fog_light_color.lerp(Color(.40,.53,.59),rain*.73)
 clock.sun.light_energy*=1.-rain*.66

func mix_loop(key,gain):
 var sound=loops[key]
 if gain<.002:
  if sound.playing:sound.stop()
  return
 sound.volume_db=linear_to_db(gain)
 if not sound.playing:sound.play()

func update_audio(pos):
 var day=smoothstep(.05,.44,sin((clock.hour-6.)*TAU/24.))
 var near_river=1.-smoothstep(2.,27.,Vector2(pos.x,pos.y).length())
 var falls=1.-smoothstep(3.,30.,pos.distance_to(Vector3(0,4,-9)))
 var low=quality.level==0
 mix_loop("rain",rain*.52)
 mix_loop("river",near_river*.32*flow)
 mix_loop("falls",falls*(.25 if low else .44))
 mix_loop("wind",wind.length()*(.048 if low else .08))
 mix_loop("birds",day*(1.-rain)*.26)
 mix_loop("cicadas",(1.-day)*.16)

func _process(dt):
 elapsed+=dt
 var pos=eye.global_position
 if not clock.paused:
  rain=smoothstep(.62,.94,sin(elapsed*.023+1.5)) if mood==1 else 0.
  update_sky()
 wind=Vector2(.63+.17*sin(elapsed*.62),.22+.13*sin(elapsed*.34))*(1.+rain*1.54)
 flow=1.+rain*.46
 phase+=dt*flow
 drift+=dt*.005*wind
 clock.sky.set_shader_parameter("drift",drift)
 RenderingServer.global_shader_parameter_set("monsoon_wind",wind)
 pool.set_shader_parameter("current_time",phase)
 pool.set_shader_parameter("rainfall",rain)
 var indoors=absf(pos.x)<4.6 and absf(pos.z-21.)<3.6 and pos.y<4.
 drops.global_position=pos+Vector3(0,8,0)
 drops.direction=Vector3(wind.x*.14,-1,wind.y*.14)
 if warming or (rain>.1 and not indoors):
  drops.emitting=true
  drops.mesh.material.albedo_color.a=0. if warming else .43*rain
 else:
  drops.emitting=false
  drops.mesh.material.albedo_color.a=0.
 if rain>.65:
  storm_timer-=dt
  if storm_timer<=0:
   storm_timer=18.+absf(sin(elapsed))*13.
   flash=.75 if quality.level==0 else 1.45
   get_tree().create_timer(.85).timeout.connect(play_thunder)
 flash=move_toward(flash,0.,dt*5.)
 # Exposure is already in the tonemap pass. Do not switch postprocess
 # variants when lightning starts and ends.
 clock.environment.tonemap_exposure=.94+flash
 audio_timer-=dt
 if audio_timer<=0:
  audio_timer=.18
  update_audio(pos)

func play_thunder():
 if rain>.5:thunder.play()
