extends MeshInstance3D
## Only the nearest queue is served. Reuse one prop for the exchange and the sip.
signal dressed

const Held := preload("res://scripts/held.gd")
const Things := preload("res://scripts/things.gd")
const PAINT := preload("res://assets/hand_bits/HandBits.tres")
var shop: RefCounted
var guest: CharacterBody3D
var stage := ""
var _left := 0.0
var _player := false
var _word := ""
var _tool: Material
var holder: CharacterBody3D
var _car: CharacterBody3D


func _ready() -> void:
	_tool = Things.paint(Things.set_of("Wrench"))
	process_priority = 100
	set_process(false)
	hide()


func start(counter: RefCounted, body: CharacterBody3D, word: String, player := false) -> void:
	if shop:
		if not player:
			return
		finish()
	shop = counter
	guest = body
	_player = player
	_word = word
	shop.keeper.hand.carry("")
	set_process(true)
	if not player:
		guest.home = guest.global_position
	if word == "Repair":
		_play("repair_engine")
		return
	var facing: Vector3 = shop.door if shop.kind == "salon" else (shop.staff - guest.global_position).slide(Vector3.UP)
	guest.rotation.y = atan2(-facing.x, -facing.z)
	guest._walk = Vector3.ZERO
	if shop.kind == "salon":
		_play("sit_down")
	else:
		shop.keeper.rotation.y = guest.rotation.y + PI
		shop.keeper.reactions._start("hand_over", guest.Reactions.Rank.EMOTE, 1.0, 0.15)
		_play("take_item")


# Approach the bonnet only when there is an unobstructed way back to the shop.
func bonnet(game: Node3D, car: CharacterBody3D) -> void:
	var target: Vector3 = car.global_position - car.global_basis.z * (car.half_size.z + 0.48)
	target = game.crowd.shops._feet(game.crowd, target)
	if not game.crowd._clear(target) or not game.crowd.clear_way(shop.staff, target):
		return
	var local := car.to_local(shop.staff)
	if local.z > -car.half_size.z and absf(local.x) < car.half_size.x + 0.4:
		return
	_car = car
	shop.keeper.reactions.stop()
	shop.keeper.home = target
	stage = "approach"
	_left = 6.0


func _play(clip: String) -> void:
	stage = clip
	var actor: CharacterBody3D = shop.keeper if clip == "repair_engine" else guest
	actor.reactions._start(clip, actor.Reactions.Rank.EMOTE, 1.0, 0.2 if clip in ["sit_salon", "stand_up"] else 0.15)
	_left = actor.anim_player.get_animation(clip).length
	hide()


func finish() -> void:
	if not shop:
		return
	for body: CharacterBody3D in [guest, shop.keeper]:
		if body.in_vehicle == null and (body != guest or _word != "Repair"):
			if body._current_anim in [stage, "hand_over"] and body.reactions.rank == body.Reactions.Rank.EMOTE:
				body.reactions.stop()
			body.visual_root.position = Vector3.ZERO
	if _car:
		shop.keeper.home = shop.staff
		_car = null
	shop.change = 0
	shop = null
	guest = null
	holder = null
	stage = ""
	hide()
	set_process(false)


func _process(delta: float) -> void:
	_left -= delta
	if _car and (_car.velocity.length() > 1 or not shop.keeper.free_for_job() and stage == "approach"):
		finish()
		return
	if stage == "approach":
		if shop.keeper.global_position.distance_to(shop.keeper.home) < 0.16:
			shop.keeper.rotation.y = _car.rotation.y + PI
			shop.keeper._walk = Vector3.ZERO
			_play("repair_engine")
		elif _left <= 0:
			finish()
		return
	var actor: CharacterBody3D = shop.keeper if stage == "repair_engine" else guest
	if actor.in_vehicle or actor.reactions.rank > actor.Reactions.Rank.EMOTE or shop.keeper.mood != shop.keeper.Mood.CALM or shop.keeper.reactions.rank > actor.Reactions.Rank.EMOTE:
		finish()
		return
	if _player and stage != "repair_engine" and (guest.move_input.length() > 0.1 or guest.global_position.distance_to(shop.front) > 2.2):
		finish()
		return
	if _left <= 0.001:
		match stage:
			"take_item":
				shop.keeper.visual_root.position = Vector3.ZERO
				guest.visual_root.position = Vector3.ZERO
				_play("eat" if _word == "Eat" else "drink_tea")
			"sit_down": _play("sit_salon")
			"sit_salon": _play("stand_up")
			_:
				var picker := _player and stage == "stand_up"
				finish()
				if picker:
					dressed.emit()
				return
	if stage == "take_item":
		# The clips meet across a 1.04 m gap. Keep both physics bodies at their sockets.
		var frame: float = guest.anim_player.current_animation_position * 24.0
		var reach := smoothstep(0.0, 12.0, minf(frame, 32.0 - frame))
		var offset: Vector3 = (guest.global_position - shop.keeper.global_position - guest.global_basis.z * 1.04) * (0.5 * reach)
		shop.keeper.visual_root.global_position = shop.keeper.global_position + offset
		guest.visual_root.global_position = guest.global_position - offset
		_hold(shop.keeper if frame < 16.0 else guest, "TiffinBox" if _word == "Eat" else "TeaGlass")
	elif stage == "drink_tea":
		_hold(guest, "TeaGlass")
	elif stage == "repair_engine":
		_hold(shop.keeper, "Wrench")
	elif stage in ["sit_down", "sit_salon", "stand_up"]:
		# First salon chair, relative to the customer socket in road_shops.py.
		var chair: Vector3 = shop.marker - shop.door * 0.73 + shop.door.cross(Vector3.UP) * 0.02 + Vector3.UP * 0.195
		var seated := 1.0
		if stage == "sit_down":
			seated = smoothstep(0.0, 0.35, 1.0 - _left)
		elif stage == "stand_up":
			seated = smoothstep(0.0, 0.35, _left)
		guest.visual_root.global_position = guest.global_position.lerp(chair, seated)


func _hold(body: CharacterBody3D, item: String) -> void:
	holder = body
	var rig: Skeleton3D = holder.contact.get_skeleton()
	var grip: Vector3 = rig.global_transform * holder.contact._fist("R")
	var axis := Vector3.UP
	if stage == "drink_tea":
		var index := rig.get_bone_global_pose(rig.find_bone("IndexR")).origin
		var pinky := rig.get_bone_global_pose(rig.find_bone("PinkyR")).origin
		axis = (rig.global_basis * (index - pinky)).normalized()
		grip += axis * 0.006
	if not visible:
		var tool := item == "Wrench"
		mesh = Things.mesh(item) if tool else Held._meshes[item]
		material_override = _tool if tool else PAINT
	if stage == "take_item":
		# Opposite ends of the same handle are 24 cm apart.
		grip -= body.global_basis.x * 0.12
		var middle: Vector3 = (guest.global_position + shop.keeper.global_position) * 0.5 + Vector3.UP * 1.12
		var frame: float = guest.anim_player.current_animation_position * 24.0
		grip = grip.lerp(middle, 1.0 - smoothstep(0.5, 4.0, absf(frame - 16.0)))
	var turn := Basis(Quaternion(Vector3.UP, axis)) * (guest.global_basis if stage == "take_item" else body.global_basis)
	var centre := mesh.get_aabb().get_center()
	if item == "TiffinBox":
		centre.y = mesh.get_aabb().end.y - 0.015
	global_transform = Transform3D(turn, grip - turn * centre)
	show()
