@tool
extends Node3D
const BARK=preload("res://Kit/Scans/bark_willow.tres")
const STONE=preload("res://Kit/Scans/rock_face_03.tres")
const SOIL=preload("res://Kit/Scans/forest_floor.tres")
const ROCK=preload("res://Kit/Scans/rock2.res")
const ROCK_LOW=preload("res://Kit/Scans/rock2_low.res")
var moss_batches: Array[MultiMeshInstance3D]=[]
const FERN_A=preload("res://Kit/Scans/fern_022.res")
const FERN_B=preload("res://Kit/Scans/fern_023.res")
func _ready():
 if not Engine.is_editor_hint():
  $Terrain.hide()
  $Ridge.hide()
  $Ridge.process_mode=Node.PROCESS_MODE_DISABLED
  for layer in [$Canopy,$Banks]:
   for batch in layer.get_children():
    if not batch is MultiMeshInstance3D:continue
    var mm=batch.multimesh
    var kept=[]
    for i in mm.instance_count:
     var pose=mm.get_instance_transform(i)
     var pos=batch.transform*pose.origin
     if absf(pos.x)>22 or absf(pos.z)>36:continue
     if absf(pos.z-13.5)<2.3 and absf(pos.x)>9:continue
     kept.append(pose)
    mm.instance_count=kept.size()
    for i in kept.size():mm.set_instance_transform(i,kept[i])
 clear_station()
 for tile in $Terrain.get_children():tile.material_override=SOIL
 for layer in [$Banyan,$Banks,$River,$Canopy,$Ridge]:
  for n in layer.get_children():
   if not n is MultiMeshInstance3D:continue
   var id=String(n.name)
   if id.begins_with("Basalt") or id.begins_with("Boulder"):n.material_override=STONE
   if id.begins_with("Banyan") or id.begins_with("Evergreen"):n.material_override=BARK
   if id.begins_with("Banyan"):
    var fig=preload("res://Kit/prop_ghats_RiverFig_01_LOD1.res")
    n.multimesh.mesh=fig
    if not Engine.is_editor_hint():
     n.levels=n.levels.duplicate()
     n.levels[1]=fig
   if id.begins_with("Fern"):
    var fern=FERN_A if n.get_index()%2 else FERN_B
    if Engine.is_editor_hint():
     n.multimesh.mesh=fern
     continue
    n.levels=n.levels.duplicate()
    n.levels[1]=fern
    n.cuts=Vector2(7,24)
    n.multimesh.mesh=fern
   if id.begins_with("Boulder") and absf(n.position.x)<9 and n.position.z> -12 and n.position.z<25:
    if Engine.is_editor_hint():continue
    var mm=n.multimesh
    var near=MultiMeshInstance3D.new()
    near.name="Moss"+id
    near.multimesh=MultiMesh.new()
    near.multimesh.transform_format=MultiMesh.TRANSFORM_3D
    near.multimesh.mesh=ROCK
    var keep=[]
    var focus=[]
    for i in mm.instance_count:
     var t=mm.get_instance_transform(i)
     var pos=t.origin+n.position
     if absf(pos.x)<6.5 and pos.z<16 and pos.z> -10 and t.basis.get_scale().x>.74 and i%3==0:
      focus.append(t)
     else:keep.append(t)
    if focus.is_empty():
     near.free()
     continue
    near.transform=n.transform
    near.multimesh.instance_count=focus.size()
    for i in focus.size():near.multimesh.set_instance_transform(i,focus[i])
    mm.instance_count=keep.size()
    for i in keep.size():mm.set_instance_transform(i,keep[i])
    layer.add_child(near)
    moss_batches.append(near)

 if not Engine.is_editor_hint():
  var quality=preload("res://World/quality.gd").new()
  quality.name="Quality"
  add_child(quality)
  quality.changed.connect(apply_rocks)
  apply_rocks(quality.level)
  for tile in $Frontier.loaded.values():
   for batch in tile.get_children():
    if batch.is_in_group("grass"):quality.register_grass(batch)
    elif batch.get_script() and batch.get_script().resource_path.ends_with("canopy_batch.gd"):batch.quality_node=quality

  var state=preload("res://World/world_state.gd").new()
  state.name="WorldState"
  add_child(state)
  if OS.has_feature("android") and not has_node("/root/MobileProbe"):
   var hud=CanvasLayer.new()
   add_child(hud)
   hud.add_child(preload("res://World/touch.gd").new())
   RenderingServer.frame_post_draw.connect(func():print("MON playable ",get_viewport().get_visible_rect()),CONNECT_ONE_SHOT)

func apply_rocks(level: int):
 for near in moss_batches:
  var mm=near.multimesh
  mm.mesh=ROCK_LOW if level==0 else ROCK
  mm.visible_instance_count=ceili(mm.instance_count*0.5) if level==0 else mm.instance_count

# Leave the original riverbank resources intact outside the building footprint.
func clear_station():
 var room=AABB(Vector3(-4.6,.08,17.6),Vector3(9.2,3.5,6.6))
 var deck=AABB(Vector3(-1.23,.23,-6),Vector3(2.46,2.2,24))
 for batch in $Banks.get_children():
  if not batch is MultiMeshInstance3D:continue
  var mm=batch.multimesh
  var keep=[]
  var bounds=batch.levels[0].get_aabb()
  for i in mm.instance_count:
   var pose=mm.get_instance_transform(i)
   var box=batch.transform*pose*bounds
   var crossing=AABB(Vector3(-12,-1,11.8),Vector3(24,5,3.4))
   if not (box.intersects(room) or box.intersects(deck) or box.intersects(crossing)):
    keep.append(pose)
  if keep.size()==mm.instance_count:continue
  mm.instance_count=keep.size()
  for i in keep.size():mm.set_instance_transform(i,keep[i])
