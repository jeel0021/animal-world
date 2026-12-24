extends SkeletonModifier3D
## Keeps a driver's hands and feet on the vehicle. The riding clips already hold it for the six hero bodies, so this
## only has work to do while the bar turns, or when somebody has longer or shorter arms than the clip was made for.
## Every vehicle names the places: Socket_Grip_L/R in the middle of the bar, Socket_Peg_L/R under the ball of the foot.

const FINGERS := ["Index", "Middle", "Ring", "Pinky"]

var _ride := ""
var _vehicle_kind := ""
var rail: Node3D
var rail_frame := 0.0
var _grips := {}  # side -> Node3D
var _pegs := {}
var _turner: Node3D  # the bar or wheel that carries both grips
var _turner_rest: Basis
var _bones := {}
var miss := 0.0  ## metres that a hand or foot is short of its place. The app test reads this.
var _balls := {}  # side -> ball of the foot seen from the foot bone


func _ready() -> void:
	var skeleton := get_skeleton()
	for bone in skeleton.get_bone_count():
		_bones[skeleton.get_bone_name(bone)] = bone
	for side in ["L", "R"]:
		var ball := skeleton.get_bone_global_rest(_bones["Toes" + side]).origin
		_balls[side] = skeleton.get_bone_global_rest(_bones["Foot" + side]).affine_inverse() * Vector3(ball.x, 0.0, ball.z)
	active = false


func hold(model: Node3D, turner_rest: Basis) -> void:
	_ride = model.get_meta("ride","")
	_vehicle_kind = model.get_meta("vehicle_kind","")
	for side in ["L", "R"]:
		_grips[side] = model.find_child("Socket_Grip_" + side)
		_pegs[side] = model.find_child("Socket_Peg_" + side)
	_turner = _grips.L.get_parent()
	_turner_rest = turner_rest
	active = true


func let_go() -> void:
	rail = null
	rail_frame = 0
	active = false
	_turner = null
	_grips.clear()
	_pegs.clear()


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	var here := skeleton.global_transform.affine_inverse()
	if rail != null:
		# The hand slides vertically while the feet take the two steps.
		miss = 0.0
		var weight := smoothstep(3,8,rail_frame)*smoothstep(29,23,rail_frame)
		if weight > 0:
			var fist := _fist("L")
			var hand := skeleton.get_bone_global_pose(_bones.HandL)
			var target := here * rail.global_position
			var top := rail.get_node("../Cab_Top") as Node3D
			target.y = clampf(fist.y,target.y+.94,(here*top.global_position).y-.025)
			_reach("UpperArmL","LowerArmL","HandL",hand.origin+(target-fist)*weight,hand.basis)
		return
	if _turner == null:
		return
	_fit_cabin(skeleton)
	_place_tail(skeleton)
	var column := (here * (_turner.get_parent() as Node3D).global_transform).basis.orthonormalized()
	var turn := column * _turner.basis * _turner_rest.inverse() * column.inverse()
	miss = 0.0
	for side in ["L", "R"]:
		var foot := skeleton.get_bone_global_pose(_bones["Foot" + side])
		_reach("UpperLeg" + side, "LowerLeg" + side, "Foot" + side, here * _pegs[side].global_position - foot.basis * _balls[side], foot.basis)
		var hand := skeleton.get_bone_global_pose(_bones["Hand" + side])
		var fist := _fist(side) - hand.origin
		_reach("UpperArm" + side, "LowerArm" + side, "Hand" + side, here * _grips[side].global_position - turn * fist, turn * hand.basis, _elbow(side))


# Torso movement belongs to the seated pose. Leave the pelvis on the
# cushion and solve the limbs back onto the wheel and pedals afterwards.
func _fit_cabin(skeleton: Skeleton3D) -> void:
	var body: String = skeleton.get_meta("body_size","")
	if _vehicle_kind in ["hatchback","police_car"]:
		var lean := -.20 if body=="Bear" else -.075
		_turn_bone(skeleton,"Spine",Vector3.BACK,lean)
		if body=="Bear":
			_turn_bone(skeleton,"Chest",Vector3.RIGHT,.21)
	elif _vehicle_kind!="auto_rickshaw":
		return
	if body=="Stag":
		# The antlers lie diagonally under the roof. Roll the upper
		# body around its forward axis so the driver still looks ahead.
		var lean := Vector3(-.10,-.35,-.55)
		if _vehicle_kind=="police_car":
			lean.z = -.40
		elif _vehicle_kind=="auto_rickshaw":
			lean = Vector3(.08,.35,.70)
		_turn_bone(skeleton,"Spine",Vector3.BACK,lean.x)
		_turn_bone(skeleton,"Neck",Vector3.BACK,lean.y)
		_turn_bone(skeleton,"Head",Vector3.BACK,lean.z)


func _turn_bone(skeleton: Skeleton3D, label: String, axis: Vector3, angle: float) -> void:
	var id: int = _bones[label]
	var pose := skeleton.get_bone_global_pose(id)
	pose.basis = Basis(axis,angle)*pose.basis
	skeleton.set_bone_global_pose(id,pose)


func _elbow(side: String) -> Vector3:
	if side=="R" and _vehicle_kind in ["hatchback","police_car"]:
		return Vector3(.32,-1,-.20)
	return Vector3.ZERO


