extends SceneTree
func _initialize():
 var world=load("res://World/Monsoon.tscn").instantiate()
 var target=SubViewport.new()
 target.size=Vector2i(1280,720)
 target.msaa_3d=Viewport.MSAA_2X
 target.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 root.add_child(target)
 var start_load=Time.get_ticks_msec()
 target.add_child(world)
 await world.get_node("Arrival").opened
 print("Arrival ms ",Time.get_ticks_msec()-start_load)
 await process_frame
 var player=world.get_node("Player")
 var rows=[]
 var reverse=OS.get_cmdline_user_args().has("reverse")
 for h in ([1080,720] if reverse else [720,1080]):
  target.size=Vector2i(h*16/9,h)
  player.visit(0)
  var start=Time.get_ticks_usec()
  var values=[]
  var spikes=[]
  var peak=0
  for frame in 900:
   player.position.z=18.-24.*frame/899.
   await process_frame
   var now=Time.get_ticks_usec()
   var ms=(now-start)*.001
   start=now
   values.append(ms)
   if ms>16.6:spikes.append([frame,ms])
   peak=maxi(peak,target.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)+target.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
  values.sort()
  rows.append({"height":h,"samples":values.size(),"p95_ms":values[854],"max_ms":values.back(),"peak_calls":peak,"over_budget":spikes})
  print(rows.back())
 FileAccess.open("res://Review/traverse-reverse.json" if reverse else "res://Review/traverse.json",FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))
 quit()
