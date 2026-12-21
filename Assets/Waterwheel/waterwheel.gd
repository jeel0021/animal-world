@tool
extends Node3D

# Shaft centre is the origin. Place 1.35 m above water for 45 cm immersion.
# Positive rpm carries the lower paddles along local +X.
@export_range(-60.0, 60.0, 0.1, "or_greater", "or_less") var spin_rpm := 0.0
const PARTS: MeshLibrary = preload("res://Assets/Waterwheel/parts.res")
const CUTS := [24.0, 45.0]
const MARGIN := 0.10
var lod := -1
@onready var rotor: Node3D = $Rotor
@onready var parts: Array[MeshInstance3D] = [$Rotor/Wheel, $Rotor/Axle, $Bearing_A, $Bearing_B]

func _ready() -> void:
 _select_lod()
 set_process(not Engine.is_editor_hint())

func _process(delta: float) -> void:
 if spin_rpm != 0.0:
  rotor.rotate_z(spin_rpm * TAU * delta / 60.0)
 _select_lod()

func _select_lod() -> void:
 var camera := get_viewport().get_camera_3d()
 var distance := 0.0
 if camera and not Engine.is_editor_hint():
  # Equivalent distance at 75 degrees vertical FOV for the same projected size.
  var height := camera.get_viewport().get_visible_rect().size.y
  var width := camera.get_viewport().get_visible_rect().size.x
  var scale_y := height / width if camera.keep_aspect == Camera3D.KEEP_WIDTH else 1.0
  var span := camera.size if camera.projection == Camera3D.PROJECTION_ORTHOGONAL else (
   2.0 * camera.global_position.distance_to(global_position) * tan(deg_to_rad(camera.fov * 0.5)))
  distance = span * scale_y / (2.0 * tan(deg_to_rad(37.5)) * global_basis.y.length())
 var next := maxi(lod, 0)
 var margin := MARGIN if lod >= 0 else 0.0
 while next < CUTS.size() and distance > CUTS[next] * (1.0 + margin):
  next += 1
 while next > 0 and distance < CUTS[next - 1] * (1.0 - margin):
  next -= 1
 if next == lod:
  return
 lod = next
 for part in parts:
  part.mesh = PARTS.get_item_mesh(PARTS.find_item_by_name("%s_LOD%d" % [part.name, lod]))
