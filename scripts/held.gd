extends SkeletonModifier3D
## Apply after UpperBody. A walk keeps its stride, chest sway and free arm.
## attach(body.char_instance, body.current_char, "Briefcase") or "" to clear.

const Grips := preload("res://scripts/held_poses.gd")
const Things := preload("res://scripts/things.gd")
const PATH := "res://assets/hand_bits/HandBits"
static var _meshes: Dictionary = {}

var contact: SkeletonModifier3D
var _turns: Dictionary = {}
var _socket: int
var _offset: Transform3D
var _item: MeshInstance3D
var _motion: AnimationPlayer
var _who := ""
var _name := ""
var _normal := ""
var _clip := ""
var _mission := false
var _palms: Array[int] = []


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
	_palms.clear()
	if item in ["CrateWood", "CrateFish"]:
		_turns.clear()
		_box_pose(get_skeleton())
		_item.mesh = Things.mesh(item)
		_item.material_override = preload("res://assets/mission_props/MissionProps.tres")
		return
	_item.material_override = preload("res://assets/hand_bits/HandBits.tres")
	if not Grips.HOLDS[_who].has(item):
		return
	_pose(Grips.HOLDS[_who][item])
	_item.mesh = _meshes[item]


func _pose(row: Array) -> void:
	var skeleton := get_skeleton()
	_turns.clear()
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


func restore() -> void:
	carry(_normal)


## Mission meshes belong to the running job and never enter the crowd cache.
static func mission(model: Node3D, who: String, item: String, mesh: Mesh, paint: Material) -> SkeletonModifier3D:
	var skeleton := model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var holder := new()
	holder._mission = true
	holder._motion = model.get_node("Motion")
	holder._item = MeshInstance3D.new()
	holder._item.mesh = mesh
	holder._item.material_override = paint
	holder._item.hide()
	holder.add_child(holder._item)
	skeleton.add_child(holder)
	var grip := "Briefcase"
	if item == "FlagPole":
		grip = "UmbrellaOpen"
	elif item in ["TeaGlass", "CameraSmall", "Newspaper"]:
		grip = item
	elif item in ["Megaphone", "CheckPost"]:
		grip = "TeaGlass"
	elif item in ["CrateWood", "CrateFish", "ParcelStack", "SackRice", "MilkCan", "TyreSpare"]:
		holder._box_pose(skeleton)
		return holder
	# Use the matching body size for heroes without a dedicated town pose.
	var size := preload("res://scripts/heroes.gd").size_of(who)
	var fallback: String = {"Female":"Fox", "Bear":"Buffalo", "SheBear":"Buffalo", "Doe":"Fox"}.get(size, "Goat")
	var poses: Dictionary = Grips.HOLDS.get(who, {})
	holder._pose(poses.get(grip, Grips.HOLDS[fallback][grip]))
	if item == "FlagPole":
		# The pole is left of centre and the standing base is below the grip.
		holder._offset = holder._offset.translated_local(Vector3(0.48, -0.72, 0))
	elif item == "CheckPost":
		holder._offset = holder._offset.translated_local(Vector3(0, -0.37, 0))
	return holder


## Keep the stride and chest motion, taking only the arms from this body's carry clip.
func _box_pose(skeleton: Skeleton3D) -> void:
	var clip := _motion.get_animation("carry_box")
	for side in ["L", "R"]:
		_palms.append(skeleton.find_bone("Middle" + side))
		var shoulder := skeleton.find_bone("Shoulder" + side)
		for track in clip.get_track_count():
			if clip.track_get_type(track) != Animation.TYPE_ROTATION_3D:
				continue
			var bone := skeleton.find_bone(clip.track_get_path(track).get_concatenated_subnames())
			var parent := bone
			while parent >= 0 and parent != shoulder:
				parent = skeleton.get_bone_parent(parent)
			if parent == shoulder:
				_turns[bone] = clip.rotation_track_interpolate(track, 0.0)


func _process_modification_with_delta(_delta: float) -> void:
	var animation := _motion.current_animation
	if _mission:
		_item.visible = not animation.begins_with("drive_") and animation != "sit_passenger"
	else:
		_item.visible = _item.mesh != null and (animation in ["idle", "walk"] or (_clip != "" and animation == _clip))
	if not _item.visible:
		return
	var skeleton := get_skeleton()
	if animation == "drink_tea" and contact:
		_item.transform = tea_pose(contact)
		return
	for index: int in _turns:
		skeleton.set_bone_pose_rotation(index, _turns[index])
	if _palms.is_empty():
		_item.transform = skeleton.get_bone_global_pose(_socket) * _offset
	else:
		var left := skeleton.get_bone_global_pose(_palms[0]).origin
		var right := skeleton.get_bone_global_pose(_palms[1]).origin
		var across := (left - right).normalized()
		var front := across.cross(skeleton.global_basis.inverse() * Vector3.UP).normalized()
		_item.transform = Transform3D(Basis(across, front.cross(across), front), (left + right) * 0.5)


# Follow the fingers during a sip.
static func tea_pose(grip: SkeletonModifier3D) -> Transform3D:
	var rig := grip.get_skeleton()
	var index := rig.get_bone_global_pose(rig.find_bone("IndexR")).origin
	var pinky := rig.get_bone_global_pose(rig.find_bone("PinkyR")).origin
	var axis := (index - pinky).normalized()
	return Transform3D(Basis(Quaternion(Vector3.UP, axis)), grip._fist("R") + axis * 0.006)
