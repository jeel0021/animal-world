extends SceneTree
func _initialize():call_deferred("run")
func press(code,down=true,echo=false):
 var e=InputEventKey.new()
 e.keycode=code
 e.pressed=down
 e.echo=echo
 Input.parse_input_event(e)
 Input.flush_buffered_events()
func tap(code):
 press(code)
 press(code,false)
func run():
 var w=load("res://World/Monsoon.tscn").instantiate()
 root.add_child(w)
 var p=w.get_node("Player")
 var f=w.get_node("Frontier")
 for i in 6:await physics_frame
 tap(KEY_5)
 for i in 20:await physics_frame
 tap(KEY_SPACE)
 assert(not p.flying)
 press(KEY_SPACE,true,true)
 assert(not p.flying)
 press(KEY_SPACE,false)
 press(KEY_SPACE)
 assert(p.flying)
 for i in 150:await physics_frame
 press(KEY_SPACE,false)
 print("Over bridge ",p.position)
 assert(p.position.y>25)
 var level=p.position.y
 press(KEY_W)
 for i in 210:await physics_frame
 press(KEY_W,false)
 assert(absf(p.position.x-104)<1 and absf(p.position.y-level)<.01)
 var hover=p.position
 for i in 20:await physics_frame
 print("Hover over keep ",p.position," chunk ",f.center)
 assert(p.position.distance_to(hover)<.001 and f.center.x==3)
 press(KEY_CTRL)
 press(KEY_W)
 for i in 180:await physics_frame
 press(KEY_CTRL,false)
 press(KEY_W,false)
 print("Boost ",p.position," chunk ",f.center)
 assert(p.position.x>180 and f.center.x==5)
 press(KEY_SHIFT)
 for i in 26:await physics_frame
 press(KEY_SHIFT,false)
 assert(p.position.y<level-3)
 tap(KEY_F)
 assert(not p.flying)
 for i in 220:await physics_frame
 print("Landed ",p.position," ",p.is_on_floor())
 assert(p.is_on_floor() or p.position.y<0)
 tap(KEY_F)
 press(KEY_SPACE)
 for i in 650:await physics_frame
 press(KEY_SPACE,false)
 assert(absf(p.position.y-90)<.01)
 tap(KEY_SPACE)
 tap(KEY_SPACE)
 assert(not p.flying)
 tap(KEY_F)
 tap(KEY_1)
 assert(p.walking and not p.flying)
 tap(KEY_F)
 press(KEY_SPACE)
 for i in 30:await physics_frame
 press(KEY_SPACE,false)
 print("Cabin ceiling ",p.position.y)
 assert(p.position.y<1.6)
 tap(KEY_2)
 assert(not p.walking and not p.flying)
 print("PASS")
 quit()
