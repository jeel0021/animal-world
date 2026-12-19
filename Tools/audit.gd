extends SceneTree
func _initialize():
 var path="res://Review/after"
 DirAccess.make_dir_recursive_absolute(path)
 var level=load("res://World/Monsoon.tscn").instantiate()
 var target=SubViewport.new()
 target.size=Vector2i(1280,720)
 target.msaa_3d=Viewport.MSAA_2X
 target.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 root.add_child(target)
 var start_load=Time.get_ticks_msec()
 target.add_child(level)
 await level.get_node("Arrival").opened
 print("Arrival ms ",Time.get_ticks_msec()-start_load)
 await process_frame

 var results=[]
 for height in [720,1080]:
  target.size=Vector2i(height*16/9,height)
  for i in 4:
   level.get_node("Player").visit(i)
   for j in 12: await process_frame
   var times=[]
   var calls=0
   var primitives=0
   var start=Time.get_ticks_usec()
   for j in 60:
    await process_frame
    var now=Time.get_ticks_usec()
    times.append((now-start)*.001)
    start=now
    calls=maxi(calls,target.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)+target.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
    primitives=maxi(primitives,Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
   times.sort()
   await RenderingServer.frame_post_draw
   var img=target.get_texture().get_image()
   assert(img.get_size()==Vector2i(height*16/9,height))
   var name="%dp-%d"%[height,i+1]
   img.save_png(path+"/"+name+".png")
   var row=[name,snappedf(times.reduce(func(a,b):return a+b)/times.size(),.01),times[56],times.back(),calls,primitives,Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED),Performance.get_monitor(Performance.MEMORY_STATIC)]
   results.append(row)
   print(row)
   var f=FileAccess.open(path+"/measurements.json",FileAccess.WRITE)
   f.store_string(JSON.stringify(results,"  "))
   f.close()
 quit()
