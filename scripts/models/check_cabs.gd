extends SceneTree
## Run after importing the project. The optional user argument is the absolute
## directory for solved driver poses, followed by any body names to check.
const Vehicles := preload("res://scripts/vehicles.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Contact := preload("res://scripts/contact.gd")
const Vehicle := preload("res://scripts/vehicle_controller.gd")
const EXCLUDED := ["motorcycle","scooter"]
const DIRECTIONS := [Vector3.LEFT,Vector3.RIGHT,Vector3.UP,Vector3.BACK,Vector3.FORWARD]
const TOLERANCE := .01

# The engine restores the pre-modifier skeleton after rendering. These
# headless checks call the solver directly, so restore the pose explicitly.
func save_bone_poses(skeleton: Skeleton3D) -> Array[Transform3D]:
	var poses: Array[Transform3D] = []
	for i in skeleton.get_bone_count():
		poses.append(skeleton.get_bone_pose(i))
	return poses


func restore_bone_poses(skeleton: Skeleton3D, poses: Array[Transform3D]) -> void:
	for i in poses.size():
		var pose := poses[i]
		skeleton.set_bone_pose_position(i,pose.origin)
		skeleton.set_bone_pose_rotation(i,pose.basis.get_rotation_quaternion())
		skeleton.set_bone_pose_scale(i,pose.basis.get_scale())


func _initialize() -> void:
	run.call_deferred()

func shell(model: Node3D) -> TriangleMesh:
	var mesh: MeshInstance3D = model.find_child("*_Shell",false,false)
	if mesh==null:
		mesh = model.find_child("Body",true,false)
	assert(mesh!=null)
	var space := model.global_transform.affine_inverse()*mesh.global_transform
	var faces := space*mesh.mesh.get_faces()
	var result := TriangleMesh.new()
	var valid := result.create_from_faces(faces)
	assert(valid)
	return result

# Trace from outside so the result is the visible skin. A ray through
# an opening can hit the opposite panel or the floor. Ignore those hits,
# together with the exact window span discarded by driver_windows.gdshader.
func measure(solid: TriangleMesh, car: Node3D, p: Vector3, side: int) -> float:
	var axis: Vector3 = DIRECTIONS[side]
	var edge := p - axis*axis.dot(p)
	var hit := solid.intersect_segment(edge+axis*12.0,edge-axis*12.0)
	if hit.is_empty():
		return 0
	var q: Vector3 = hit.position
	if car.model.has_node("Window_Upper"):
		var lower: Vector3 = car.model.get_node("Window_Lower").position
		var upper: Vector3 = car.model.get_node("Window_Upper").position
		if q.y > lower.y and q.y < upper.y and q.z > upper.z:
			return 0
	if side<2 and q.dot(axis)<car.half_size.x*.63:
		return 0
	if side==2 and q.y<car.seat_driver.position.y+.53:
		return 0
	if side==3 and q.z<car.seat_driver.position.z+.30:
		return 0
	if side==4 and q.z>car.seat_driver.position.z-.40:
		return 0
	return maxf(0,(p-q).dot(axis))

func skin_pose(actor: Node3D, skeleton: Skeleton3D, model: Node3D) -> Array:
	var body := actor.find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
	var matrices: Array[Transform3D] = []
	var labels := PackedStringArray()
	var local := model.global_transform.affine_inverse()*skeleton.global_transform
	for k in body.skin.get_bind_count():
		var id := body.skin.get_bind_bone(k)
		if id<0:
			id = skeleton.find_bone(body.skin.get_bind_name(k))
		matrices.append(local*skeleton.get_bone_global_pose(id)*body.skin.get_bind_pose(k))
		labels.append(skeleton.get_bone_name(id))
	var points := PackedVector3Array()
	var owners := PackedStringArray()
	for surface in body.mesh.get_surface_count():
		var arrays := body.mesh.surface_get_arrays(surface)
		var rest: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var influences := weights.size()/rest.size()
		if influences==0:
			continue
		var morphs := body.mesh.surface_get_blend_shape_arrays(surface)
		for i in rest.size():
			var vertex := rest[i]
			for b in morphs.size():
				var value := body.get_blend_shape_value(b)
				if absf(value)>.0001:
					var positions: PackedVector3Array = morphs[b][Mesh.ARRAY_VERTEX]
					vertex += (positions[i]-rest[i])*value
			var p := Vector3.ZERO
			var max_weight := 0.0
			var label := ""
			for j in range(i*influences,(i+1)*influences):
				p += matrices[indices[j]]*vertex*weights[j]
				if weights[j]>max_weight:
					max_weight = weights[j]
					label = labels[indices[j]]
			points.append(p)
			owners.append(label)
	return [points,owners]

func save_pose(actor: Node3D, label: String, kind: String, turn: int) -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		return
	DirAccess.make_dir_recursive_absolute(args[0])
	var skeleton := actor.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
	var bones := {}
	for b in skeleton.get_bone_count():
		var q := skeleton.get_bone_pose_rotation(b)
		var t := skeleton.get_bone_pose_position(b)
		bones[skeleton.get_bone_name(b)] = [q.x,q.y,q.z,q.w,t.x,t.y,t.z]
	var file := FileAccess.open("%s/%s_%s_%d.json" % [args[0],label,kind,turn],FileAccess.WRITE)
	var body := actor.find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
	var shapes := {}
	for k in body.get_blend_shape_count():
		shapes[str(body.mesh.get_blend_shape_name(k))] = body.get_blend_shape_value(k)
	file.store_string(JSON.stringify([[actor.position.x,actor.position.y,actor.position.z],bones,shapes]))

func run() -> void:
	var failures := 0
	var count := 0
	var audit: Array = Heroes.HEROES.keys()+Heroes.OUTFITS.keys()+Heroes.PEOPLE.keys()
	var args := OS.get_cmdline_user_args()
	if args.size()>1:
		audit = Array(args).slice(1)
	for who: String in audit:
		var actor := Heroes.create(who)
		var skeleton := actor.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
		var contact := Contact.new()
		skeleton.add_child(contact)
		var motion := actor.get_node("Motion") as AnimationPlayer
		for kind: String in Vehicles.VEHICLES:
			if kind in EXCLUDED:
				continue
			var car := Vehicle.new()
			car.vehicle_kind = kind
			root.add_child(car)
			car.set_physics_process(false)
			car.seat_driver.add_child(actor)
			actor.position = Vector3(0,Heroes.seat_height(who,car.get_drive_anim(),kind),0)
			var solid := shell(car.model)
			var mesh := actor.find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
			var wings := mesh.find_blend_shape_by_name("Wings")
			if wings>=0:
				assert(is_zero_approx(mesh.get_blend_shape_value(wings)),who+" must enter with folded wings")
			contact.hold(car.model,car.turner_rest)
			for turn in [0,1,-1]:
				car._move_parts(.2,turn)
				motion.play(car.get_drive_anim())
				motion.seek(0,true)
				await process_frame
				motion.seek(0,true)
				var animated := save_bone_poses(skeleton)
				contact._process_modification_with_delta(.016)
				var points: Array = skin_pose(actor,skeleton,car.model)
				var gaps := PackedFloat32Array([0,0,0,0,0])
				var labels := PackedStringArray(["","","","",""])
				for i in points[0].size():
					var p: Vector3 = points[0][i]
					for side in DIRECTIONS.size():
						var penetration := measure(solid,car,p,side)
						if penetration>gaps[side]:
							gaps[side] = penetration
							labels[side] = "%s %s" % [points[1][i],p]
				print("CAB\t",who,"\t",kind,"\t",turn,"\t",gaps,"\t",labels,"\t",contact.miss)
				count += 1
				if Array(gaps).max()>TOLERANCE or contact.miss>TOLERANCE:
					failures += 1
				save_pose(actor,who,kind,turn)
				restore_bone_poses(skeleton,animated)
			contact.let_go()
			actor.get_parent().remove_child(actor)
			car.free()
		actor.free()
	print("CAB CHECK ",count," steering poses, ",failures," over ",TOLERANCE," m")
	quit(1 if failures else 0)
