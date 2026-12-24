extends SkeletonModifier3D
## Apply after UpperBody. A walk keeps its stride, chest sway and free arm.
## attach(body.char_instance, body.current_char, "Briefcase") or "" to clear.

const Grips := preload("res://scripts/held_poses.gd")
const PATH := "res://assets/hand_bits/HandBits"
static var _meshes: Dictionary = {}

var _turns: Dictionary = {}
var _socket: int
var _offset: Transform3D
var _item: MeshInstance3D
var _motion: AnimationPlayer
var _who := ""
var _name := ""
var _normal := ""
var _clip := ""


static func attach(model: Node3D, who: String, item: String) -> void:
	var skeleton := model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var old := skeleton.get_node_or_null("Held")
	if old:
		skeleton.remove_child(old)
		old.queue_free()
	if not Grips.HOLDS.has(who) or not Grips.HOLDS[who].has(item):
		return
	if _meshes.is_empty():
		var source := (load(PATH + ".glb") as PackedScene).instantiate()
		for part: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
			_meshes[String(part.name)] = part.mesh
		source.free()
	var holder := new()
	holder.name = "Held"
	holder._who = who
	holder._normal = item
	holder._motion = model.get_node("Motion")
	holder._item = MeshInstance3D.new()
	holder._item.material_override = load(PATH + ".tres") as Material
	holder.add_child(holder._item)
	var body := model.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	holder._item.visibility_range_end = body.visibility_range_end
	skeleton.add_child(holder)
	holder.carry(item)


func carry(item: String, clip := "") -> void:
	_clip = clip
	if item == _name:
		return
	_name = item
	_item.visible = false
	_item.mesh = null
	if not Grips.HOLDS[_who].has(item):
		return
	var skeleton := get_skeleton()
	_turns.clear()
	var row: Array = Grips.HOLDS[_who][item]
	var groups: Array = row[0]
	for key: String in groups:
		var turns: Dictionary = Grips.TURNS[key]
		for bone: String in turns:
			var q: Array = turns[bone]
			_turns[skeleton.find_bone(bone)] = Quaternion(q[1], q[2], q[3], q[0]).normalized()
	_socket = skeleton.find_bone("Socket_Head" if groups.is_empty() else "Socket_HandR")
	var p: Array = row[1]
	var a: Array = row[2]
	# glTF converts the mesh to Y up. The socket's own axes stay bone-local.
	var turn := Basis.from_euler(Vector3(a[0], a[1], a[2]) * (PI / 180.0), EULER_ORDER_ZYX)
	_offset = Transform3D(turn * Basis(Vector3.RIGHT, PI / 2), Vector3(p[0], p[1], p[2]))
	_item.mesh = _meshes[item]


func restore() -> void:
	carry(_normal)


func _process_modification_with_delta(_delta: float) -> void:
	_item.visible = _item.mesh != null and (_motion.current_animation in ["idle", "walk"] or (_clip != "" and _motion.current_animation == _clip))
	if not _item.visible:
		return
	var skeleton := get_skeleton()
	for index: int in _turns:
		skeleton.set_bone_pose_rotation(index, _turns[index])
	_item.transform = skeleton.get_bone_global_pose(_socket) * _offset
