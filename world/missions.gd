extends RefCounted
## The phone and the world use the same list. Only the current objective runs.
const List := preload("res://world/mission_list.gd")
const Island := preload("res://world/island.gd")
const OUTFITS := {"TigerKurta": "Tiger", "TigressJacket": "Tigress"}
const CONTACT := ["talk", "fight", "follow"]
const Park := preload("res://world/stunt_park.gd")
const MEDALS := [[60, "Gold", 90], [75, "Silver", 60], [90, "Bronze", 30]]
var air := preload("res://world/air_tricks.gd").new()
var _elapsed := 0.0
var _ring := false
var _long := false
var game: Node3D
var jobs: Array
var menu := {}
var dirty := true
var active := {}
var step := {}
var goal := Vector3.ZERO
var remaining := 0.0
var index := 0
var point := 0
var _time := 0.0
var _stood := 0.0
var _hero := ""
var _actor: CharacterBody3D
var _ride_id := 0
var _cargo := false
var _ready_before := 1.0
var _used := false
var _blocked := ""
var _travel := 0
var _pins: Array[MeshInstance3D] = []
var _props := preload("res://world/mission_props.gd").new()
var _starts: Array = []


func build(world: Node3D) -> void:
	game = world
	jobs = List.build(game.island.data)
	var mesh := CylinderMesh.new()
	mesh.radial_segments = 16
	mesh.rings = 0
	mesh.top_radius = 1.35
	mesh.bottom_radius = 1.35
	mesh.height = 4
	mesh.cap_top = false
	mesh.cap_bottom = false
	var paint := ShaderMaterial.new()
	paint.shader = Shader.new()
	paint.shader.code = """shader_type spatial;
	render_mode unshaded, blend_mix, depth_draw_never;
	void fragment() {
		ALBEDO = vec3(1.0, 0.44, 0.025);
		ALPHA = smoothstep(0.0, 1.0, UV.y) * 0.48;
	}"""
	mesh.material = paint
	for i in 9:
		var pin := MeshInstance3D.new()
		pin.mesh = mesh
		pin.visibility_range_end = 80
		pin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pin.hide()
		game.add_child(pin)
		_pins.append(pin)
	refresh()


func refresh() -> void:
	_hero = game.player.current_char
	var who: String = OUTFITS.get(_hero, _hero)
	var save: Dictionary = game.save_mgr.data
	menu = {"points": save.points, "role": "", "list": [], "retry": _blocked}
	_starts.clear()
	for job: Dictionary in jobs:
		if job.hero != who and job.hero != "*":
			continue
		if job.hero == who:
			menu.role = job.role
		var done: bool = job.id in save.finished and not job.get("repeat", false)
		var best := 0.0
		var story: String = job.story
		if job.id == "park_sprint":
			best = save.best_times.get(who, 0.0)
			for medal: Array in MEDALS:
				story += " %s %.1fs" % [medal[1], medal[0] / game.player.gifts.run]
		menu.list.append({"id": job.id, "title": job.title, "story": story, "place": job.place,
			"best": best, "done": done, "points": job.points, "x": job.start.x, "z": job.start.z})
		if not done:
			_starts.append(job)
	for i in _pins.size():
		var pin := _pins[i]
		pin.visible = active.is_empty() and i < _starts.size()
		if pin.visible:
			pin.position = _starts[i].start + Vector3.UP * 2
	dirty = true


## A phone start travels to the same column as a walk-in. Invalidate late arrivals on cancellation.
func select(id: String) -> void:
	for job: Dictionary in _starts:
		if job.id == id:
			end()
			var ticket := _travel
			if game.active_vehicle != null:
				game._on_enter_exit()
			var way: Vector3 = job.steps[0].points[0] - job.start
			if job.id == "stunt_loop":
				way = Park.STUNT_LOOP[1] - job.start
			await game._teleport_actor(job.start, atan2(-way.x, -way.z), true)
			if is_instance_valid(game) and game.is_inside_tree() and not game.is_queued_for_deletion() and ticket == _travel and _hero == game.player.current_char:
				begin(job)
			return


func begin(job: Dictionary) -> void:
	game.player.flight.stop()
	active = job
	_time = 0.0
	_ring = false
	_long = false
	index = 0
	_blocked = ""
	refresh()
	game.audio_mgr.music.ending("start")
	_next()


