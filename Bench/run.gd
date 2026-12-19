extends SceneTree
const VIEWS = ["River","Banyan","Waterfall"]
var target:SubViewport
var world:Node
var eye:Camera3D
var mirror:SubViewport
var mode:String
var dest:String
var seed_id=818
var settings={}
var paths=[]
var records=[]
var drawn=0
var sample_gpu=false

func _initialize():
 call_deferred("start")

func start():
 var args=OS.get_cmdline_user_args()
 mode=args[0]
 dest=args[1]
 seed(seed_id)
 Engine.max_fps=0
 DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
 assert(DisplayServer.window_get_vsync_mode()==DisplayServer.VSYNC_DISABLED and Engine.max_fps==0)
 target=SubViewport.new()
 target.size=Vector2i(1280,720)
 target.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 target.msaa_3d=Viewport.MSAA_2X
 root.add_child(target)
 world=load("res://World/Monsoon.tscn").instantiate()
 world.get_node("Arrival").free()
 target.add_child(world)
 RenderingServer.set_render_loop_enabled(false)
 RenderingServer.frame_pre_draw.connect(func():drawn+=1)
 await process_frame
 var player=world.get_node("Player")
 player.set_physics_process(false)
 player.set_process_input(false)
 eye=target.get_camera_3d()
 mirror=world.get_node("Atmosphere").reflection
 var faded=0
 var total=0
 for layer in world.get_children():
  for node in layer.get_children():
   if node is MultiMeshInstance3D and node.get_script()!=null:
    total+=1
    if mode=="fade":node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
    if node.visibility_range_fade_mode!=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED:faded+=1
 settings={"engine":Engine.get_version_info().string,"mode":mode,"renderer":RenderingServer.get_current_rendering_method(),"driver":RenderingServer.get_current_rendering_driver_name(),"device":RenderingServer.get_video_adapter_name(),"seed":seed_id,"batches":total,"fade":faded,"vsync":DisplayServer.window_get_vsync_mode(),"cap":Engine.max_fps}
 if ResourceLoader.exists("res://Bench/variants.gd"):
  load("res://Bench/variants.gd").new().apply(world,target,mode,settings)
 sample_gpu=RenderingServer.get_rendering_device()!=null
 if sample_gpu:
  for vp in [target,mirror,root]:RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(),true)
 print("CONFIG ",JSON.stringify(settings))
 var smoke=args.has("smoke")
 var warm=30 if smoke else 600
 var count=60 if smoke else 1800
 var angles=[0] if smoke else [0,1,2]
 for h in [720,1080]:
  target.size=Vector2i(h*16/9,h)
  for i in angles:
   player.visit(i)
   if i==0:eye.global_position=Vector3(0,1.584987,18)
   var anchor=eye.global_transform
   var key=str(h)+"-"+VIEWS[i]
   var rows=[]
   rows.resize(count)
   var last=0
   var stamp=0
   for f in range(-warm,count):
    var a=TAU*float(f)/count
    var offset=Vector3(sin(a)*[1.1,.62,1.1][i],.12*sin(2*a),(.5-.5*cos(a))*[-5.,-1.5,1.8][i])
    eye.global_transform=Transform3D(Basis(Vector3.UP,-.06*sin(a))*anchor.basis,anchor.origin+offset)
    if f==0:
     print("BEGIN ",key)
     last=Time.get_ticks_usec()
     stamp=drawn
    await process_frame
    RenderingServer.force_draw(false,1./60.)
    if f<0:continue
    var now=Time.get_ticks_usec()
    var draw_index=drawn
    var main_gpu=RenderingServer.viewport_get_measured_render_time_gpu(target.get_viewport_rid()) if sample_gpu else -1.
    var water_gpu=RenderingServer.viewport_get_measured_render_time_gpu(mirror.get_viewport_rid()) if sample_gpu else -1.
    rows[f]=[f,now-last,draw_index-stamp,Performance.get_monitor(Performance.TIME_PROCESS)*1000.,Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.,int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)),int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),main_gpu,water_gpu]
    last=now
    stamp=draw_index
   print("END ",key)
   var file=FileAccess.open(dest+"/"+key+".csv",FileAccess.WRITE)
   file.store_line("frame,wall_us,draw_delta,process_ms,physics_ms,draw_calls,objects,primitives,main_gpu_ms,reflection_gpu_ms")
   for row in rows:file.store_line(",".join(row.map(func(x):return str(x))))
   file.close()
   eye.global_transform=anchor
   for _j in 12:
    await process_frame
    RenderingServer.force_draw(false,1./60.)
   RenderingServer.force_sync()
   var img=target.get_texture().get_image()
   assert(img.get_size()==Vector2i(h*16/9,h))
   assert(img.save_png(dest+"/"+key+".png")==OK)
   records.append({"key":key,"anchor":str(anchor),"texture_bytes":Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED),"vram_bytes":Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED),"buffer_bytes":Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED)})
   print("DONE ",key," ",rows[count-1])
 settings.views=records
 settings.warmup=warm
 settings.samples=count
 FileAccess.open(dest+"/settings.json",FileAccess.WRITE).store_string(JSON.stringify(settings,"  "))
 quit()
