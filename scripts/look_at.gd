extends SkeletonModifier3D
## Attach one per character. The player assigns four nearby modifiers at 5 Hz.
const FREE := ["idle", "walk", "run", "sprint", "run_scared", "fight_idle", "fight_left", "fight_right", "fight_forward", "fight_back"]
var body: CharacterBody3D
var _target_id := 0
var _clock := 0.0
var _blink := 0.0
var _scan_in := 0.0
var _yaw := 0.0
var _pitch := 0.0
var _lean := Vector2.ZERO
var _previous := Vector3.ZERO
var _bones := {}

func _ready() -> void:
	assert(body != null)
	for bone in ["Chest", "Head", "EyeL", "EyeR", "LidL", "LidR"]:
		_bones[bone] = get_skeleton().find_bone(bone)
	add_to_group("gaze_modifiers")
	_blink = randf_range(0.5, 4.0)
	active = body.has_method("trigger_jump")
	set_process(active)

func _process(delta: float) -> void:
	_scan_in -= delta
	if _scan_in > 0.0:
		return
	_scan_in = 0.2
	var layers := get_tree().get_nodes_in_group("gaze_modifiers")
	var near: Array[Node] = []
	var distances: Array[float] = []
	for layer in layers:
		if layer == self:
			continue
		var other: CharacterBody3D = layer.body
		if not other.is_visible_in_tree() or not other.is_in_group("characters"):
			continue
		var d := body.global_position.distance_squared_to(other.global_position)
		var index := distances.bsearch(d)
		if index < 4:
			distances.insert(index, d)
			near.insert(index, layer)
			if near.size() > 4:
				near.pop_back()
				distances.pop_back()
	var people := get_tree().get_nodes_in_group("characters")
	people.append_array(get_tree().get_nodes_in_group("danger"))
	for layer in layers:
		var enabled := layer == self or near.has(layer)
		if enabled and not layer.active:
			layer._previous = layer.body.velocity
		layer.active = enabled
		if enabled:
			layer._choose(people)

func _choose(people: Array[Node]) -> void:
	_target_id = 0
	var best := 100.0
	for person in people:
		if not person is Node3D or person == body or not person.is_visible_in_tree():
			continue
		var offset: Vector3 = person.global_position - body.global_position
		var score := offset.length_squared()
		if score < 0.01 or score > 100.0 or offset.dot(-body.global_basis.z) < 0.0:
			continue
		if person.is_in_group("danger") or person.reactions.winding_up():
			score *= 0.15
		if score < best:
			best = score
			_target_id = person.get_instance_id()

func _rotate(s: Skeleton3D, bone: String, q: Quaternion) -> void:
	var i: int = _bones[bone]
	var parent := s.get_bone_global_pose(s.get_bone_parent(i)).basis.get_rotation_quaternion()
	s.set_bone_pose_rotation(i, parent.inverse() * q * parent * s.get_bone_pose_rotation(i))

func _process_modification_with_delta(delta: float) -> void:
	if delta <= 0.0:
		return
	var velocity := body.velocity
	var accel := body.global_basis.inverse() * ((velocity - _previous) / delta)
	_previous = velocity
	if body.in_vehicle != null or not body.anim_player.current_animation in FREE:
		_lean = Vector2.ZERO
		return
	var s := get_skeleton()
	_clock += delta
	var wanted := Vector2.ZERO
	var target := instance_from_id(_target_id) as Node3D if _target_id != 0 else null
	if target != null and target.is_inside_tree():
		var d := body.to_local(target.global_position)
		wanted = Vector2(atan2(-d.x, -d.z), atan2(d.y, Vector2(d.x,d.z).length())).limit_length(PI/3)
	var weight := 1.0 - exp(-8.0 * delta)
	_yaw = lerpf(_yaw, wanted.x, weight)
	_pitch = lerpf(_pitch, wanted.y, weight)
	_lean = _lean.lerp(Vector2(-accel.z, accel.x).limit_length(20.0) * 0.008, weight)
	_rotate(s,"Chest",Quaternion.from_euler(Vector3(_lean.x + 0.012*sin(3.5*_clock),0,_lean.y)))
	_rotate(s,"Head",Quaternion.from_euler(Vector3(-_pitch*0.8,_yaw*0.8,0)))
	_blink -= delta
	if _blink < -0.16:
		_blink = randf_range(2.2,5.2)
	for side in ["L","R"]:
		_rotate(s,"Eye"+side,Quaternion.from_euler(Vector3(-_pitch*0.2,_yaw*0.2,0)))
		if _blink < 0.0:
			var i: int = _bones["Lid"+side]
			var closed := s.get_bone_rest(i).basis.get_rotation_quaternion() * Quaternion(Vector3.RIGHT,1.36)
			s.set_bone_pose_rotation(i,s.get_bone_pose_rotation(i).slerp(closed,sin(-_blink*PI/0.16)))