# First direction through each coat vent, number of bones before the
# bend, then direction around the edge of the saddle. In skeleton space.
const SADDLE := {
	"Male":[Vector3(0,.4,-1),1,Vector3(-1,.2,-.52)],
	"Female":[Vector3(0,0,-1),1,Vector3(-1,.06,-.12)],
	"Doe":[Vector3(-.15,-.4,-1),6,Vector3(-1,.28,.15)],
	"Stag":[Vector3(-.15,-.4,-1),5,Vector3(-1,.28,-.52)],
	"Bear":[Vector3(-.36,-1.4,-1),4,Vector3(-1,-.2,.15)],
	"SheBear":[Vector3(-.36,-1.4,-1),4,Vector3(-1,-.2,.15)],
}

# Vent direction, number of bones before the bend and direction across the seat.
const CAB_TAIL := {
	"Male": [Vector3(-3,0,-1),1,Vector3(1,.4,.38)],
	"Female": [Vector3(-3,.5,-1),1,Vector3(1,-.2,0)],
	"Doe": [Vector3(-3,-.5,-1),1,Vector3(1,-.2,.38)],
	"Stag": [Vector3(-3,-.5,-1),1,Vector3(1,-.2,.38)],
	"Bear": [Vector3(.85,.32,.55),8,Vector3.ZERO],
	"SheBear": [Vector3(-3,-.5,-1),1,Vector3(1,-.2,.38)],
}

# Preserve each bone length. In a cab the tail turns over the next seat.
func _place_tail(skeleton: Skeleton3D) -> void:
	if not _bones.has("Tail0") or skeleton.has_meta("tail_inside"):
		return
	var size: String = skeleton.get_meta("body_size","Male")
	if _ride=="drive_bike" and size in ["Male","Female"]:
		return
	var curve: Array = SADDLE[size] if _ride == "drive_scooter" else CAB_TAIL[size]
	if size=="Female" and _vehicle_kind=="hatchback":
		curve = [Vector3(-7,-.6,-1),1,Vector3(1,.55,.38)]
	elif size=="Female" and _ride=="drive_car":
		curve = [Vector3(-3,0,-1),1,Vector3(1,.4,.38)]
	elif size=="Bear" and _vehicle_kind=="tractor":
		curve = [Vector3(-3,1,-1),1,Vector3(1,.4,.38)]
	for i in 8:
		var index: int = _bones["Tail"+str(i)]
		var bone := skeleton.get_bone_global_pose(index)
		var aim := Vector3(1,.15,-.08)
		if _ride == "drive_bike":
			aim = Vector3(0,-.33 if size=="Bear" else -.30,-1)
		elif _ride == "drive_scooter":
			aim = curve[0] if i<curve[1] else curve[2]
			if curve[1]==1 and i>=3:
				aim = Vector3(-.65,-1,.22) if i==3 else Vector3(-.05,-1,.08)
		elif i<curve[1]:
			aim = curve[0]
		elif i<4:
			aim = curve[2]
		elif i<6:
			aim = Vector3(.20,.40 if size=="Female" and _vehicle_kind=="hatchback" else 1.0,.30)
		else:
			aim = Vector3(-.95,.4,.18)
		var rest := skeleton.get_bone_global_rest(index).basis.orthonormalized()
		bone.basis = Basis(Quaternion(rest.y,aim.normalized()))*rest
		skeleton.set_bone_global_pose(index,bone)


## Middle of the bar that the closed fingers go round. The bar touches the first two joints of every finger.
func _fist(side: String) -> Vector3:
	var skeleton := get_skeleton()
	var middle := Vector3.ZERO
	for finger: String in FINGERS:
		var a := skeleton.get_bone_global_pose(_bones[finger + side]).origin
		var b := skeleton.get_bone_global_pose(_bones[finger + "2" + side]).origin
		var c := skeleton.get_bone_global_pose(_bones[finger + "3" + side]).origin
		var first := b - a
		var second := c - b
		var bend := maxf(first.angle_to(second), 0.2)
		var half := first.length() / 2.0
		var next := second.length() / 2.0
		var m := (half + next) / tan(bend)
		var away := (m + sqrt(m * m + 4.0 * half * next)) / 2.0
		middle += a + first / 2.0 + (second - second.project(first)).normalized() * away
	return middle / FINGERS.size()


## Turns two bones so that the end arrives, with the elbow or knee pointing the way it already does.
func _reach(upper: String, lower: String, end: String, target: Vector3, end_basis: Basis, pole := Vector3.ZERO) -> void:
	var skeleton := get_skeleton()
	var top := skeleton.get_bone_global_pose(_bones[upper])
	var mid := skeleton.get_bone_global_pose(_bones[lower])
	var tip := skeleton.get_bone_global_pose(_bones[end]).origin
	var a := top.origin.distance_to(mid.origin)
	var b := mid.origin.distance_to(tip)
	var way := target - top.origin
	var far := clampf(way.length(), absf(a - b) + 0.001, (a + b) * 0.999)
	miss = maxf(miss, absf(way.length() - far))
	way = way.normalized()
	var old := (tip - top.origin).normalized()
	var side := Quaternion(old, way) * (mid.origin - top.origin)
	side = (side - side.project(way)).normalized()
	if pole != Vector3.ZERO:
		side = (pole-pole.project(way)).normalized()
	var along := (a * a + far * far - b * b) / (2.0 * far)
	var joint := top.origin + way * along + side * sqrt(maxf(0.0, a * a - along * along))
	var goal := top.origin + way * far
	top.basis = Basis(Quaternion((mid.origin - top.origin).normalized(), (joint - top.origin).normalized())) * top.basis
	var bent := Basis(Quaternion((tip - mid.origin).normalized(), (goal - joint).normalized())) * mid.basis
	skeleton.set_bone_global_pose(_bones[upper], top)
	skeleton.set_bone_global_pose(_bones[lower], Transform3D(bent, joint))
	skeleton.set_bone_global_pose(_bones[end], Transform3D(end_basis, goal))
