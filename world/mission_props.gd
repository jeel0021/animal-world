extends RefCounted
## One reusable objective and one held load, scoped to the active mission.
const Held := preload("res://scripts/held.gd")
const Things := preload("res://scripts/things.gd")
const Users := preload("res://scripts/road_users.gd")
const SET := Things.SETS.mission_props
const SOURCES := {
	"CameraSmall": Held.PATH, "Newspaper": Held.PATH, "TeaGlass": Held.PATH,
	"PostBox": Things.SETS.street_old, "HandPump": Things.SETS.props,
	"Scales": Things.SETS.props, "HandCart": Things.SETS.props,
}
# Step order in mission_list. Loose papers, keys and small goods travel packed.
const STEPS := {
	"Loose ends": ["MarketStall", "", "ParcelStack", "MarketStall"],
	"One more round": ["BoxingBag", "", "TrophyCup"],
	"First edition": ["Newspaper", "Newspaper"],
	"Final over": ["CheckPost", "MailBag", "MarketStall", "CricketKit"],
	"Gate duty": ["CrateWood", "", "BoxingBag"],
	"Footwork first": ["CrateWood"],
	"Southpaw class": ["BoxingBag"],
	"Trail keeper": ["CrateWood", "CheckPost"],
	"Front page": ["CameraTripod", "CameraTripod", "CricketKit"],
	"Crane skyline": ["", "MailBag"],
	"Storm desk": ["CameraTripod"],
	"School crossing": ["Megaphone", "PoliceBarrier", "CheckPost"],
	"Harbour watch": ["", "MailBag"],
	"Clear lane": ["PoliceBarrier"],
	"Paper trail": ["MailBag", "MailBag", "MarketStall"],
	"The blue ledger": ["", "", "CrateWood"],
	"A second key": ["MailBag"],
	"Cold start": ["TyreSpare", "ToolBox", "TyreSpare"],
	"Bend by bend": ["TyreSpare"],
	"Fair weights": ["Scales", "ToolBox", "Scales"],
	"Best crates": ["MarketStall", "", "CrateWood"],
	"Fresh arrivals": ["CrateWood", "MarketStall"],
	"Return address": ["CrateWood", "MailBag", "PostBox"],
	"Island mail": ["MailBag", "PostBox"],
	"New post road": ["", "", "PostBox"],
	"Seed bank": ["CrateWood", "SackRice", "WheelBarrow"],
	"Tractor spares": ["ToolBox", "ToolBox", "ToolBox"],
	"Water rounds": ["", "HandPump"],
	"Up before dawn": ["FlagPole"],
	"Hook and line": ["CrateWood", "", "ToolBox", "CrateWood"],
	"Heavy load": ["ToolBox", "ToolBox", "MailBag"],
	"Grand opening": ["CrateWood", "MailBag", "MarketStall"],
	"Stock run": ["ParcelStack", "MarketStall", "CrateWood"],
	"After hours": ["", "BoxingBag"],
	"Tea round": ["CrateWood", "TeaGlass", "HandCart"],
	"A better pitch": ["", "MarketStall"],
	"Second innings": ["CrateFish", "CricketKit"],
	"Old seed trail": ["CrateWood", "SackRice", "WheelBarrow"],
	"Neighbourhood relay": ["FlagPole", "TrophyCup"],
	"Departures": ["", "MailBag"],
	"Keeper's parcel": ["ParcelStack", "ParcelStack"],
}
# Props used continuously during the race, even between checkpoints.
const RACE_LOADS := {"Neighbourhood relay": "FlagPole", "Front page": "CameraSmall"}
const OBJECTS := {
	"first aid": "FirstAidBox", "first-aid": "FirstAidBox", "milk": "MilkCan",
	"tyre": "TyreSpare", "camera": "CameraTripod", "megaphone": "Megaphone",
	"fish crate": "CrateFish", "crate": "CrateWood", "parcel": "ParcelStack",
	"toolbox": "ToolBox", "fuel can": "FuelCan", "flag": "FlagPole",
	"boxing bag": "BoxingBag", "loudspeaker": "Loudspeaker", "trophy": "TrophyCup",
	"school board": "SchoolBoard", "festival lamp": "FestivalLamp",
}

