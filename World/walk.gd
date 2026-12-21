extends CharacterBody3D
@onready var eye=$Explore
const DOUBLE_TAP_MS = 300
const FLIGHT_CEILING = 90.0 # Keep the ground inside the camera's 122 m far plane.
const GRAVITY = 18.0
const WATERLINE = -1.0
var touch_axis:=Vector2.ZERO
var touch_rise:=false
var touch_sink:=false
var jump_buffer := 0.
var ground_grace := 0.
var swimming := false
var walking=true
var flying=false
var last_space=-DOUBLE_TAP_MS-1

func set_flight(enabled: bool):
 jump_buffer=0.
 ground_grace=0.
 swimming=false
 flying=enabled
 velocity=Vector3.ZERO
 motion_mode=MOTION_MODE_FLOATING if flying else MOTION_MODE_GROUNDED
 last_space=-DOUBLE_TAP_MS-1

func visit(i):
 set_flight(false)
 walking=i==0 or i==4
 if walking:
  position=Vector3(0,.32,22.6)
  eye.position=Vector3(0,1.6,0)
  eye.rotation=Vector3(-.06,0,0)
  if i==4:
   position=Vector3(69,1.99,13.5)
   eye.rotation=Vector3(.19,-PI/2,0)
 else:
  var views=[[Vector3(-1,2,16),Vector3(-7,3,11)],[Vector3(2,1.4,-1),Vector3(0,2,-11)],[Vector3(.12,2.24,9.8),Vector3(0,2.9,20)]]
  eye.look_at_from_position(views[i-1][0],views[i-1][1])
func _input(e):
 if e is InputEventKey and e.pressed and not e.echo:
  if e.keycode>=KEY_1 and e.keycode<=KEY_5:
   visit(e.keycode-KEY_1)
  elif walking and e.keycode==KEY_F:
   set_flight(not flying)
  elif walking and e.keycode==KEY_SPACE:
   var now=Time.get_ticks_msec()
   if now-last_space<=DOUBLE_TAP_MS:
    set_flight(not flying)
   else:
    last_space=now
    if not flying:jump_buffer=.12
 if not OS.has_feature("android") and e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
  eye.rotation.y-=e.relative.x*.004
  eye.rotation.x=clamp(eye.rotation.x-e.relative.y*.004,-1.54,1.54)
func key(k):return float(Input.is_key_pressed(k))
func _physics_process(dt):
 var motion=Vector3(key(KEY_D)-key(KEY_A)+touch_axis.x,0,key(KEY_S)-key(KEY_W)+touch_axis.y).limit_length()
 if not walking:
  eye.global_position+=(eye.global_basis*motion+Vector3.UP*(key(KEY_E)-key(KEY_Q)))*dt*7
  return
 if flying:
  var speed=26.0 if key(KEY_CTRL) else 10.0
  velocity=Basis(Vector3.UP,eye.rotation.y)*motion*speed
  velocity.y=(key(KEY_SPACE)-key(KEY_SHIFT)+float(touch_rise)-float(touch_sink))*speed
  if velocity.y>0.0:
   velocity.y=minf(velocity.y,maxf(0.0,FLIGHT_CEILING-position.y)/dt)
  move_and_slide()
  return
 swimming=position.y<(-.51 if swimming else -.7)
 var speed=3.1 if swimming else (7.2 if key(KEY_SHIFT) else 4.3)
 var travel=Basis(Vector3.UP,eye.rotation.y)*motion*speed
 var accel=12. if swimming else (36. if is_on_floor() else 15.)
 var planar=Vector2(velocity.x,velocity.z).move_toward(Vector2(travel.x,travel.z),accel*dt)
 velocity.x=planar.x
 velocity.z=planar.y
 if swimming:
  ground_grace=0.
  # Damped buoyancy keeps the camera above water even after a deep fall.
  velocity.y=clampf(velocity.y,-4.,5.)
  velocity.y+=((WATERLINE-position.y)*32.-velocity.y*10.)*dt
  if touch_rise or key(KEY_SPACE):velocity.y=5.
 else:
  ground_grace=.1 if is_on_floor() else maxf(0.,ground_grace-dt)
  if jump_buffer>0. and ground_grace>0.:
   velocity.y=6.1
   ground_grace=0.
   jump_buffer=0.
  elif is_on_floor():
   velocity.y=-1.
  else:
   velocity.y=maxf(velocity.y-GRAVITY*dt,-38.)
 jump_buffer=maxf(0.,jump_buffer-dt)
 move_and_slide()
 if position.y< -40.:visit(0)

func _ready():
 floor_snap_length=.42
 floor_max_angle=deg_to_rad(53)
 visit(0)
