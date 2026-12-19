extends SceneTree
func _initialize():
 var scene=load("res://World/Monsoon.tscn").instantiate()
 var start_load=Time.get_ticks_msec()
 root.add_child(scene)
 await scene.get_node("Arrival").opened
 print("Arrival ms ",Time.get_ticks_msec()-start_load)
 for i in 6:await physics_frame
 var map=scene.get_world_3d().navigation_map
 var path=NavigationServer3D.map_get_path(map,Vector3(0,0,18),Vector3(0,0,-6),true)
 var player=scene.get_node("Player")
 print("navigation ",path," grounded ",player.is_on_floor())
 if path.size()<2 or not player.is_on_floor():quit(1);return
 for i in range(25):
  player.position=Vector3(0,.02,18-i)
  await physics_frame
  if player.test_move(player.global_transform,Vector3.FORWARD):
   print("blocked ",player.position)
   quit(1)
   return
 print("Route clear")
 quit()
