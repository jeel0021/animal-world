extends CharacterBody3D
@onready var eye=$Explore
var walking=true
func visit(i):
 walking=i==0
 if walking:
  position=Vector3(0,.04,18)
  eye.position=Vector3(0,1.6,0)
  eye.rotation=Vector3(.09,0,0)
 else:
  var views=[[Vector3(-1,2,16),Vector3(-7,3,11)],[Vector3(2,1.4,-1),Vector3(0,2,-11)],[Vector3(0,25,8),Vector3(0,9,-38)]]
  eye.look_at_from_position(views[i-1][0],views[i-1][1])
func _input(e):
 if e is InputEventKey and e.pressed and e.keycode>=KEY_1 and e.keycode<=KEY_4: visit(e.keycode-KEY_1)
 if e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
  eye.rotation.y-=e.relative.x*.004
  eye.rotation.x=clamp(eye.rotation.x-e.relative.y*.004,-1.54,1.54)
func key(k):return float(Input.is_key_pressed(k))
func _physics_process(dt):
 var motion=Vector3(key(KEY_D)-key(KEY_A),0,key(KEY_S)-key(KEY_W)).limit_length()
 if not walking:
  eye.global_position+=(eye.global_basis*motion+Vector3.UP*(key(KEY_E)-key(KEY_Q)))*dt*7
  return
 velocity=Basis(Vector3.UP,eye.rotation.y)*motion*3.6
 velocity.y=-1
 move_and_slide()
 position.x=clampf(position.x,-1.35,1.35)
 position.z=clampf(position.z,-6.8,21.)
