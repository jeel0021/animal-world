extends SceneTree

func _initialize():call_deferred("run")

func tap(code):
 for pressed in [true,false]:
  var event=InputEventKey.new()
  event.keycode=code
  event.pressed=pressed
  Input.parse_input_event(event)
  Input.flush_buffered_events()

func run():
 var world=load("res://World/Monsoon.tscn").instantiate()
 root.add_child(world)
 var p=world.get_node("Player")
 var clock=world.get_node("Light")
 var castle=world.get_node("Castle")
 for i in 15:await physics_frame
 assert(clock.hour>9.)
 tap(KEY_P)
 assert(clock.paused)
 clock.set_hour(23.)
 tap(KEY_T)
 for i in 5:await physics_frame
 assert(is_equal_approx(clock.hour,2.))
 tap(KEY_P)
 clock.set_hour(23.9999)
 for i in 6:await physics_frame
 assert(clock.hour<.01)
 tap(KEY_SPACE)
 for i in 12:await physics_frame
 assert(p.position.y>.85)
 for i in 52:await physics_frame
 assert(p.is_on_floor())
 p.visit(4)
 for i in 18:await physics_frame
 assert(castle.gate.position.y<.01)
 p.set_physics_process(false)
 for side in [1,-1]:
  for i in 232:
   await physics_frame
   p.velocity=Vector3(7.2*side,-1.,0)
   p.move_and_slide()
   if absf(p.position.x-90.55)<1.:assert(castle.gate.position.y>2.6)
  print("Crossed gate ",p.position)
  assert(p.position.x>96 if side==1 else p.position.x<72)
 for i in 260:await physics_frame
 assert(castle.gate.position.y<.01)
 p.position=Vector3(81,7,19)
 p.velocity=Vector3.ZERO
 p.set_physics_process(true)
 for i in 170:await physics_frame
 print("Moat ",p.position)
 assert(p.swimming and absf(p.position.y+1.)<.04)
 p.visit(0)
 assert(not p.swimming)
 print("PASS cycle, jump, gate both ways, buoyancy")
 quit()
