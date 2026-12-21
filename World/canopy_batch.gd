extends Node3D

# A tile's trees can cross either visibility boundary independently. Pack
# only the active transforms and reuse the buffers as the camera moves.
class Bucket:
 var mesh: Mesh
 var high_mesh: Mesh
 var low_mesh: Mesh
 var poses: Array
 var centers := PackedVector3Array()
 var bounds: Array[AABB] = []
 var total_box := AABB()
 var center := Vector3.ZERO
 var radius := 0.0
 var layers := PackedByteArray()
 var active := false
 var batches := {}
 # tier: 0 = near, 1 = mid (Low/Medium only), 2 = far
 var tier: int
 var far: bool

 func _init(transforms: Array, hi_src: Mesh, lo_src: Mesh, bucket_tier: int):
  poses = transforms
  high_mesh = hi_src
  low_mesh = lo_src
  mesh = hi_src
  tier = bucket_tier
  far = bucket_tier > 0
  layers.resize(poses.size())
  var src_box := (hi_src if hi_src else lo_src).get_aabb()
  for i in poses.size():
   var box: AABB = poses[i] * src_box
   centers.append(box.get_center())
   bounds.append(box)
   total_box = box if i == 0 else total_box.merge(box)
  center = total_box.get_center()
  radius = total_box.size.length() * 0.5

 func set_level(level: int):
  var next: Mesh = high_mesh if level == 2 else low_mesh
  if next == mesh: return
  mesh = next
  for layer in batches:
   if mesh: batches[layer].multimesh.mesh = mesh
   else:
    batches[layer].multimesh.visible_instance_count = 0
    batches[layer].visible = false
  if not mesh:
   layers.fill(0)
   active = false

 func in_range(d2: float, min_r2: float, max_r2: float) -> bool:
  return d2 >= min_r2 and d2 < max_r2

 # Far trees cast no shadows. Reject them individually before packing
 # so an edge tile cannot pull an entire offscreen grove into a view.
 func outside(box: AABB, planes: Array[Plane]) -> bool:
  for plane in planes:
   if plane.distance_to(box.get_support(-plane.normal)) > .001:return true
  return false

 func update(tile: Node3D, eye: Vector3, mirror: Vector3, view: Array[Plane], reflection: Array[Plane], reflect: bool, min_r: float, max_r_cut: float) -> bool:
  if not mesh: return false
  var max_r := max_r_cut + radius
  var max_r2 := max_r * max_r
  if not active and center.distance_squared_to(eye) > max_r2 and (not reflect or center.distance_squared_to(mirror) > max_r2):
   return false
  var min_r2 := min_r * min_r
  var cut_r2 := max_r_cut * max_r_cut
  var changed := false
  var has_any := false
  var origin := tile.global_position
  for i in centers.size():
   var main := in_range(centers[i].distance_squared_to(eye), min_r2, cut_r2)
   var reflected := (main if eye==mirror else in_range(centers[i].distance_squared_to(mirror), min_r2, cut_r2)) if reflect else false
   if far and (main or reflected):
    var box := bounds[i]
    box.position += origin
    if main and outside(box,view):main = false
    if reflect:
     if eye==mirror:reflected=main
     elif reflected and outside(box,reflection):reflected = false
   # Shared, player only (water layer), or reflection only.
   var layer := (1 if reflected else 2) if main else (4 if reflected else 0)
   if layer: has_any = true
   if layers[i] != layer:
    layers[i] = layer
    changed = true
  active = has_any
  if not changed:return active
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
  return active

var buckets: Array[Bucket] = []
var tile_box := AABB()
var tile_center := Vector3.ZERO
var tile_radius := 0.0
var tile_active := false
var prev_xform := Transform3D()
var prev_proj := Projection()
var prev_reflect := false
var prev_level := -1
var has_prev := false
var mirror_camera: Camera3D
var quality_node: Node

func add_species(poses: Array, high: Mesh, far_high: Mesh, lod_near: Mesh, lod_mid: Mesh, lod_far: Mesh):
 var b_near := Bucket.new(poses,high,lod_near,0)
 var b_mid := Bucket.new(poses,null,lod_mid,1)
 var b_far := Bucket.new(poses,far_high,lod_far,2)
 var merged := b_near.total_box.merge(b_far.total_box)
 tile_box = merged if buckets.is_empty() else tile_box.merge(merged)
 tile_center = tile_box.get_center()
 tile_radius = tile_box.size.length() * 0.5
 buckets.append(b_near)
 buckets.append(b_mid)
 buckets.append(b_far)

func _process(_delta):
 var camera := get_viewport().get_camera_3d()
 if not camera:return
 var level: int = quality_node.level if quality_node else 2
 if level != prev_level:
  prev_level = level
  for bucket in buckets: bucket.set_level(level)
  has_prev = false
  tile_active = true
 var reflect: bool = mirror_camera.get_viewport().render_target_update_mode != SubViewport.UPDATE_DISABLED
 var xform := camera.global_transform
 var proj := camera.get_camera_projection()
 if has_prev and reflect == prev_reflect and xform == prev_xform and proj == prev_proj:return
 has_prev = true
 prev_xform = xform
 prev_proj = proj
 prev_reflect = reflect
 var eye := to_local(camera.global_position)
 var mirror := to_local(mirror_camera.global_position) if reflect else eye
 var max_r := 94.0 + tile_radius
 var max_r2 := max_r * max_r
 if not tile_active and tile_center.distance_squared_to(eye) > max_r2 and (not reflect or tile_center.distance_squared_to(mirror) > max_r2):
  return
 var view := camera.get_frustum()
 var reflection := mirror_camera.get_frustum() if reflect else view
 var cut_near := 21.0 if level == 2 else (21.0 if level == 1 else 18.0)
 var cut_mid := 21.0 if level == 2 else (48.0 if level == 1 else 42.0)
 var next_active := false
 for bucket in buckets:
  var lo := 0.0 if bucket.tier == 0 else (cut_near if bucket.tier == 1 else cut_mid)
  var hi := cut_near if bucket.tier == 0 else (cut_mid if bucket.tier == 1 else 94.0)
  if bucket.update(self,eye,mirror,view,reflection,reflect,lo,hi):
   next_active = true
 tile_active = next_active