var _meshes := {}
var _materials := {}
var _place: Node3D
var _part: MeshInstance3D
var _hand: SkeletonModifier3D
var _object := ""


static func objective(job: Dictionary, index: int) -> String:
	var step: Dictionary = job.steps[index]
	var props: Array = STEPS.get(job.title, [])
	if index < props.size():
		return props[index]
	var text: String = step.text.to_lower()
	for word: String in OBJECTS:
		if word in text:
			return OBJECTS[word]
	if step.kind == "collect":
		return "ParcelStack"
	if step.kind == "race" and job.place != "Stunt square":
		return "StartGate" if "gates" in text else "CheckPost"
	return ""


func _load(item: String) -> void:
	var path: String = SOURCES.get(item, SET)
	if _meshes.has(item):
		return
	if not _materials.has(path):
		_materials[path] = load(path + ".tres")
	# Read only the requested resource. Two sets contain different ToolBox meshes.
	var state := (load(path + ".glb") as PackedScene).get_state()
	for i in state.get_node_count():
		if state.get_node_name(i) != item or state.get_node_type(i) != &"MeshInstance3D":
			continue
		for j in state.get_node_property_count(i):
			if state.get_node_property_name(i, j) == &"mesh":
				_meshes[item] = state.get_node_property_value(i, j)
				return
	push_error("Missing prop %s in %s" % [item, path])


func enter_step(player: CharacterBody3D, job: Dictionary, step: Dictionary, cargo: bool) -> void:
	if cargo:
		return
	drop()
	if step.kind == "race" and RACE_LOADS.has(job.title):
		pickup(player, RACE_LOADS[job.title])


func mark(game: Node3D, job: Dictionary, index: int, at: Vector3, previous: Vector3) -> void:
	var item := objective(job, index)
	if item.is_empty():
		hide_marker()
		return
	if _place == null:
		_place = Node3D.new()
		_part = MeshInstance3D.new()
		_part.visibility_range_end = 100
		_place.add_child(_part)
		_place.add_to_group("grounded")
		_place.tree_entered.connect(func(): Users.changed())
		_place.tree_exited.connect(func(): Users.changed())
		game.add_child(_place)
	if item != _object:
		_load(item)
		if not _meshes.has(item):
			hide_marker()
			return
		_object = item
		_part.mesh = _meshes[item]
		_part.material_override = _materials[SOURCES.get(item, SET)]
		var bounds := _part.mesh.get_aabb()
		_part.position = -Vector3(bounds.get_center().x, bounds.position.y, bounds.get_center().z)
		_place.set_meta("patch", Vector2(bounds.size.x, bounds.size.z) * 1.25)
	var way := previous - at
	_place.rotation.y = atan2(way.x, way.z)
	_place.position = at
	# Keep the meeting spot and vehicle entry clear of solid scenery.
	if job.steps[index].kind in ["talk", "fight", "ride", "deliver"]:
		_place.position += _place.basis.x * (0.9 + _part.mesh.get_aabb().size.x * 0.5)
	_place.set_meta("ground", Plane(Vector3.UP, at.y))
	_place.show()


func hide_marker() -> void:
	_object = ""
	if _place != null:
		_place.hide()


func pickup(player: CharacterBody3D, item := "") -> void:
	if is_instance_valid(_hand):
		return
	if item.is_empty():
		item = _object
	if item == "CameraTripod":
		item = "CameraSmall"
	if item.is_empty():
		return
	_load(item)
	if not _meshes.has(item):
		return
	_hand = Held.mission(player.char_instance, player.current_char, item, _meshes[item],
		_materials[SOURCES.get(item, SET)])


func drop() -> void:
	if is_instance_valid(_hand):
		_hand.queue_free()
	_hand = null


func clear() -> void:
	drop()
	if _place != null:
		_place.queue_free()
	_place = null
	_part = null
	_object = ""
	_meshes.clear()
	_materials.clear()
