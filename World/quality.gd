extends Node

enum Level { LOW, MEDIUM, HIGH }
var level := Level.LOW if OS.has_feature("android") else Level.HIGH
var grass: Array[WeakRef] = []
signal changed(value: int)

func _ready():
 var world=get_parent()
 # Only batch rigid, repeated meshes. Keep the moving gate and lighting separate.
 for root in [world.get_node("Station"),world.get_node("Castle")]:
  batch_static(root)
 apply(level)

func batch_static(root):
 var chunks={}
 for mesh in root.find_children("*","MeshInstance3D",true,false):
  if not mesh.mesh or not mesh.is_visible_in_tree() or mesh.skin:continue
  if mesh.find_parent("Portcullis") or mesh.get_surface_override_material_count()>0 and mesh.get_surface_override_material(0):continue
  var cell=Vector3i((mesh.global_position/10.).floor())
  var key=[mesh.mesh,mesh.material_override,mesh.cast_shadow,cell]
  if not chunks.has(key):chunks[key]=[]
  chunks[key].append(mesh)
 for key in chunks:
  var group=chunks[key]
  if group.size()<2:continue
  var batch=MultiMeshInstance3D.new()
  var mm=MultiMesh.new()
  mm.transform_format=MultiMesh.TRANSFORM_3D
  mm.mesh=key[0]
  mm.instance_count=group.size()
  batch.material_override=key[1]
  batch.cast_shadow=key[2]
  batch.multimesh=mm
  root.add_child(batch)
  for i in group.size():
   mm.set_instance_transform(i,batch.global_transform.affine_inverse()*group[i].global_transform)
   group[i].hide()

func register_grass(node):
 grass.append(weakref(node))
 node.visibility_range_end=[12.,22.,32.][level]

func apply(value:int):
 level=clampi(value,0,2)
 var world=get_parent()
 var sun=world.get_node("Light/DirectionalLight3D")
 sun.shadow_enabled=level!=Level.LOW
 sun.directional_shadow_max_distance=[12.,26.,44.][level]
 sun.directional_shadow_mode=0 if level==Level.MEDIUM else 1
 var fx=world.get_node("Atmosphere")
 var mirror=fx.reflection
 mirror.render_target_update_mode=SubViewport.UPDATE_DISABLED if level==Level.LOW else SubViewport.UPDATE_ALWAYS
 var height=180 if level==Level.MEDIUM else 288
 mirror.size=Vector2i(roundi(get_viewport().get_visible_rect().size.aspect()*height),height)
 world.get_node("River/Pool").material_override.set_shader_parameter("planar",level!=Level.LOW)
 get_viewport().msaa_3d=Viewport.MSAA_2X if level==Level.HIGH and not OS.has_feature("android") else Viewport.MSAA_DISABLED
 grass=grass.filter(func(ref):return ref.get_ref()!=null)
 for ref in grass:ref.get_ref().visibility_range_end=[12.,22.,32.][level]
 changed.emit(level)

func _unhandled_key_input(event):
 if event.pressed and not event.echo and event.keycode in [KEY_F1,KEY_F2,KEY_F3]:
  apply(event.keycode-KEY_F1)
