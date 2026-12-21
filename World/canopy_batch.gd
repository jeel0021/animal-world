extends Node3D

# A tile's trees can cross either visibility boundary independently. Pack
# only the active transforms and reuse the buffers as the camera moves.
class Bucket:
 var mesh: Mesh
 var poses: Array
 var centers := PackedVector3Array()
 var bounds: Array[AABB] = []
 var layers := PackedByteArray()
 var batches := {}
 var far: bool

 func _init(transforms: Array, source: Mesh, distant: bool):
  poses = transforms
  mesh = source
  far = distant
  layers.resize(poses.size())
  for pose in poses:
   var box: AABB = pose * mesh.get_aabb()
   centers.append(box.get_center())
   bounds.append(box)

 func in_range(d2: float) -> bool:
  return d2 >= 21.*21. and d2 < 94.*94. if far else d2 < 21.*21.

 # Far trees cast no shadows. Reject them individually before packing
 # so an edge tile cannot pull an entire offscreen grove into a view.
 func outside(box: AABB, planes: Array[Plane]) -> bool:
  for plane in planes:
   if plane.distance_to(box.get_support(-plane.normal)) > .001:return true
  return false

 func update(tile: Node3D, eye: Vector3, mirror: Vector3, view: Array[Plane], reflection: Array[Plane]):
  var changed := false
  for i in centers.size():
   var main := in_range(centers[i].distance_squared_to(eye))
   var reflected := main if eye==mirror else in_range(centers[i].distance_squared_to(mirror))
   if far and (main or reflected):
    var box := bounds[i]
    box.position += tile.global_position
    if main and outside(box,view):main = false
    if eye==mirror:reflected=main
    elif reflected and outside(box,reflection):reflected = false
   # Shared, player only (water layer), or reflection only.
   var layer := (1 if reflected else 2) if main else (4 if reflected else 0)
   if layers[i] != layer:
    layers[i] = layer
    changed = true
  if not changed:return
  var counts := [0,0,0,0,0]
  for i in layers.size():
   var layer := layers[i]
   if not layer:continue
   if not batches.has(layer):
    var node := MultiMeshInstance3D.new()
    var mm := MultiMesh.new()
    mm.transform_format = MultiMesh.TRANSFORM_3D
    mm.mesh = mesh
    mm.instance_count = poses.size()
    mm.visible_instance_count = 0
    node.multimesh = mm
    node.layers = layer
    if far:node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    tile.add_child(node)
    batches[layer] = node
   # Keep the anchor tree's scale on the node for automatic mesh LOD.
   var batch: MultiMeshInstance3D = batches[layer]
   var local := Transform3D.IDENTITY
   if counts[layer] == 0:
    batch.transform = poses[i]
    batch.custom_aabb = mesh.get_aabb()
   else:
    local = batch.transform.affine_inverse() * poses[i]
    batch.custom_aabb = batch.custom_aabb.merge(local * mesh.get_aabb())
   batch.multimesh.set_instance_transform(counts[layer],local)
   counts[layer] += 1
  for layer in batches:
   batches[layer].multimesh.visible_instance_count = counts[layer]
   batches[layer].visible = counts[layer] > 0

var buckets: Array[Bucket] = []
var previous: Array = []
var mirror_camera: Camera3D

func add_species(poses: Array, high: Mesh, low: Mesh):
 buckets.append(Bucket.new(poses,high,false))
 buckets.append(Bucket.new(poses,low,true))

func _process(_delta):
 var camera := get_viewport().get_camera_3d()
 if not camera:return
 var reflect: bool = mirror_camera.get_viewport().render_target_update_mode != SubViewport.UPDATE_DISABLED
 var state := [camera.global_transform,camera.get_camera_projection(),reflect]
 if state == previous:return
 previous = state
 var eye := to_local(camera.global_position)
 var mirror := to_local(mirror_camera.global_position) if reflect else eye
 var view := camera.get_frustum()
 var reflection := mirror_camera.get_frustum() if reflect else view
 for bucket in buckets:
  bucket.update(self,eye,mirror,view,reflection)
