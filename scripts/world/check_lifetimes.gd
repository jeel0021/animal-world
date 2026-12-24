extends SceneTree
## Run scripts/world/check_lifetimes.sh so script errors also fail the check.

const Probe := preload("res://host/app_probe.gd")
const Users := preload("res://scripts/road_users.gd")
const Shops := preload("res://world/shops.gd")

class Host extends RefCounted:
	func publish(_channel: String, _message: String) -> void:
		pass
	func graphics(_adapter: String) -> void:
		pass
	func clearControls() -> void:
		pass
	func readControls() -> int:
		return 0
	func takeLook() -> int:
		return 0
	func pollCommand() -> String:
		return ""
	func doing(_text: String) -> void:
		pass
	func view() -> String:
		return ""
	func probeEnabled() -> bool:
		return true

class Bridge extends "res://host/bridge.gd":
	func _ready() -> void:
		process_mode = PROCESS_MODE_ALWAYS
		world = get_parent()
		commands = world.commands
		host = Host.new()

var _failures := 0
var _users := Users.new()


func _initialize() -> void:
	create_timer(45.0, true, false, true).timeout.connect(_timeout)
	_run.call_deferred()


func _timeout() -> void:
	push_error("Lifetime check timed out")
	quit(1)


func _check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		_failures += 1


