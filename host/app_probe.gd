extends RefCounted
## Only used on jc_probe launches. Named stops avoid driving across the island
## between touch checks. Progress, service and traffic rules run in the game.

class TrialSave extends "res://scripts/save_manager.gd":
	func save_now() -> void:
		pass

var ticket := ""
var _visit_id := 0
var marker := Vector3.INF
var original: Node
var witnessed := 0
var light: RefCounted


func visit(world: Node, request: String) -> void:
	_visit_id += 1
	var visit_id := _visit_id
	var stop := request.get_slice(":", 2)
	var jobs = world.missions
	marker = Vector3.INF
	if stop == "jobs":
		# Repeated tests must neither consume real jobs nor overwrite a save.
		if original == null:
			original = world.save_mgr
			var trial := TrialSave.new()
			trial.data = original.data.duplicate(true)
			trial.data.finished = []
			world.add_child(trial)
			world.save_mgr = trial
			jobs.refresh()
	elif stop == "restore":
		jobs.end()
		if original != null:
			world.save_mgr.queue_free()
			world.save_mgr = original
			original = null
			jobs.refresh()
	elif stop.begins_with("start_"):
		var id := stop.trim_prefix("start_")
		for job: Dictionary in jobs._starts:
			if job.title.to_lower().replace(" ", "_") == id:
				var way: Vector3 = job.steps[0].points[0] - job.start
				await world._teleport_actor(job.start, atan2(-way.x, -way.z))
				break
	elif stop in ["goal", "approach"] and not jobs.active.is_empty():
		var to: Vector3 = jobs.goal
		var way: Vector3 = (to - world.player.global_position).slide(Vector3.UP).normalized()
		# Leave room for the other character at a meeting.
		var distance := 4.5 if stop == "approach" else 1.45
		await world._teleport_actor(to - way * distance, atan2(-way.x, -way.z), true)
	elif stop.begins_with("shop_"):
		await _counter(world, stop.trim_prefix("shop_"), visit_id)
	elif stop == "light":
		await _approach(world, visit_id)
	elif stop.begins_with("at_"):
		# Any spot of the map: at_x_z_yaw in whole metres and degrees.
		var spot := stop.trim_prefix("at_").split("_")
		await world._teleport_actor(Vector3(float(spot[0]), world.island.height(float(spot[0]), float(spot[1])), float(spot[1])), deg_to_rad(float(spot[2])))
	elif stop in ["shared_on", "shared_off"]:
		world.island.show_shared(stop == "shared_on")
	elif stop == "climb":
		# Start of the parkour course, facing the vault box.
		await world._teleport_actor(Vector3(-14, 0.1, 11), 0.0, true)
	if visit_id == _visit_id:
		ticket = request


func _counter(world: Node, kind: String, visit_id: int) -> void:
	var shops = world.crowd.shops
	for front: Vector3 in shops._sites:
		var site: Array = shops._sites[front]
		if site[0] != kind:
			continue
		marker = front
		var out: Vector3 = (front - site[1]).slide(Vector3.UP).normalized()
		await world._teleport_actor(front + out * 0.55, atan2(-out.x, -out.z))
		if not _arrived(world, visit_id):
			return
		if shops.DATA[kind][2] in ["Drink", "Eat", "Heal"]:
			var health = world.player.reactions
			health.grit = health.tough * 0.4
			health._calm = 20.0 # passive recovery must not pass the test
		return


func _arrived(world: Variant, visit_id: int) -> bool:
	return visit_id == _visit_id and is_instance_valid(world) and world.is_inside_tree() and not world.is_queued_for_deletion()


func _crossed(_at: Vector3) -> void:
	witnessed += 1


func _approach(world: Node, visit_id: int) -> void:
	var lights = world.island.signals
	light = null
	if world.active_vehicle == null or world.patrol == null:
		return
	var patrol_id: int = world.patrol.get_instance_id()
	if not world.witnessed_red_light.is_connected(_crossed):
		world.witnessed_red_light.connect(_crossed)
	for arms: Array in lights.junctions.values():
		for arm in arms:
			if arm.line.distance_to(world.Ground.SPAWN) < 200:
				continue
			var phase: float = lights.phase(arm.offset)
			if arm.control != "Light" or phase < lights.RED or phase > lights.RED + 10:
				continue
			light = arm
			var yaw := atan2(arm.outward.x, arm.outward.z)
			var lane: Vector3 = arm.line + arm.outward.cross(Vector3.UP) * (arm.width * 0.45)
			await world._teleport_actor(lane + arm.outward * 7.0, yaw)
			if not _arrived(world, visit_id) or world.patrol == null or world.patrol.get_instance_id() != patrol_id:
				return
			# Put the real patrol in the queue behind the driver.
			var car: CharacterBody3D = world.patrol.vehicle
			var at: Vector3 = lane + arm.outward * 17.0
			at.y = world._ground_at(at, at.y) + 0.15
			car.global_position = at
			car.global_rotation = Vector3(0, yaw, 0)
			car.stand_still()
			return


func add_state(world: Node, state: Dictionary) -> void:
	var jobs = world.missions
	var hand = jobs._props._hand
	state.stop = ticket
	state.queue = [world.island._waiting.size(), world.island._steps.size() - world.island._head]
	state.ground = world.island.ground_ready(world.player.global_position)
	state.size = [world.get_window().size.x, world.get_window().size.y]
	state.far = roundi(world.cam_rig.camera.far)
	state.points = world.save_mgr.data.points
	state.kind = jobs.step.get("kind", "")
	state.point = jobs.point
	state.contact = is_instance_valid(jobs._actor)
	state.held = is_instance_valid(hand) and hand._item.mesh != null and hand._item.is_visible_in_tree()
	state.held_name = jobs._props._meshes.find_key(hand._item.mesh) if state.held else ""
	state.grit_raw = world.player.reactions.grit
	state.counter = ""
	state.rest = 0.0
	state.service = 0.0
	state.fuel = 0.0
	if marker != Vector3.INF:
		var shops = world.crowd.shops
		for counter in shops.open:
			if counter.marker == marker:
				state.counter = counter.kind if shops._counter(world) == counter else ""
				state.rest = maxf(0, counter.ready - shops.clock)
				break
		var car: Node = world.active_vehicle if world.active_vehicle else world._nearest_vehicle(6)
		state.service = car.service_left if car else 0
		state.fuel = car.fuel_left if car else 0
	state.patrol_gap = null
	state.stop_gap = null
	if light != null:
		var lights = world.island.signals
		state.red = lights.phase(light.offset) >= lights.RED
		if world.active_vehicle:
			var car: CharacterBody3D = world.active_vehicle
			var front: Vector3 = car.global_position - car.global_basis.z * car.half_size.z
			state.stop_gap = (front - light.line).dot(light.outward)
		state.crossed = witnessed
		state.lost = world.police._lost
		if world.active_vehicle and world.patrol:
			state.patrol_gap = world.active_vehicle.global_position.distance_to(world.patrol.vehicle.global_position)
