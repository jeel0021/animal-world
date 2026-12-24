extends RefCounted
## The phone and the world use the same list. Only the current objective runs.
const List := preload("res://world/mission_list.gd")
const Island := preload("res://world/island.gd")
const OUTFITS := {"TigerKurta": "Tiger", "TigressJacket": "Tigress"}
const CONTACT := ["talk", "fight", "follow"]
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
var _ride: CharacterBody3D
var _cargo := false
var _ready_before := 1.0
var _used := false
var _blocked := ""
var _travel := 0
var _pins: Array[MeshInstance3D] = []
var _parcel: MeshInstance3D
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
	_parcel = preload("res://scripts/things.gd").node("VegCrate")
	_parcel.visibility_range_end = 80
	_parcel.hide()
	game.add_child(_parcel)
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
		var done: bool = job.id in save.finished
		menu.list.append({"id": job.id, "title": job.title, "story": job.story, "place": job.place,
			"done": done, "points": job.points, "x": job.start.x, "z": job.start.z})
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
			await game._teleport_actor(job.start, atan2(-way.x, -way.z), true)
			if ticket == _travel and _hero == game.player.current_char:
				begin(job)
			return


func begin(job: Dictionary) -> void:
	active = job
	index = 0
	_blocked = ""
	refresh()
	_next()


func _next() -> void:
	_release()
	if index == active.steps.size():
		var save: Dictionary = game.save_mgr.data
		if not save.finished.has(active.id):
			save.finished.append(active.id)
			save.points += active.points
			game.save_mgr.save_now()
		game.commands.say("%s  +%d points" % [active.title, active.points])
		end()
		return
	step = active.steps[index]
	index += 1
	remaining = step.limit
	point = 0
	_stood = 0
	_used = false
	_ready_before = game.player.special.ready()
	_mark(step.points[0])


func _mark(at: Vector3) -> void:
	goal = at
	_pins[0].position = at + Vector3.UP * 2
	_pins[0].show()
	_parcel.visible = step.kind == "collect" or (step.kind == "gift" and step.need != "Roar")
	_parcel.position = at


func _release() -> void:
	if _actor != null:
		game.crowd.release_contact(_actor)
		_actor = null
	_parcel.hide()


func end(reason := "") -> void:
	_travel += 1
	if active.is_empty():
		return
	_blocked = active.id
	if not reason.is_empty():
		game.commands.say(reason)
	_release()
	_ride = null
	_cargo = false
	active = {}
	step = {}
	goal = Vector3.ZERO
	remaining = 0
	refresh()


func update(delta: float) -> void:
	_time += delta
	if _time >= 0.1:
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
	if remaining <= 0 or player.reactions.grit <= 0 or player.reactions.rank == player.Reactions.Rank.DOWN or Island.drowning(at):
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
			if vehicle == null or vehicle.vehicle_kind != step.need or not reached:
				return
			_ride = vehicle
		"deliver":
			if step.need == "parcel":
				if not _cargo:
					end("Parcel missing")
					return
			elif vehicle == null or vehicle != _ride or vehicle.vehicle_kind != step.need:
				end("Delivery vehicle left")
				return
			if not reached:
				return
			_cargo = false
		"race", "collect":
			if step.kind == "race" and (("foot" == step.need and vehicle != null) or (step.need != "foot" and (vehicle == null or vehicle.vehicle_kind != step.need))):
				end("Wrong ride")
				return
			if not reached:
				return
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
		"Fly": return gap < 2 and power.flying and at.y - goal.y > 0.35
	return false


func state() -> Variant:
	if active.is_empty():
		return null
	var line: String = step.text
	if step.kind in ["race", "collect", "fight"]:
		line += " %d/%d" % [point + 1, step.points.size()]
	return {"id": active.id, "text": line, "x": goal.x, "z": goal.z,
		"metres": roundi(game.player.global_position.distance_to(goal)), "seconds": ceili(remaining)}
