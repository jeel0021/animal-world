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
 var src_bounds := AABB()
 var total_box := AABB()
 var center := Vector3.ZERO
 var radius := 0.0
 var layers := PackedByteArray()
 var active := false
 var batches := {}
 # tier: 0 = near, 1 = mid (Low/Medium only), 2 = far
 var tier: int
 var far: bool

 func _init(transforms: Array, hi_src: Mesh, lo_src: Mesh, bucket_tier: int, cull_src: Mesh = null):
  poses = transforms
  high_mesh = hi_src
  low_mesh = lo_src
  mesh = hi_src
  tier = bucket_tier
  far = bucket_tier > 0
  layers.resize(poses.size())
  src_bounds = (cull_src if cull_src else (hi_src if hi_src else lo_src)).get_aabb()
  for i in poses.size():
   var box: AABB = poses[i] * src_bounds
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

 # Far trees cast no shadows. Reject them individually before packing
 # so an edge tile cannot pull an entire offscreen grove into a view.
 func outside(box: AABB, planes: Array[Plane]) -> bool:
  for plane in planes:
   if plane.distance_to(box.get_support(-plane.normal)) > .001:return true
  return false

 func update_with_tiers(tile: Node3D, eye: Vector3, mirror: Vector3, view: Array[Plane], reflection: Array[Plane], reflect: bool, main_tiers: PackedByteArray, ref_tiers: PackedByteArray, max_r_cut: float) -> bool:
  if not mesh: return false
  var max_r := max_r_cut + radius
  var max_r2 := max_r * max_r
  if not active and center.distance_squared_to(eye) > max_r2 and (not reflect or center.distance_squared_to(mirror) > max_r2):
   return false
  var changed := false
  var has_any := false
  var origin := tile.global_position
  for i in centers.size():
   var main := main_tiers[i] == tier
   var reflected := (ref_tiers[i] == tier) if reflect else false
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
   # Use full tree bounds so billboard impostor quads are never culled early.
   var batch: MultiMeshInstance3D = batches[layer]
   var local := Transform3D.IDENTITY
   if counts[layer] == 0:
    batch.transform = poses[i]
    batch.custom_aabb = src_bounds
   else:
    local = batch.transform.affine_inverse() * poses[i]
    batch.custom_aabb = batch.custom_aabb.merge(local * src_bounds)
   batch.multimesh.set_instance_transform(counts[layer],local)
   counts[layer] += 1
  for layer in batches:
   batches[layer].multimesh.visible_instance_count = counts[layer]
   batches[layer].visible = counts[layer] > 0
  return active

const HYST := 1.5
var species_groups: Array = []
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
 var b_near := Bucket.new(poses,high,lod_near,0,high)
 var b_mid := Bucket.new(poses,null,lod_mid,1,high)
 var b_far := Bucket.new(poses,far_high,lod_far,2,high)
 var merged := b_near.total_box.merge(b_far.total_box)
 tile_box = merged if buckets.is_empty() else tile_box.merge(merged)
 tile_center = tile_box.get_center()
 tile_radius = tile_box.size.length() * 0.5
 var main_t := PackedByteArray()
 var ref_t := PackedByteArray()
 main_t.resize(poses.size()); main_t.fill(255)
 ref_t.resize(poses.size()); ref_t.fill(255)
 species_groups.append({"near": b_near, "mid": b_mid, "far": b_far, "main_t": main_t, "ref_t": ref_t})
 buckets.append(b_near)
 buckets.append(b_mid)
 buckets.append(b_far)

func assign_tiers(centers: PackedVector3Array, cur: PackedByteArray, eye: Vector3, cut_near: float, cut_mid: float, level: int):
 var far_max := 94.0
 for i in centers.size():
  var d := centers[i].distance_to(eye)
  var prev := cur[i]
  if level == 2:
   # High keeps 2 tiers (0 = near, 2 = far) with hysteresis at cut_near and far_max.
   if prev == 255:
    cur[i] = 0 if d < cut_near else (2 if d < far_max else 3)
   elif prev == 0:
    cur[i] = 0 if d < cut_near + HYST else (2 if d < far_max else 3)
   elif prev == 2:
    cur[i] = 0 if d < cut_near - HYST else (2 if d < far_max + HYST else 3)
   else:
    cur[i] = 0 if d < cut_near - HYST else (2 if d < far_max - HYST else 3)
  else:
   if prev == 255:
    cur[i] = 0 if d < cut_near else (1 if d < cut_mid else (2 if d < far_max else 3))
   elif prev == 0:
    cur[i] = 0 if d < cut_near + HYST else (1 if d < cut_mid + HYST else (2 if d < far_max else 3))
   elif prev == 1:
    cur[i] = 0 if d < cut_near - HYST else (1 if d < cut_mid + HYST else (2 if d < far_max else 3))
   elif prev == 2:
    cur[i] = 0 if d < cut_near - HYST else (1 if d < cut_mid - HYST else (2 if d < far_max + HYST else 3))
   else:
    cur[i] = 0 if d < cut_near - HYST else (1 if d < cut_mid - HYST else (2 if d < far_max - HYST else 3))

func _process(_delta):
 var camera := get_viewport().get_camera_3d()
 if not camera:return
 var level: int = quality_node.level if quality_node else 2
 if level != prev_level:
  prev_level = level
  for bucket in buckets: bucket.set_level(level)
  for g in species_groups:
   g.main_t.fill(255)
   g.ref_t.fill(255)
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
 var max_r := 94.0 + HYST + tile_radius
 var max_r2 := max_r * max_r
 if not tile_active and tile_center.distance_squared_to(eye) > max_r2 and (not reflect or tile_center.distance_squared_to(mirror) > max_r2):
  return
 var view := camera.get_frustum()
 var reflection := mirror_camera.get_frustum() if reflect else view
 var cut_near := 21.0 if level == 2 else (21.0 if level == 1 else 18.0)
 var cut_mid := 21.0 if level == 2 else (48.0 if level == 1 else 42.0)
 var next_active := false
 for g in species_groups:
  var b_near: Bucket = g.near
  var b_mid: Bucket = g.mid
  var b_far: Bucket = g.far
  var main_t: PackedByteArray = g.main_t
  var ref_t: PackedByteArray = g.ref_t
  assign_tiers(b_near.centers, main_t, eye, cut_near, cut_mid, level)
  if reflect:
   if eye == mirror: ref_t = main_t
   else: assign_tiers(b_near.centers, ref_t, mirror, cut_near, cut_mid, level)
  if b_near.update_with_tiers(self, eye, mirror, view, reflection, reflect, main_t, ref_t, cut_near + HYST):
   next_active = true
  if b_mid.update_with_tiers(self, eye, mirror, view, reflection, reflect, main_t, ref_t, cut_mid + HYST):
   next_active = true
  if b_far.update_with_tiers(self, eye, mirror, view, reflection, reflect, main_t, ref_t, 94.0 + HYST):
   next_active = true
 tile_active = next_active
