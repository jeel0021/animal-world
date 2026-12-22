extends RefCounted
## Every playable hero in one table. A new hero needs one line here, a material, and a portrait in app/assets/.

const HEROES := {
	"Tiger": "Male",
	"Tigress": "Female",
	"Bear": "Bear",
	"SheBear": "SheBear",
	"Stag": "Stag",
	"Doe": "Doe",
}
const LOOPS := ["idle", "walk", "run", "sprint", "drive_bike", "drive_auto", "sit_passenger", "talk"]
## Ground speed in m/s that each clip covers at normal playback, from scripts/hero/check_motion.py.
const STRIDE := {
	"Male": {"walk": 1.06, "run": 3.00, "sprint": 4.89},
	"Female": {"walk": 1.03, "run": 2.89, "sprint": 4.71},
	"Bear": {"walk": 1.06, "run": 2.97, "sprint": 4.85},
	"SheBear": {"walk": 1.05, "run": 2.97, "sprint": 4.83},
	"Stag": {"walk": 1.07, "run": 3.00, "sprint": 4.90},
	"Doe": {"walk": 1.02, "run": 2.85, "sprint": 4.66},
}

static var _motion: Dictionary = {}


static func stride(hero: String, clip: String) -> float:
	return STRIDE[HEROES[hero]].get(clip, 0.0)


## Returns the hero scene with its material and an AnimationPlayer child named "Motion".
static func create(hero: String) -> Node3D:
	var node := (load("res://assets/heroes/%s.glb" % hero) as PackedScene).instantiate() as Node3D
	var mesh := node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	mesh.set_surface_override_material(0, load("res://assets/heroes/%s.tres" % hero) as Material)
	var player := AnimationPlayer.new()
	player.name = "Motion"
	node.add_child(player)
	player.root_node = NodePath("..")
	player.add_animation_library("", _library(HEROES[hero]))
	return node


## One shared clip library per body size.
static func _library(size: String) -> AnimationLibrary:
	if not _motion.has(size):
		var source := (load("res://assets/heroes/motion/HeroMotion_%s.glb" % size) as PackedScene).instantiate()
		var player := source.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
		var library := player.get_animation_library("")
		for clip in LOOPS:
			library.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		_motion[size] = library
		source.free()
	return _motion[size]
