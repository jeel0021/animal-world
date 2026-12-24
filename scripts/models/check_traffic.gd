extends SceneTree
## Run headless after importing the vehicle and hero assets.
const Traffic := preload("res://world/traffic.gd")
const Vehicle := preload("res://scripts/vehicle_controller.gd")
const Heroes := preload("res://scripts/heroes.gd")
const Contact := preload("res://scripts/contact.gd")

func _initialize() -> void:
	_check.call_deferred()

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
			var motion := actor.get_node("Motion") as AnimationPlayer
			motion.play(car.get_drive_anim())
			motion.advance(0)
			modifier.hold(car.model,car.turner_rest)
			var worst := 0.0
			for turn in [0,1,-1]:
				car._move_parts(.2,turn)
				await process_frame
				await process_frame
				modifier._process_modification_with_delta(.016)
				worst = maxf(worst,modifier.miss)
			assert(worst<.006,"%s %s %s" % [hero,kind,worst])
			print("CONTACT ",hero," ",kind," ",worst)
			modifier.let_go()
			car.seat_driver.remove_child(actor)
			car.free()
		actor.free()
	traffic.free()
	quit()
