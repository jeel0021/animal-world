extends RefCounted
## Every playable hero in one table, then their other clothes, then the townspeople. A new hero needs one line here, a material, and a portrait in app/assets/.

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
## Townspeople. They have their own joints and borrow the clips of the body size whose hips stand as high.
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
}
const LOOPS := ["idle", "walk", "run", "sprint", "drive_bike", "drive_auto", "drive_car", "sit_passenger", "talk", "block", "scared", "run_scared", "hands_up",
	"fight_idle", "fight_forward", "fight_back", "fight_left", "fight_right", "phone", "clap", "sit_bench", "sweep", "sell",
	"leap_air", "slide", "balance", "bike_trick_up", "bike_trick_side", "bike_cheer",
	"carry_box", "repair", "dig", "throw_fish", "dance", "fly_flap", "fly_glide", "charge",
	"eat", "drink_tea", "sit_salon", "repair_engine", "drive_truck", "drive_scooter"]
## Ground speed in m/s that each clip covers at normal playback, from scripts/hero/check_motion.py.
const STRIDE := {
	"Male": {"walk": 1.53, "run": 3.80, "sprint": 5.27, "run_scared": 4.61, "fight_forward": 1.62, "fight_back": 1.62, "fight_left": 1.62, "fight_right": 1.62, "balance": 0.79, "charge": 3.55},
	"Female": {"walk": 1.48, "run": 3.67, "sprint": 5.10, "run_scared": 4.45, "fight_forward": 1.56, "fight_back": 1.56, "fight_left": 1.56, "fight_right": 1.56, "balance": 0.77, "charge": 3.42},
	"Bear": {"walk": 1.50, "run": 3.72, "sprint": 5.17, "run_scared": 4.53, "fight_forward": 1.61, "fight_back": 1.61, "fight_left": 1.61, "fight_right": 1.61, "balance": 0.78, "charge": 3.52},
	"SheBear": {"walk": 1.51, "run": 3.75, "sprint": 5.21, "run_scared": 4.57, "fight_forward": 1.60, "fight_back": 1.60, "fight_left": 1.60, "fight_right": 1.60, "balance": 0.78, "charge": 3.51},
	"Stag": {"walk": 1.46, "run": 3.61, "sprint": 5.00, "run_scared": 4.38, "fight_forward": 1.62, "fight_back": 1.62, "fight_left": 1.62, "fight_right": 1.62, "balance": 0.76, "charge": 3.55},
	"Doe": {"walk": 1.43, "run": 3.49, "sprint": 4.83, "run_scared": 4.23, "fight_forward": 1.54, "fight_back": 1.54, "fight_left": 1.54, "fight_right": 1.54, "balance": 0.74, "charge": 3.38},
}

static var _motion: Dictionary = {}


## Body size of a hero, an outfit or a townsperson. Empty when there is no such model.
static func size_of(who: String) -> String:
	return HEROES.get(who, OUTFITS.get(who, PEOPLE.get(who, "")))


static func playable(who: String) -> bool:
	return HEROES.has(who) or OUTFITS.has(who)


static func stride(hero: String, clip: String) -> float:
	return STRIDE[size_of(hero)].get(clip, 0.0)


## Returns the hero scene with its material and an AnimationPlayer child named "Motion".
static func create(hero: String) -> Node3D:
	var path := "res://assets/%s/%s" % ["heroes" if HEROES.has(hero) else "outfits" if OUTFITS.has(hero) else "people", hero]
	var node := (load(path + ".glb") as PackedScene).instantiate() as Node3D
	var mesh := node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	mesh.set_surface_override_material(0, load(path + ".tres") as Material)
	var player := AnimationPlayer.new()
	player.name = "Motion"
	node.add_child(player)
	player.root_node = NodePath("..")
	player.add_animation_library("", _library(size_of(hero)))
	return node


## One shared clip library per body size.
static func _library(size: String) -> AnimationLibrary:
	if not _motion.has(size):
		var library := load("res://assets/heroes/motion/HeroMotion_%s.res" % size) as AnimationLibrary
		for clip in LOOPS:
			library.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		_motion[size] = library
	return _motion[size]
