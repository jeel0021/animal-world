extends RefCounted
## Every playable hero in one table, then their other clothes, then the townspeople. A new hero needs one line here, a material, and a portrait in app/assets/.

const Skins := preload("res://scripts/skins.gd")
const HEROES := {
	"Tiger": "Male",
	"Tigress": "Female",
	"Bear": "Bear",
	"SheBear": "SheBear",
	"Stag": "Stag",
	"Doe": "Doe",
}
## Other clothes: a whole second model on the same joints. Its name works wherever a hero's name works.
const OUTFITS := {
	"TigerKurta": "Male",
	"TigressJacket": "Female",
}
## Townspeople. Each uses the joints and clips of its listed size.
const PEOPLE := {
	"Rhino": "Bear",
	"Peahen": "Female",
	"Macaque": "Male",
	"Nilgai": "Male",
	"Buffalo": "Bear",
	"Fox": "Female",
	"Goat": "Male",
	"Langur": "Male",
	"Lion": "Male",
	"Lioness": "Female",
	"Wolf": "Male",
	"BuffaloCow": "SheBear",
	"SheGoat": "Female",
	"LangurNurse": "Female",
	"SheWolf": "Female",
	"Eagle": "Male",
	"Parrot": "Female",
	"Peacock": "Male",
}
const COLOURS := {
	"Fox_1": "Fox", "Fox_2": "Fox",
	"Goat_1": "Goat", "Goat_2": "Goat",
	"Langur_1": "Langur", "Langur_2": "Langur",
	"Buffalo_1": "Buffalo", "Buffalo_2": "Buffalo",
}
const LOOPS := ["idle", "walk", "run", "sprint", "drive_bike", "drive_auto", "drive_car", "sit_passenger", "talk", "block", "scared", "run_scared", "hands_up",
	"fight_idle", "fight_forward", "fight_back", "fight_left", "fight_right", "phone", "clap", "sit_bench", "sweep", "sell",
	"swim", "swim_fast", "swim_idle", "wade", "leap_air", "slide", "balance", "bike_trick_up", "bike_trick_side", "bike_cheer",
	"carry_box", "repair", "dig", "throw_fish", "dance", "charge",
	"eat", "drink_tea", "sit_salon", "repair_engine", "drive_truck", "drive_scooter"]
## Ground speed in m/s that each clip covers at normal playback, from scripts/hero/check_motion.py.
const STRIDE := {
	"Male": {"wade": 1.53, "walk": 1.53, "run": 3.80, "sprint": 5.27, "run_scared": 4.61, "fight_forward": 1.62, "fight_back": 1.62, "fight_left": 1.62, "fight_right": 1.62, "balance": 0.79, "charge": 3.55},
	"Female": {"wade": 1.48, "walk": 1.48, "run": 3.67, "sprint": 5.10, "run_scared": 4.45, "fight_forward": 1.56, "fight_back": 1.56, "fight_left": 1.56, "fight_right": 1.56, "balance": 0.77, "charge": 3.42},
	"Bear": {"wade": 1.50, "walk": 1.50, "run": 3.72, "sprint": 5.17, "run_scared": 4.53, "fight_forward": 1.61, "fight_back": 1.61, "fight_left": 1.61, "fight_right": 1.61, "balance": 0.78, "charge": 3.52},
	"SheBear": {"wade": 1.51, "walk": 1.51, "run": 3.75, "sprint": 5.21, "run_scared": 4.57, "fight_forward": 1.60, "fight_back": 1.60, "fight_left": 1.60, "fight_right": 1.60, "balance": 0.78, "charge": 3.51},
	"Stag": {"wade": 1.46, "walk": 1.46, "run": 3.61, "sprint": 5.00, "run_scared": 4.38, "fight_forward": 1.62, "fight_back": 1.62, "fight_left": 1.62, "fight_right": 1.62, "balance": 0.76, "charge": 3.55},
	"Doe": {"wade": 1.43, "walk": 1.43, "run": 3.49, "sprint": 4.83, "run_scared": 4.23, "fight_forward": 1.54, "fight_back": 1.54, "fight_left": 1.54, "fight_right": 1.54, "balance": 0.74, "charge": 3.38},
}

## The long tails grow from the belt, not from between the legs. Metres above the joint in the model. Clips only turn the tail, so this holds in all of them.
const TAIL_LIFT := {"Tiger": 0.09, "TigerKurta": 0.09, "Tigress": 0.105, "TigressJacket": 0.105, "Lion": 0.09, "Lioness": 0.105, "Wolf": 0.09, "SheWolf": 0.105, "Fox": 0.09, "Langur": 0.09, "LangurNurse": 0.105, "Macaque": 0.09, "Buffalo": 0.09, "BuffaloCow": 0.105, "Goat": 0.09, "SheGoat": 0.105, "Nilgai": 0.09, "Rhino": 0.09}

static var _motion: Dictionary = {}