func _next() -> void:
	_release()
	if index == active.steps.size():
		_finish()
		end()
		return
	step = active.steps[index]
	if index:
		game.audio_mgr.play("point")
	index += 1
	remaining = step.limit
	_elapsed = 0.0
	if active.id == "park_sprint":
		remaining /= game.player.gifts.run
	point = 0
	_stood = 0
	_used = false
	_ready_before = game.player.special.ready()
	_mark(step.points[0])
	_props.enter_step(game.player, active, step, _cargo)


func _finish() -> void:
	var save: Dictionary = game.save_mgr.data
	var points: int = active.points
	var title: String = active.title
	if active.id == "park_sprint":
		var who: String = OUTFITS.get(_hero, _hero)
		save.best_times[who] = minf(_elapsed, save.best_times.get(who, INF))
		title = "%.2f s" % _elapsed
		for medal: Array in MEDALS:
			if _elapsed * game.player.gifts.run <= medal[0] + 0.00001:
				title += " " + medal[1]
				points += medal[2]
				break
	elif active.id == "stunt_loop":
		if _ring:
			points += 30
			title += " · Ring"
		if _long:
			points += 40
			title += " · Long jump"
	elif active.id in save.finished:
		return
	if active.id not in save.finished:
		save.finished.append(active.id)
	save.points += points
	game.save_mgr.save_now()
	game.audio_mgr.music.ending("won")
	game.commands.say("%s  +%d points" % [title, points])


func _mark(at: Vector3) -> void:
	var previous: Vector3 = active.start if index == 1 and point == 0 else goal
	goal = at
	_pins[0].position = at + Vector3.UP * 2
	_pins[0].show()
	if step.kind != "follow":
		_props.mark(game, active, index - 1, at, previous)


func _release() -> void:
	if _actor != null:
		game.crowd.release_contact(_actor)
		_actor = null
	_props.hide_marker()


func end(reason := "") -> void:
	if game != null:
		game.cancel_cab()
	_travel += 1
	if active.is_empty():
		return
	game.player.flight.stop()
	_blocked = active.id
	if not reason.is_empty():
		game.audio_mgr.music.ending("lost")
		game.commands.say(reason)
	_release()
	_props.clear()
	_ride_id = 0
	_cargo = false
	active = {}
	step = {}
	goal = Vector3.ZERO
	remaining = 0
	refresh()


func update(delta: float) -> void:
	var landed := air.update(game.player, game.active_vehicle, delta)
	if landed:
		if active.get("id") == "stunt_loop" and point >= 4 and landed.length >= 10:
			var at: Vector3 = game.active_vehicle.global_position
			var lip: Vector3 = Park.STUNT_LOOP[3]
			if air.launch.distance_to(lip) < 3 and lip.x - at.x >= 10 and absf(at.z - lip.z) <= 3:
				_long = true
		if landed.points:
			game.save_mgr.data.points += landed.points
			game.save_mgr.save_now()
			menu.points = game.save_mgr.data.points
			dirty = true
			game.commands.say("%s  %.1f m high · %.1f m long  +%d points" % [
				"Bike trick" if landed.trick else "Big air", landed.height, landed.length, landed.points], 2.5)
	_time += delta
	if _time >= 0.1 or active.get("repeat", false):
		tick(_time)
		_time = 0.0


