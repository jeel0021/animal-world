extends MultiMeshInstance3D

@export var levels: Array[Mesh]
# Existing kit distances calibrated to a 900 px tall reference view at 49 degrees.
@export var cuts: Vector2
@export var hysteresis := 0.10
var current := -1
var last_view := Transform3D.IDENTITY
var last_size := Vector2.ZERO
var last_projection := Projection.IDENTITY
var centers := PackedVector3Array()
var diameters := PackedFloat32Array()
var thresholds := Vector2.ZERO

func _ready() -> void:
 # finish.gd installs scanned meshes and splits batches in the parent's _ready.
 call_deferred("_prepare")

func _prepare() -> void:
 if not multimesh or multimesh.instance_count == 0 or levels.size() < 3:
  set_process(false)
  return
 # Preserve the custom river fig and scanned ferns as the highest fidelity
 # silhouettes. The original procedural LOD0 is a different object.
 if levels[1].resource_path.contains("/Scans/") or levels[1].resource_path.contains("RiverFig"):
  levels = levels.duplicate()
  levels[0] = levels[1]
 var bounds := levels[0].get_aabb()
 var diameter := maxf(bounds.size[bounds.size.max_axis_index()], 0.01)
 var reference := clampf(diameter,0.65,24.0) * 450.0 / tan(deg_to_rad(24.5))
 # A single large tree can otherwise promote the entire forest cell.
 var dense := multimesh.instance_count > 4
 var high_cut := cuts.x * (0.63 if dense else 1.0)
 thresholds = Vector2(reference / high_cut, reference / cuts.y)
 var radius := 0.0
 for i in multimesh.instance_count:
  var pose := multimesh.get_instance_transform(i)
  var center := pose * bounds.get_center()
  var axes := pose.basis.get_scale().abs()
  var span := diameter * axes[axes.max_axis_index()]
  centers.append(center)
  diameters.append(span)
  radius = maxf(radius, center.length() + span)
 # Include the batch extent so edge instances aren't culled at the center cutoff.
 visibility_range_end = maxf(2.5 * cuts.y, 54.0) + radius
 visibility_range_end_margin = 3.0
 _process(0.0)

func _process(_dt: float) -> void:
 var camera := get_viewport().get_camera_3d()
 if not camera or centers.is_empty():
  return
 var viewport_size := get_viewport().get_visible_rect().size
 var projection := camera.get_camera_projection()
 var view := camera.global_transform.affine_inverse() * global_transform
 if current >= 0 and view == last_view and viewport_size == last_size and projection == last_projection:
  return
 last_view = view
 last_size = viewport_size
 last_projection = projection
 var pixels := viewport_size.y * absf(projection.y.y) * 0.5
 var largest := 0.0
 var orthographic := camera.projection == Camera3D.PROJECTION_ORTHOGONAL
 var aspect := viewport_size.aspect()
 var half_y := viewport_size.y * 0.5 / pixels
 for i in centers.size():
  var p := view * centers[i]
  var span := diameters[i]
  if -p.z + span < camera.near:
   continue
  var depth := 1.0 if orthographic else maxf(camera.near, -p.z)
  var half_height := depth * half_y
  if absf(p.x) > half_height * aspect + span or absf(p.y) > half_height + span:
   continue
  largest = maxf(largest, span * pixels / depth)
  if largest >= thresholds.x * (1.0 + hysteresis):
   break
 var high := thresholds.x
 var medium := thresholds.y
 if current >= 0:
  high *= 1.0 - hysteresis if current == 0 else 1.0 + hysteresis
  medium *= 1.0 + hysteresis if current == 2 else 1.0 - hysteresis
 var next := 0 if largest >= high else (1 if largest >= medium else 2)
 if current != next:
  multimesh.mesh = levels[next]
  current = next
