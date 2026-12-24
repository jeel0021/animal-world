extends SkeletonModifier3D
## Give a sleeve room to swing. Runs before contacts and hand props, never on a ride.
## Degrees of abduction at the shoulder in walk, run, punch and guard respectively.
const TURNS := {
	"Eagle": [24, 32, 24, 0],
	"Parrot": [24, 24, 24, 0],
	"BuffaloCow": [16, 20, 20, 12],
	"SheGoat": [8, 8, 8, 0],
	"LangurNurse": [8, 4, 12, 0],
	"SheWolf": [8, 0, 16, 0],
	"Fox": [8, 4, 8, 0],
	"Goat": [8, 8, 8, 0],
	"Buffalo": [20, 20, 31, 8],
	"Langur": [4, 0, 0, 0],
	"Lion": [4, 0, 4, 0],
	"Lioness": [8, 0, 4, 0],
	"Wolf": [4, 4, 8, 0],
	"Peahen": [8, 4, 12, 0],
	"Macaque": [8, 4, 8, 0],
	"Rhino": [16, 10, 30, 4],
	"Nilgai": [8, 4, 8, 0],
}
var who: String
var motion: AnimationPlayer
var _chest: int
var _arms: Array[Vector2i] = []


func _ready() -> void:
	var skeleton := get_skeleton()
	_chest = skeleton.find_bone("Chest")
	for side in ["L", "R"]:
		_arms.append(Vector2i(skeleton.find_bone("UpperArm" + side), skeleton.find_bone("LowerArm" + side)))


func _process_modification_with_delta(_delta: float) -> void:
	var slot: int
	match motion.current_animation:
		"walk":
			slot = 0
		"run", "sprint", "run_scared":
			slot = 1
		"punch", "punch_2", "hook", "uppercut", "heavy":
			slot = 2
		"block", "block_hit", "fight_idle", "fight_left", "fight_right", "fight_forward", "fight_back":
			slot = 3
		_:
			return
	var angle := deg_to_rad(float(TURNS[who][slot]))
	if angle == 0.0:
		return
	var skeleton := get_skeleton()
	var wide := who == "Rhino" and (slot == 1 or slot == 2)
	var right := Vector3.RIGHT
	if wide and slot == 2:
		# Follow the chest as it turns into the punch.
		right = skeleton.get_bone_global_pose(_chest).basis * skeleton.get_bone_global_rest(_chest).basis.inverse() * right
	for pair in _arms:
		var top := skeleton.get_bone_global_pose(pair.x)
		var elbow := skeleton.get_bone_global_pose(pair.y)
		var outward := right if pair == _arms[0] else -right
		var axis := (elbow.origin - top.origin).cross(outward)
		if axis.length_squared() < 0.000001:
			continue
		axis = axis.normalized()
		top.basis = Basis(axis, angle) * top.basis
		skeleton.set_bone_global_pose(pair.x, top)
		elbow = skeleton.get_bone_global_pose(pair.y)
		elbow.basis = Basis(axis, (-0.6 if wide else -0.55) * angle) * elbow.basis
		if wide:
			# Keep the closed fingers outside the vest.
			var bend := elbow.basis.y.cross(outward).normalized()
			if not bend.is_zero_approx():
				elbow.basis = Basis(bend, deg_to_rad(12.0 if slot == 1 else 18.0)) * elbow.basis
		skeleton.set_bone_global_pose(pair.y, elbow)