func _run() -> void:
	seed(248)
	var game := (load("res://world/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	while game.loading < 1.0:
		await process_frame
	var trial := Probe.TrialSave.new()
	game.add_child(trial)
	game.save_mgr = trial
	var bridge := Bridge.new()
	game.add_child(bridge)
	var player: CharacterBody3D = game.player
	var missions: RefCounted = game.missions
	var island: Node3D = game.island
	var start: Vector3 = game.Ground.SPAWN
	var far: Vector3 = Vector3(game.Island.places[0][4], 0.0, game.Island.places[0][5])
	var keeper: CharacterBody3D
	for body in game.crowd.pool:
		if body.hand != null:
			keeper = body
			break
	_check(keeper != null, "Street pool has no keeper")

	for i in 12:
		bridge._command({"action": "screen", "value": "creator"})
		bridge._command({"action": "preview", "value": {"hero": "Peahen"}})
		bridge._command({"action": "apply", "value": {"hero": "Tiger"}})
		var job := _mission(missions)
		missions.select(job.id)
		missions.end()
		await physics_frame
		await process_frame
		_check(missions.active.is_empty(), "A cancelled arrival restarted the mission")
		missions.begin(job)
		missions._props.mark(game, job, 0, player.global_position + Vector3.FORWARD, player.global_position)
		missions._props.pickup(player, "CrateWood")
		var marker: Node3D = missions._props._place
		var marker_id := marker.get_instance_id()
		_check(_users.members(self, &"grounded").has(marker), "Mission marker never entered the shadow snapshot")
		bridge._command({"action": "screen", "value": "phone"})
		var revision := Users.revision
		bridge._command({"action": "mission_end"})
		await process_frame
		await process_frame
		_check(not is_instance_id_valid(marker_id), "Mission end left a marker")
		_check(Users.revision > revision, "Removing the marker did not invalidate the shadow snapshot")
		_check(_users.members(self, &"grounded").all(is_instance_valid), "Shadow snapshot kept a freed marker")
		bridge._command({"action": "screen", "value": "play"})

		game._on_spawn_vehicle("van")
		var old: CharacterBody3D = game._borrowed
		var old_id := old.get_instance_id()
		player.reactions.stop()
		player.global_position = old.global_position
		game._on_enter_exit()
		_check(game.active_vehicle == old, "Player did not mount the borrowed vehicle")
		var counter := Shops.Counter.new()
		counter.keeper = keeper
		counter.kind = "tyre_shop"
		counter.staff = keeper.global_position
		var service: Node = game.crowd.shops.service
		service.start(counter, player, "Repair", true)
		# Enter the bonnet phase without relying on a random shop queue.
		service._car = old
		game._watch_driver()
		game._on_spawn_vehicle("taxi")
		_check(game.active_vehicle == null and player.in_vehicle == null and game.cam_rig.target == player, "Replacing the borrowed vehicle did not dismount the player")
		_check(service.shop == null and service._car == null, "Repair retained the retiring car")
		await process_frame
		await process_frame
		_check(game.vehicles.all(is_instance_valid), "A vehicle list kept a freed body")
		_check(not is_instance_id_valid(old_id), "Replaced vehicle is still alive")
		game._return_vehicle()

		missions.begin(job)
		missions._props.pickup(player, "CrateWood")
		var hand_id: int = missions._props._hand.get_instance_id()
		player.trigger_attack()
		game.commands.character_selected.emit("Peahen")
		await process_frame
		await process_frame
		_check(not is_instance_id_valid(hand_id) and missions._props._hand == null, "Changing hero while carrying kept the old hand")
		player.trigger_special()
		_check(player.flight.active, "Peahen never entered flight")
		game.commands.character_selected.emit("Tiger")
		_check(not player.flight.active, "Changing hero left flight active")
		game._on_spawn_vehicle("van")
		player.global_position = game._borrowed.global_position
		player.reactions.stop()
		game._on_enter_exit()
		game.commands.character_selected.emit("Tigress")
		_check(player.in_vehicle == game._borrowed and game.cam_rig.target == game._borrowed, "Changing a mounted hero lost the seat or camera target")
		game._return_vehicle()

		game._on_spawn_vehicle("truck")
		var cab: CharacterBody3D = game._borrowed
		player.start_cab(cab, true)
		_check(player.contact.rail != null, "The truck did not start the cab climb")
		game._return_vehicle()
		_check(player.cab_vehicle == null and player.contact.rail == null, "Retiring a cab kept the climbing target")
		_backup(game, keeper)
		var focus: Vector3 = start if i % 2 == 0 else far
		var tile: Vector2i = island._tile_of(focus.x, focus.z)
		island._finish(tile)
		var id: int = island._tiles[tile].get_instance_id()
		island._drop(tile)
		await process_frame
		island._finish(tile)
		_check(island.tile_body(tile, id) == null, "A stale tile placement resolved to a replacement tile")
		_check(island._place(tile, id, "PostBox", [Transform3D.IDENTITY]), "A discarded tile placement retried")
		bridge._command({"action": "screen", "value": "pause"})
		bridge._command({"action": "quality", "value": 2.0})
		var spare: CharacterBody3D = game.traffic.pool.back()
		var spare_id := spare.get_instance_id()
		game.traffic._near.append(spare)
		bridge._command({"action": "quality", "value": 0.0})
		await process_frame
		await process_frame
		_check(not is_instance_id_valid(spare_id) and game.traffic._near.all(is_instance_valid), "Lowering quality kept a freed traffic body")
		bridge._command({"action": "weather", "value": "monsoon" if i % 2 == 0 else "sunny"})
		bridge._command({"action": "screen", "value": "play"})
		await game._teleport_actor(focus, 0.0)
		await physics_frame
		await process_frame

	for child in game.audio_mgr.get_children():
		if child is AudioStreamPlayer:
			child.stop()
	# Let shutdown invalidate a world with a travel callback still pending.
	missions.select(_mission(missions).id)
	game.queue_free()
	for i in 8:
		OS.delay_msec(20)
		await process_frame
	print("Lifetime check passed (12 cycles)" if _failures == 0 else "Lifetime check failed")
	quit(0 if _failures == 0 else 1)


func _mission(missions: RefCounted) -> Dictionary:
	for job: Dictionary in missions._starts:
		if not missions._props.objective(job, 0).is_empty():
			return job
	return {}


func _backup(game: Node3D, keeper: CharacterBody3D) -> void:
	var unit := preload("res://scripts/patrol.gd").new()
	var at: Vector3 = game.player.global_position + Vector3.RIGHT * 8.0
	unit.vehicle = game._create_vehicle("police_car", at, 0.0)
	unit.officer = game._add_person("ReliefCheck", "Lion", true, at, 0.0)
	unit.listener = game.player
	unit.signals = game.island.signals
	unit.route.assign(game.Ground.PATROL)
	unit.vehicles = game.vehicles
	game.add_child(unit)
	game.crowd.register_cost(unit.officer)
	game.police._backup = unit
	game.player.foe = unit.officer
	var counter := Shops.Counter.new()
	counter.keeper = keeper
	counter.kind = "tyre_shop"
	var service: Node = game.crowd.shops.service
	service.start(counter, game.player, "Repair", true)
	service._car = unit.vehicle
	game.police._release()
	_check(game.player.foe == null and service._car == null and game.police._backup == null, "Police relief retained retired nodes")