func tick(delta: float) -> void:
	var player: CharacterBody3D = game.player
	if _hero != player.current_char:
		end()
		_blocked = ""
		refresh()
	var at := player.global_position
	if active.is_empty():
		for job: Dictionary in _starts:
			var gap := at.distance_squared_to(job.start)
			if job.id == _blocked:
				if gap > 16:
					_blocked = ""
			elif gap <= 1.82 and player.is_on_floor() and player.velocity.length_squared() < 1:
				begin(job)
				return
		return
	remaining -= delta
	_elapsed += delta
	if remaining <= 0 or player.reactions.grit <= 0 or player.reactions.rank == player.Reactions.Rank.DOWN or (game.active_vehicle != null and Island.drowning(at)):
		end("Time up" if remaining <= 0 else "Mission interrupted")
		return
	var vehicle: CharacterBody3D = game.active_vehicle
	var near := at.distance_to(goal)
	var reached: bool = near <= step.radius
	if step.kind in CONTACT:
		if _actor == null:
			if near > 38:
				return
			_actor = game.crowd.contact(game, goal, at, step.kind)
			if _actor == null:
				return
		if step.kind != "fight" and (_actor.mood != _actor.Mood.CALM or _actor.reactions.rank >= _actor.Reactions.Rank.HIT):
			end("Contact lost")
			return
	match step.kind:
		"gift":
			if vehicle != null or not _gift(player, at):
				return
		"go":
			if not reached:
				return
		"ride":
			if vehicle == null or not reached:
				return
			if step.need == "stunt":
				if vehicle.vehicle_kind not in ["motorcycle", "jeep", "auto_rickshaw"]:
					return
			elif vehicle.vehicle_kind != step.need:
				return
			_ride_id = vehicle.get_instance_id()
		"deliver":
			if step.need == "parcel":
				if not _cargo:
					end("Parcel missing")
					return
			elif vehicle == null or vehicle.get_instance_id() != _ride_id or vehicle.vehicle_kind != step.need:
				end("Delivery vehicle left")
				return
			if not reached:
				return
			_props.drop()
			_cargo = false
		"race", "collect":
			if step.need == "stunt":
				if vehicle == null or vehicle.get_instance_id() != _ride_id:
					end("Stay in the same vehicle")
					return
				var pos := vehicle.global_position
				# Fast vehicles can clear the ramp marks in the air. Only the hoop has a ceiling.
				reached = Vector2(pos.x - goal.x, pos.z - goal.z).length() <= step.radius
				if point == 3:
					if pos.x > goal.x:
						return
					_ring = air.flying and not vehicle.is_on_wall() and pos.distance_to(goal) <= step.radius
					reached = true
			elif step.kind == "race" and (("foot" == step.need and vehicle != null) or (step.need != "foot" and (vehicle == null or vehicle.vehicle_kind != step.need))):
				end("Wrong ride")
				return
			if not reached:
				return
			if step.kind == "collect":
				_props.pickup(player)
			point += 1
			if point < step.points.size():
				_mark(step.points[point])
				return
			_cargo = step.kind == "collect"
		"talk":
			_stood = _stood + delta if vehicle == null and near < 3 and player.velocity.length_squared() < 1 else 0.0
			_actor.rest_clip = "talk" if _stood > 0 else "idle"
			if _stood < 2:
				return
		"fight":
			if near > 45:
				end("Left the ring")
				return
			if _actor.reactions.rank != _actor.Reactions.Rank.DOWN or _actor.reactions.grit > 0:
				return
			_release()
			point += 1
			if point < step.points.size():
				_mark(step.points[point])
				return
		"follow":
			if point == 0 and near < 6:
				_actor.route.assign(step.points)
				point = 1
			if point == 0:
				return
			_mark(_actor.global_position)
			if at.distance_to(goal) > 28:
				end("Guide lost")
				return
			if goal.distance_to(step.points[-1]) > 2 or at.distance_to(goal) > 6:
				return
		_: return
	_next()


## A normal jump or just entering the column cannot clear a special challenge.
func _gift(player: CharacterBody3D, at: Vector3) -> bool:
	var power = player.special
	var charge: float = power.ready()
	var gap := Vector2(at.x - goal.x, at.z - goal.z).length()
	if charge < _ready_before:
		_used = gap < 8.0
	_ready_before = charge
	if not _used or player.gifts.move != step.need:
		return false
	match step.need:
		"Roar": return gap <= player.ROAR_REACH
		"Slam": return gap < 3 and power._blast_in < 0 and charge < 0.2
		"Charge": return gap < 1.6 and power.charge_left > 0
		"Pounce": return gap < 2 and not power._pounce and player.is_on_floor() and charge < 0.4
		"Leap": return gap < 1.8 and at.y - goal.y > minf(1.5, player.gifts.jump) and charge < 0.6
		"Fly": return gap < 2 and player.flight.active and at.y - goal.y > 0.35
	return false


func state() -> Variant:
	if active.is_empty():
		return null
	var line: String = step.text
	if active.id == "park_sprint":
		var count := Park.PARKOUR.size() - 1
		line = "Lap %d/%d · %d/%d · %.1f s" % [1 + floori(float(point) / count), Park.PARKOUR_LAPS, point % count + 1, count, _elapsed]
	elif step.kind in ["race", "collect", "fight"]:
		line += " %d/%d" % [point + 1, step.points.size()]
	return {"id": active.id, "text": line, "x": goal.x, "z": goal.z,
		"metres": roundi(game.player.global_position.distance_to(goal)), "seconds": ceili(remaining)}
