extends SceneTree
## Run headless after importing the vehicle and hero assets. Pass
## -- "$PWD/tmp/drivers/poses" to save solved poses for driver_check.py.
const Traffic := preload("res://world/traffic.gd")
const Vehicle := preload("res://scripts/vehicle_controller.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Contact := preload("res://scripts/contact.gd")

# Skin the hip and thigh vertices with the post-contact bones. Intersect
# the two lowest sit points with the actual triangles in seat-local space.
class Rider:
	var joints := PackedInt32Array()
	var binds: Array[Transform3D] = []
	var weights: PackedFloat32Array
	var indices: PackedInt32Array
	var vertices: PackedVector3Array
	var steps := TriangleMesh.new()
	var soles := {"L":[],"R":[]}
	var tail_vertices := PackedInt32Array()
	var hips := PackedInt32Array()
	var influences: int
	var surface := TriangleMesh.new()

	func _init(actor: Node3D, skeleton: Skeleton3D) -> void:
		var skin := actor.find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
		var arrays := skin.mesh.surface_get_arrays(0)
		vertices = arrays[Mesh.ARRAY_VERTEX]
		weights = arrays[Mesh.ARRAY_WEIGHTS]
		indices = arrays[Mesh.ARRAY_BONES]
		influences = weights.size()/vertices.size()
		for i in skin.skin.get_bind_count():
			var joint := skin.skin.get_bind_bone(i)
			if joint<0:
				joint = skeleton.find_bone(skin.skin.get_bind_name(i))
			joints.append(joint)
			binds.append(skin.skin.get_bind_pose(i))
		for i in vertices.size():
			var index := i*influences
			for j in influences:
				if weights[i*influences+j]>weights[index]:
					index = i*influences+j
			if skeleton.get_bone_name(joints[indices[index]]) in [&"Hips",&"UpperLegL",&"UpperLegR"]:
				hips.append(i)
			var label := str(skeleton.get_bone_name(joints[indices[index]]))
			if label.begins_with("Tail"):
				tail_vertices.append(i)
			if label.begins_with("Foot") or label.begins_with("Toes"):
				soles[label.right(1)].append(i)

	func cushion(car: Node3D) -> void:
		var triangles := PackedVector3Array()
		for m: MeshInstance3D in car.model.find_children("*","MeshInstance3D",true,false):
			if m.material_override is ShaderMaterial and m.get_parent() is MeshInstance3D:
				continue
			if car.model.has_node("Seat") and car.vehicle_kind not in ["scooter","tractor"] and m.name!="Seat":
				continue
			var local: Transform3D = car.seat_driver.global_transform.affine_inverse()*m.global_transform
			triangles.append_array(local*m.mesh.get_faces())
		surface = TriangleMesh.new()
		var valid := surface.create_from_faces(triangles)
		assert(valid)
		if car.model.has_node("Cab_Start"):
			var start := car.model.get_node("Cab_Start") as Node3D
			steps = TriangleMesh.new()
			valid = steps.create_from_faces((start.global_transform.affine_inverse()*car.seat_driver.global_transform)*triangles)
			assert(valid)

	# Full steering and lean preserve clearances to the luggage and rear
	# wheel in model space. A swept cylinder includes every wheel angle.
	func scooter_clearance(car: Node3D, skeleton: Skeleton3D) -> Vector3:
		var local: Transform3D = car.model.global_transform.affine_inverse()*skeleton.global_transform
		var poses: Array[Transform3D] = []
		for j in joints.size():
			poses.append(local*skeleton.get_bone_global_pose(joints[j])*binds[j])
		var rear := car.model.find_child("Spin_R") as Node3D
		var hub: Vector3 = car.model.to_local(rear.global_position)
		var tyre := rear.find_child("Wheel_R") as MeshInstance3D
		var width := tyre.mesh.get_aabb().size.x*.5
		var radius: float = rear.get_meta("radius")
		var lean: float = car.data.lean
		# Encloses the two overlapping cargo box sections in traffic.py.
		var cargo := AABB(Vector3(-.211,.741,-.944),Vector3(.422,.416,.421))
		var clearance := Vector3.INF
		for i in tail_vertices:
			var point := Vector3.ZERO
			for k in range(i*influences,(i+1)*influences):
				point += poses[indices[k]]*vertices[i]*weights[k]
			var tyre_point := point-hub
			var wheel_gap := maxf(absf(tyre_point.x)-width,Vector2(tyre_point.y,tyre_point.z).length()-radius)
			var road_gap := point.y*cos(lean)-absf(point.x)*sin(lean)
			var cargo_gap := (cargo.position-point).max(point-cargo.end)
			clearance = clearance.min(Vector3(road_gap,wheel_gap,maxf(cargo_gap.x,maxf(cargo_gap.y,cargo_gap.z))))
		return clearance

	func planted(car: Node3D, skeleton: Skeleton3D, frame: int) -> float:
		var start := car.model.get_node("Cab_Start") as Node3D
		var local := start.global_transform.affine_inverse()*skeleton.global_transform
		var transforms: Array[Transform3D] = []
		for j in joints.size():
			transforms.append(local*skeleton.get_bone_global_pose(joints[j])*binds[j])
		var worst := 0.0
		for side in ["L","R"]:
			if side=="L" and (frame<11 or (frame>22 and frame<31)) or side=="R" and frame<23:
				continue
			var best := INF
			for i in soles[side]:
				var p := Vector3.ZERO
				for k in range(i*influences,(i+1)*influences):
					p += transforms[indices[k]]*vertices[i]*weights[k]
				var hit := steps.intersect_segment(p+Vector3.UP*.04,p-Vector3.UP*.04)
				if not hit.is_empty():
					best = minf(best,absf(p.y-hit.position.y))
			worst = maxf(worst,best)
		return worst

	func measure(car: Node3D, skeleton: Skeleton3D) -> Vector2:
		var skin: Array[Transform3D] = []
		var local: Transform3D = car.seat_driver.global_transform.affine_inverse()*skeleton.global_transform
		for i in joints.size():
			skin.append(local*skeleton.get_bone_global_pose(joints[i])*binds[i])
		var points := [Vector3.INF,Vector3.INF]
		for i in hips:
			var p := Vector3.ZERO
			for k in range(i*influences,(i+1)*influences):
				p += skin[indices[k]]*vertices[i]*weights[k]
			var side := int(p.x>0)
			var width := .09 if car.vehicle_kind=="motorcycle" else .14
			if absf(p.x)>.015 and absf(p.x)<width and p.z>-.11 and p.z<.065 and p.y<points[side].y:
				points[side] = p
		var gaps := Vector2.ZERO
		for i in 2:
			var p: Vector3 = points[i]
			assert(p.is_finite())
			var hit := surface.intersect_segment(p+Vector3.UP*.13,p-Vector3.UP*.15)
			gaps[i] = p.y-hit.position.y if not hit.is_empty() else 1
		return gaps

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
	_check.call_deferred()

func _climb() -> void:
	var driver := preload("res://scripts/player_controller.gd").new()
	var stage := Node3D.new()
	root.add_child(stage)
	stage.add_child(driver)
	driver.set_physics_process(false)
	var car := Vehicle.new()
	car.vehicle_kind = "truck"
	root.add_child(car)
	car.set_physics_process(false)
	driver.cab_entered.connect(func(v: CharacterBody3D):
		driver.mount_vehicle(v,v.seat_driver,v.get_drive_anim()))
	for up in [true,false]:
		driver.start_cab(car,up)
		driver.anim_player.advance(.5)
		driver._cab_step(1.0/24)
		driver.reactions.hit(driver.position+Vector3.RIGHT,1)
		assert(driver.cab_vehicle==null and not driver.contact.active and not driver._col.disabled)
		driver.start_cab(car,up)
		driver.cancel_cab()
		assert(driver.cab_vehicle==null and driver.in_vehicle==null)
		driver.start_cab(car,up)
		for i in 45:
			if driver.cab_vehicle==null:
				break
			driver.anim_player.advance(1.0/24)
			driver._cab_step(1.0/24)
		assert(driver.cab_vehicle==null)
		if up:
			assert(driver.in_vehicle==car)
			driver.dismount_vehicle(stage,Vector3.ZERO,0)
		else:
			assert(driver.in_vehicle==null and not driver._col.disabled and not driver.contact.active)
	stage.free()
	car.free()
	print("CAB entry, exit and interruption passed")

func _save_pose(actor: Node3D, label: String, kind: String) -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		return
	DirAccess.make_dir_recursive_absolute(args[0])
	var skeleton := actor.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
	var poses := {}
	for b in skeleton.get_bone_count():
		var q := skeleton.get_bone_pose_rotation(b)
		var t := skeleton.get_bone_pose_position(b)
		poses[skeleton.get_bone_name(b)] = [q.x,q.y,q.z,q.w,t.x,t.y,t.z]
	var file := FileAccess.open(args[0]+"/"+label+"_"+kind+".json",FileAccess.WRITE)
	file.store_string(JSON.stringify([actor.position.y,poses]))


func _check() -> void:
	var traffic := Traffic.new()
	root.add_child(traffic)
	traffic.set_physics_process(false)
	var scenes := {}
	for kind: String in Traffic.Vehicles.VEHICLES:
		var data: Dictionary = Traffic.Vehicles.VEHICLES[kind]
		if data.has("part"):
			var path: String = "res://assets/" + data.model
			if not scenes.has(path):
				scenes[path] = load(path+".glb").instantiate()
			traffic.register_model(kind,scenes[path],load(path+".tres"))
	for scene: Node in scenes.values():
		scene.free()
	for level in [2,0,1,2]:
		traffic.quality(level)
		assert(traffic.pool.size()==4+level*2)
		await process_frame
	for kind: String in traffic._models:
		var parked := traffic.park(kind,Transform3D.IDENTITY)
		traffic._select_model(parked,false)
		traffic._roll(parked)
		assert(parked.station == null)
		parked.parked = false
		traffic._select_model(parked,true)
		traffic._select_model(parked,false)
		assert(parked.station.find_child("Motion",true,false).current_animation==Traffic.Vehicles.VEHICLES[kind].clip)
		assert((parked.glazing!=null)==parked.station.has_node("Window_Lower"))
		var driver := parked.station.get_node("Socket_Seat_Driver").get_child(0) as Node3D
		var driver_contact := driver.find_children("*","SkeletonModifier3D",true,false)[0] as Contact
		driver_contact._process_modification_with_delta(.016)
		_save_pose(driver,"Macaque",kind)
		traffic._roll(parked)
		var door := parked.body.to_global(parked.model.door)
		assert(traffic.stopped_near(door,.1)==parked)
		parked.owner_id = 17
		traffic._owners[17] = parked
		traffic.release(parked)
		assert(not parked.visible and not traffic._owners.has(17))
	var seen := {}
	for i in Traffic.BAYS.size():
		var bay: Array = Traffic.BAYS[i]
		var at: Vector3 = bay[1]
		traffic._parking(at,[],[])
		traffic._parking(at,[],[])
		var found := false
		for car in traffic.pool:
			if car.parked:
				if car.bay == i:
					assert(car.kind==bay[0] and car.position.is_equal_approx(at))
					seen[car.kind] = true
					found = true
				traffic.release(car)
		assert(found)
		traffic._parking(at,[],[])
		for car in traffic.pool:
			assert(car.bay!=i)
			traffic._hide(car)
		traffic._taken.clear()
	assert(seen.size()==8)
	print("BAYS ",Traffic.BAYS.size())
	_climb()
	for hero in Heroes.HEROES:
		var actor := Heroes.create(hero)
		var skeleton := actor.find_children("*","Skeleton3D",true,false)[0] as Skeleton3D
		var modifier := Contact.new()
		skeleton.add_child(modifier)
		var rider := Rider.new(actor,skeleton)
		for kind: String in Traffic.Vehicles.VEHICLES:
			var car := Vehicle.new()
			car.vehicle_kind = kind
			root.add_child(car)
			car.set_physics_process(false)
			if traffic._models.has(kind):
				assert(car._wheels.size()==traffic._models[kind].hubs.size())
			rider.cushion(car)
			car.seat_driver.add_child(actor)
			actor.position = Vector3(0,Heroes.seat_height(hero,car.get_drive_anim(),kind),0)
			actor.rotation = Vector3.ZERO
			var motion := actor.get_node("Motion") as AnimationPlayer
			motion.play(car.get_drive_anim())
			motion.advance(0)
			modifier.hold(car.model,car.turner_rest)
			var clearance := Vector3.INF
			var low := Vector2.INF
			var high := -Vector2.INF
			var worst := 0.0
			var here := skeleton.global_transform.affine_inverse()
			for turn in [0,1,-1]:
				car._move_parts(.2,turn)
				await process_frame
				await process_frame
				for frame in 48:
					motion.seek(frame/24.0,true)
					var animated := save_bone_poses(skeleton)
					modifier._process_modification_with_delta(.016)
					if turn==0:
						if frame==0:
							_save_pose(actor,hero,kind)
						if kind=="scooter":
							clearance = clearance.min(rider.scooter_clearance(car,skeleton))
						var gap := rider.measure(car,skeleton)
						low = low.min(gap)
						high = high.max(gap)
					for side in ["L","R"]:
						var foot := skeleton.get_bone_global_pose(modifier._bones["Foot"+side])
						worst = maxf(worst,modifier._fist(side).distance_to(here*modifier._grips[side].global_position))
						worst = maxf(worst,(foot*modifier._balls[side]).distance_to(here*modifier._pegs[side].global_position))
					restore_bone_poses(skeleton,animated)

			assert(low.x>=-.02 and low.y>=-.02 and high.x<=.01 and high.y<=.01)
			if kind=="scooter":
				print("SCOOTER road, tyre, luggage (m) ",hero," ",clearance)
				assert(clearance.x>.01 and clearance.y>.01 and clearance.z>.01)
			print("SIT ",hero," ",kind," ",low*1000," ",high*1000)
			assert(worst<.01)
			print("CONTACT ",hero," ",kind," ",worst)
			modifier.let_go()
			if car.model.has_node("Cab_Start"):
				actor.reparent(car.model,false)
				actor.transform = car.model.get_node("Cab_Start").transform.rotated_local(Vector3.UP,PI/2)
				modifier.rail = car.model.get_node("Cab_Rail")
				modifier.active = true
				var tread_error := 0.0
				var rail_error := 0.0
				for clip in ["cab_up","cab_down"]:
					motion.play(clip)
					for frame in range(8,35):
						motion.seek((frame if clip=="cab_up" else 34-frame)/24.0,true)
						modifier.rail_frame = frame
						modifier._process_modification_with_delta(.016)
						tread_error = maxf(tread_error,rider.planted(car,skeleton,frame))
						if frame>23:
							continue
						var delta := modifier.rail.to_local(skeleton.to_global(modifier._fist("L")))
						rail_error = maxf(rail_error,Vector2(delta.x,delta.z).length())

				assert(tread_error<.01)
				print("TREAD ",hero," ",kind," ",tread_error)
				assert(rail_error<.01)
				print("RAIL ",hero," ",kind," ",rail_error)
				modifier.let_go()
			actor.get_parent().remove_child(actor)
			car.free()
		actor.free()
	traffic.free()
	quit()