# Vertical fit in millimetres by saved clip and rig. The feet and hands
# stay on their sockets via Contact after the seat adjustment.
const FIT := {
	"drive_bike":{"Male":43,"Female":26,"Bear":-26,"SheBear":35,"Stag":8,"Doe":10},
	"drive_auto":{"Male":16,"Female":-6,"Bear":23,"SheBear":-8},
	"drive_car":{"Male":9,"Female":-16,"Bear":25,"SheBear":-17,"Doe":6},
	"drive_scooter":{"Bear":4},
}

static func seat_height(hero: String, clip: String, vehicle := "") -> float:
	var body_size := size_of(hero)
	var adjustment: int = FIT.get(clip,{}).get(body_size,0)
	if vehicle=="tempo":
		# The shorter pedal reach changes where the thighs meet this seat.
		adjustment += int({"Female":34,"SheBear":48,"Doe":10}.get(body_size,0))
	return -.625 + adjustment*.001


## Body size of a hero, an outfit or a townsperson. Empty when there is no such model.
static func size_of(who: String) -> String:
	return HEROES.get(who, OUTFITS.get(who, PEOPLE.get(COLOURS.get(who, who), "")))


static func playable(who: String) -> bool:
	return size_of(who) != ""


static func stride(hero: String, clip: String) -> float:
	return STRIDE[size_of(hero)].get(clip, 0.0)


## Returns the hero scene with its material and an AnimationPlayer child named "Motion". A skin is a costume from skins.gd.
static func create(hero: String, street := false, skin := "") -> Node3D:
	var model: String = COLOURS.get(hero, hero)
	var path := "res://assets/%s/%s" % ["heroes" if HEROES.has(hero) else "outfits" if OUTFITS.has(hero) else "people", model]
	var suffix := "Street" if street and PEOPLE.has(model) and ResourceLoader.exists(path + "Street.glb") else ""
	var node := (load(path + suffix + ".glb") as PackedScene).instantiate() as Node3D
	var mesh := node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var skeleton := mesh.get_node(mesh.skeleton)
	skeleton.set_meta("body_size",size_of(hero))
	if TAIL_LIFT.has(model):
		_lift_tail(skeleton, TAIL_LIFT[model])
	if mesh.find_blend_shape_by_name("Wings") >= 0:
		skeleton.set_meta("tail_inside", true)  # a bird shows its tail only with open wings
		# Closed wings and tail are folded to almost nothing, so detail reduction drops them and they open as stumps.
		mesh.lod_bias = 128.0
	var paint := load(path + ".tres") as StandardMaterial3D
	if COLOURS.has(hero):
		paint = paint.duplicate() as StandardMaterial3D
		paint.albedo_texture = load("res://assets/people/colours/%s.webp" % hero)
	mesh.set_surface_override_material(0, paint if skin == "" else Skins.dress(model, skin, paint))
	var player := AnimationPlayer.new()
	player.name = "Motion"
	node.add_child(player)
	player.root_node = NodePath("..")
	var library := _library(size_of(hero))
	if preload("res://scripts/abilities.gd").of(hero).move == "Fly":
		# Keep the original unprefixed clip names without modifying the shared library.
		var combined := AnimationLibrary.new()
		var flight := load("res://assets/heroes/motion/BirdMotion_%s.res" % size_of(hero)) as AnimationLibrary
		for source: AnimationLibrary in [library, flight]:
			for clip in source.get_animation_list():
				combined.add_animation(clip, source.get_animation(clip))
		player.set_meta("flight", flight)
		player.set_meta("common", library)
		library = combined
	player.add_animation_library("", library)
	if mesh.get_blend_shape_count() > 0:
		player.animation_started.connect(_fold_clothing.bind(mesh))
	if mesh.find_blend_shape_by_name("ArmUpL") >= 0:
		var shoulders := preload("res://scripts/shoulder_shape.gd").new()
		shoulders.mesh = mesh
		node.add_child(shoulders)
	return node


static func _lift_tail(skeleton: Skeleton3D, lift: float) -> void:
	var bone := skeleton.find_bone("Tail0")
	var hips := skeleton.get_bone_global_rest(skeleton.get_bone_parent(bone)).basis.orthonormalized()
	var rest := skeleton.get_bone_rest(bone)
	rest.origin += hips.inverse() * Vector3(0.0, lift, 0.0)
	skeleton.set_bone_rest(bone, rest)
	skeleton.set_bone_pose_position(bone, rest.origin)


## Pose corrections shape the cloth while shared clips drive the joints.
static func _fold_clothing(clip: StringName, mesh: MeshInstance3D) -> void:
	if clip == &"bike_cheer":
		clip = &"drive_bike"
	for index in mesh.get_blend_shape_count():
		if mesh.mesh.get_blend_shape_name(index) in [&"Wings", &"Fan", &"ArmUpL", &"ArmUpR"]:
			continue
		mesh.set_blend_shape_value(index, 1.0 if mesh.mesh.get_blend_shape_name(index) == clip else 0.0)


## One shared clip library per body size.
static func _library(size: String) -> AnimationLibrary:
	var cached := _motion.get(size) as WeakRef
	if cached != null and cached.get_ref() != null:
		return cached.get_ref()
	var library := load("res://assets/heroes/motion/HeroMotion_%s.res" % size) as AnimationLibrary
	for clip in LOOPS:
		library.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_motion[size] = weakref(library)
	return library
