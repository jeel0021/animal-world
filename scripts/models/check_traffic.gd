extends SceneTree
## Run headless after importing the vehicle and hero assets.
const Traffic := preload("res://world/traffic.gd")
const Vehicle := preload("res://scripts/vehicle_controller.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Contact := preload("res://scripts/contact.gd")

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
		if Traffic.Vehicles.VEHICLES[kind].clip in ["drive_truck","drive_scooter"]:
			assert(parked.station.find_child("Motion",true,false).current_animation==Traffic.Vehicles.VEHICLES[kind].clip)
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
		for kind: String in traffic._models:
			var car := Vehicle.new()
			car.vehicle_kind = kind
			root.add_child(car)
			car.set_physics_process(false)
			assert(car._wheels.size()==traffic._models[kind].hubs.size())
			car.seat_driver.add_child(actor)
			actor.position = Vector3(0,-.625,0)
			actor.rotation = Vector3.ZERO
			var motion := actor.get_node("Motion") as AnimationPlayer
			motion.play(car.get_drive_anim())
			motion.advance(0)
			modifier.hold(car.model,car.turner_rest)
			var worst := 0.0
			var here := skeleton.global_transform.affine_inverse()
			for turn in [0,1,-1]:
				car._move_parts(.2,turn)
				await process_frame
				await process_frame
				for frame in 48:
					motion.seek(frame/24.0,true)
					modifier._process_modification_with_delta(.016)
					for side in ["L","R"]:
						var foot := skeleton.get_bone_global_pose(modifier._bones["Foot"+side])
						worst = maxf(worst,modifier._fist(side).distance_to(here*modifier._grips[side].global_position))
						worst = maxf(worst,(foot*modifier._balls[side]).distance_to(here*modifier._pegs[side].global_position))

			assert(worst<.01)
			print("CONTACT ",hero," ",kind," ",worst)
			modifier.let_go()
			if kind=="truck":
				actor.reparent(car.model,false)
				actor.transform = car.model.get_node("Cab_Start").transform.rotated_local(Vector3.UP,PI/2)
				modifier.rail = car.model.get_node("Cab_Rail")
				modifier.active = true
				var rail_error := 0.0
				for clip in ["cab_up","cab_down"]:
					motion.play(clip)
					for frame in range(8,24):
						motion.seek((frame if clip=="cab_up" else 34-frame)/24.0,true)
						modifier.rail_frame = frame
						modifier._process_modification_with_delta(.016)
						var delta := modifier.rail.to_local(skeleton.to_global(modifier._fist("L")))
						rail_error = maxf(rail_error,Vector2(delta.x,delta.z).length())
				assert(rail_error<.01)
				print("RAIL ",hero," ",rail_error)
				modifier.let_go()
			actor.get_parent().remove_child(actor)
			car.free()
		actor.free()
	traffic.free()
	quit()
