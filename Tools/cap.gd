extends SceneTree
func _initialize():
 var world=load("res://World/Monsoon.tscn").instantiate()
 root.add_child(world)
 await world.get_node("Arrival").opened
 var player=world.get_node("Player")
 print("cap ",Engine.max_fps," actual ",root.get_texture().get_size())
 var count=0
 for n in world.get_node("Banks").get_children():
  if str(n.name).begins_with("Moss"):count+=n.multimesh.instance_count
 print("rocks ",count)
 if OS.get_cmdline_user_args().has("uncapped"):Engine.max_fps=0
 for i in (0 if Engine.max_fps==0 else 4):
  player.visit(i)
  for j in 8:await process_frame
  await RenderingServer.frame_post_draw
  var image=root.get_texture().get_image()
  print(image.get_size())
  image.save_png("res://Review/cc0-%d.png"%(i+1))
 player.visit(0)
 for j in 12:await process_frame
 var times=[]
 var peak=0
 var start=Time.get_ticks_usec()
 var prev=start
 for frame in 360:
  player.position.z=18.-24.*frame/359.
  await process_frame
  var now=Time.get_ticks_usec()
  times.append((now-prev)*.001)
  prev=now
  var mirror=world.get_node("Atmosphere").reflection
  var reflected=mirror.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)+mirror.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
  peak=maxi(peak,reflected+root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)+root.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
 times.sort()
 print("FPS ",360000000./(prev-start)," p95 ",times[341]," max ",times.back()," peak calls ",peak)
 quit()
