extends CharacterBody3D
@onready var eye=$Explore
const DOUBLE_TAP_MS = 300
const FLIGHT_CEILING = 90.0 # Keep the ground inside the camera's 122 m far plane.
var walking=true
var flying=false
var last_space=-DOUBLE_TAP_MS-1

func set_flight(enabled: bool):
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
 if e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
  eye.rotation.y-=e.relative.x*.004
  eye.rotation.x=clamp(eye.rotation.x-e.relative.y*.004,-1.54,1.54)
func key(k):return float(Input.is_key_pressed(k))
func _physics_process(dt):
 var motion=Vector3(key(KEY_D)-key(KEY_A),0,key(KEY_S)-key(KEY_W)).limit_length()
 if not walking:
  eye.global_position+=(eye.global_basis*motion+Vector3.UP*(key(KEY_E)-key(KEY_Q)))*dt*7
  return
 if flying:
  var speed=26.0 if key(KEY_CTRL) else 10.0
  velocity=Basis(Vector3.UP,eye.rotation.y)*motion*speed
  velocity.y=(key(KEY_SPACE)-key(KEY_SHIFT))*speed
  if velocity.y>0.0:
   velocity.y=minf(velocity.y,maxf(0.0,FLIGHT_CEILING-position.y)/dt)
  move_and_slide()
  return
 var swim=position.y< -.68
 var speed=3.1 if swim else (7.2 if key(KEY_SHIFT) else 4.3)
 var travel=Basis(Vector3.UP,eye.rotation.y)*motion*speed
 velocity.x=travel.x
 velocity.z=travel.z
 if swim:
  velocity.y=clampf((-1.0-position.y)*6.,-2.,3.)
  if key(KEY_SPACE):velocity.y=4.6
 elif is_on_floor():
  velocity.y=6.1 if key(KEY_SPACE) else -1.
 else:
  velocity.y=maxf(velocity.y-18.*dt,-38.)
 move_and_slide()
 if position.y< -40.:visit(0)

func _ready():
 floor_snap_length=.42
 floor_max_angle=deg_to_rad(53)
 visit(0)
