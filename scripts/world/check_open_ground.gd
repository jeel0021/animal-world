extends "res://scripts/world/check_memory.gd"
## Drive every garage vehicle over the open square and streets of the real world.
## A vehicle may only stop where its collision names something that is really there.

const LINES := [[Vector3(0, 0.1, 6), 0.0], [Vector3(3, 0.1, 6), 0.0], [Vector3(-3, 0.1, 6), 0.0], [Vector3(0, 0.1, -20), 0.0], [Vector3(-20, 0.1, -20), -PI / 2], [Vector3(20, 0.1, -20), PI / 2]]


func _run() -> void:
	seed(248)
	_game = (load("res://world/main.tscn") as PackedScene).instantiate()
	_game.pacing._host = _host
	root.add_child(_game)
	while _game.loading < 1.0:
		await process_frame
	var trial := Lifetime.Probe.TrialSave.new()
	_game.add_child(trial)
	_game.save_mgr = trial
	_bridge = Lifetime.Bridge.new()
	_game.add_child(_bridge)
	_bridge.host = _host
	for weather: String in ["sunny", "monsoon"]:
		_command("weather", weather)
		for i in GARAGE.size():
			for line: Array in LINES:
				await _cross(i, line, weather)
	await _called_from_sleep()
	quit(int(_failed))


## A vehicle left far away sleeps. Called and entered at once, it must drive.
func _called_from_sleep() -> void:
	_command("garage")
	var bike: CharacterBody3D = _game.vehicles[0]
	bike.global_position = Vector3(400, 0, 400)
	await _frames(90)
	print("asleep far away ", not bike.can_process())
	_command("spawn", bike.vehicle_kind)
	_game._drive_vehicle(bike)
	var from := bike.global_position
	_host.controls = 511 << 10
	await _frames(60)
	var way := from.distance_to(bike.global_position)
	print("called from sleep, metres in one second %.1f" % way)
	if way < 1.0:
		_failed = true
		push_error("A called vehicle does not wake up")


func _cross(i: int, line: Array, weather: String) -> void:
	_command("garage")
	await _frames(5)
	var car := _mount(i)
	car.global_transform = Transform3D(Basis(Vector3.UP, line[1]), line[0])
	car.stand_still()
	_host.controls = 511 << 10
	var before := 0.0
	for tick in 150:
		await physics_frame
		var now: float = car.get_speed_kmh()
		if before > 10.0 and now < before * 0.4:
			var hits := []
			var fixed := false  # traffic and people may bump into the car as well
			for n in car.get_slide_collision_count():
				var hit := car.get_slide_collision(n)
				fixed = fixed or hit.get_collider() is StaticBody3D and hit.get_normal().y < 0.7
				hits.append([hit.get_collider(), hit.get_collider_shape_index(), hit.get_normal().snappedf(.01), hit.get_position().snappedf(.01), hit.get_depth()])
			print("STOP ", weather, " ", car.vehicle_kind, " from ", line[0], " at ", car.global_position.snappedf(.01), " ", roundi(before), " to ", roundi(now), " ", hits)
			if fixed and not car.test_move(car.global_transform.translated(Vector3.UP * car.EDGE), -car.global_basis.z * 0.1):
				_failed = true
				push_error("%s stops at a low edge" % car.vehicle_kind)
			break
		before = now
	print("end ", weather, " ", car.vehicle_kind, " ", line[0], " at ", car.global_position.snappedf(.1))
	_host.controls = 513 << 10
	await _frames(2)
	_command("enter")
