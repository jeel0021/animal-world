extends Node
# Only staged for instrumented emulator builds.
func _ready():call_deferred("run")

func calls():
 for i in 5:await get_tree().process_frame
 return int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))

func measure(player,flight):
 player.visit(0)
 player.set_flight(flight)
 player.set_physics_process(true)
 player.benchmark_move = -1.
 if flight:player.position.y=16.
 var times=[]
 for i in range(-12,140):
  var start=Time.get_ticks_usec()
  await get_tree().process_frame
  if i>=0:times.append(Time.get_ticks_usec()-start)
 print("MON motion ",flight," ",times)
 print("MON end ",player.position)
 player.benchmark_move=0.
 player.set_physics_process(false)

func run():
 var w=get_tree().current_scene
 var p=w.get_node("Player")
 p.set_physics_process(false)
 var light=w.get_node("Light")
 light.paused=true
 light.set_hour(9.)
 var mirror=w.get_node("Atmosphere").reflection
 var sun=light.sun
 var castle=w.get_node("Castle")
 for i in 110:await get_tree().process_frame
 print("MON ready ",get_viewport().get_visible_rect()," ",RenderingServer.get_current_rendering_method())
 var quality=w.get_node_or_null("Quality")
 for level in ([0] if w.has_node("WorldState") else ([2,0] if quality else [2])):
  if quality:quality.apply(level)
  light.paused=true
  print("MON level ",level)
  await suite(w,p,light,mirror,sun,castle,level)
 if w.has_node("WorldState"):
  var state=w.get_node("WorldState")
  for mood in 2:
   state.next_mood()
   print("MON level ",mood+3)
   for run_id in 3:
    await measure(p,false)
    await measure(p,true)
 print("MON done")

func suite(w,p,light,mirror,sun,castle,level):
 for i in 5:
  p.visit(i)
  for f in 34:await get_tree().process_frame
  var full=await calls()
  var img=get_viewport().get_texture().get_image()
  print("MON shot ",img.get_size()," ",img.save_png("user://v%d.png"%(i+5 if level==0 else i)))
  var update=mirror.render_target_update_mode
  mirror.render_target_update_mode=SubViewport.UPDATE_DISABLED
  var direct=await calls()
  var shadows=sun.shadow_enabled
  sun.shadow_enabled=false
  var main=await calls()
  sun.shadow_enabled=shadows
  mirror.render_target_update_mode=update
  await calls()
  var groups=[[],[],[],[]]
  for node in w.find_children("*","GeometryInstance3D",true,false):
   if not node.is_visible_in_tree():continue
   if castle.is_ancestor_of(node):groups[1].append(node)
   elif node.name.begins_with("Ground_"):groups[2].append(node)
   elif w.get_node("Station").is_ancestor_of(node):groups[3].append(node)
   elif node is MultiMeshInstance3D and not node.name.begins_with("Boulder") and not node.name.begins_with("Moss"):groups[0].append(node)
  var deltas=[]
  for nodes in groups:
   var previous=int(await calls())
   for n in nodes:
    n.hide()
    if n.name.begins_with("Ground_"):
     n.show()
     n.layers=0
   deltas.append(previous-int(await calls()))
   for n in nodes:
    n.show()
    if n.name.begins_with("Ground_"):n.layers=1
   await calls()
  print("MON view ",i," ",[full,main,direct-main,full-direct], " ",deltas," memory ",Performance.get_monitor(Performance.MEMORY_STATIC))
 for run_id in 3:
  await measure(p,false)
  await measure(p,true)
