extends Node
## Keeps the shoulder round while an arm goes up. Blends in the shapes ArmUpL and ArmUpR that
## scripts/hero/shoulders.py gives every body. Works on the final pose, after contacts and hand props.
const FROM := 40.0  # degrees between the upper arm and straight down the chest
const FULL := 140.0
var mesh: MeshInstance3D
var _skeleton: Skeleton3D
var _chest: int
var _arms: Array[Vector3i] = []  # upper arm, lower arm, shape


func _ready() -> void:
	_skeleton = mesh.get_node(mesh.skeleton)
	_chest = _skeleton.find_bone("Chest")
	for side in ["L", "R"]:
		_arms.append(Vector3i(_skeleton.find_bone("UpperArm" + side), _skeleton.find_bone("LowerArm" + side), mesh.find_blend_shape_by_name("ArmUp" + side)))
	_skeleton.skeleton_updated.connect(_follow)


func _follow() -> void:
	if not mesh.is_visible_in_tree():
		return
	var chest := _skeleton.get_bone_global_pose(_chest).basis * _skeleton.get_bone_global_rest(_chest).basis.inverse()
	for arm in _arms:
		var way := chest.inverse() * (_skeleton.get_bone_global_pose(arm.y).origin - _skeleton.get_bone_global_pose(arm.x).origin)
		var amount := smoothstep(FROM, FULL, rad_to_deg(way.angle_to(Vector3.DOWN)))
		if absf(amount - mesh.get_blend_shape_value(arm.z)) > 0.004:
			mesh.set_blend_shape_value(arm.z, amount)
