extends SceneTree
func _initialize():
 var target=SubViewport.new()
 target.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 target.size=Vector2i(1280,720)
 target.msaa_3d=Viewport.MSAA_2X
 root.add_child(target)
 var level=load("res://World/Monsoon.tscn").instantiate()
 target.add_child(level)
 print("visual ",EngineDebugger.has_profiler("visual")," ",EngineDebugger.is_profiling("visual"))
 await level.get_node("Arrival").opened
 assert(EngineDebugger.has_profiler("visual"))
 var base=OS.get_cmdline_user_args()[0]
 var player=level.get_node("Player")
 var camera=target.get_camera_3d()
 var summary=[]
 for h in [int(OS.get_cmdline_user_args()[1])]:
  target.size=Vector2i(h*16/9,h)
  for i in [int(OS.get_cmdline_user_args()[2])]:
   player.visit(i)
   var label="%dp-%d"%[h,i+1]
   for j in 30:await process_frame
   EngineDebugger.profiler_enable("visual",true)
   for j in 6:await process_frame
   var times=[]
   var prev=Time.get_ticks_usec()
   EngineDebugger.send_message("phase:start",[label])
   for j in 75:
    await process_frame
    var now=Time.get_ticks_usec()
    times.append((now-prev)*.001)
    prev=now
   EngineDebugger.send_message("phase:end",[label])
   EngineDebugger.profiler_enable("visual",false)
   times.sort()
   await process_frame
   var img=target.get_texture().get_image()
   assert(img.get_size()==Vector2i(h*16/9,h))
   print(base, " save ",img.save_png(base+".png"))
   var levels=[0,0,0,0]
   for layer in level.get_children():
    for n in layer.get_children():
     if n is MultiMeshInstance3D and n.get_script()!=null:
      levels[n.current if n.visible else 3]+=1
   summary.append({"view":label,"eye":str(camera.global_position),"frame_p95_ms":times[71],"avg_ms":times.reduce(func(a,b):return a+b)/times.size(),"max_ms":times.back(),"batches":levels,"texture_bytes":Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)})
   print(label," ",levels)
 for j in 8:await process_frame
 FileAccess.open(base+".json",FileAccess.WRITE).store_string(JSON.stringify(summary,"  "))
 quit()
