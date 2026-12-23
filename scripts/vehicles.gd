extends RefCounted
## Every vehicle in one table. A new one needs one line here, a model from scripts/models/ and a button in the app.
## box: width, height, length in metres. turn: radians a second. steer: radians the front wheel turns, on the motorcycle as far as the shortest arms reach. view: how far back the camera sits.

const VEHICLES := {
	"motorcycle": {"model": "motorcycle/Motorcycle", "clip": "drive_bike", "say": "Motorcycle", "box": Vector3(0.75, 1.15, 2.0),
		"wheel": 0.313, "top": 26.0, "accel": 15.5, "turn": 2.05, "steer": 0.22, "lean": 0.42, "view": 4.4, "engine": "bike_engine", "horn": "bike_horn", "pitch": 1.0},
	"auto_rickshaw": {"model": "auto_rickshaw/AutoRickshaw", "clip": "drive_auto", "say": "Auto-rickshaw", "box": Vector3(1.4, 1.85, 3.0),
		"wheel": 0.27, "top": 21.0, "accel": 12.0, "turn": 1.68, "steer": 0.45, "lean": 0.0, "view": 5.6, "engine": "auto_engine", "horn": "auto_horn", "pitch": 1.0},
	"hatchback": {"model": "hatchback/Hatchback", "clip": "drive_car", "say": "Car", "box": Vector3(1.55, 1.7, 3.55),
		"wheel": 0.325, "top": 31.0, "accel": 14.0, "turn": 1.5, "steer": 0.45, "lean": 0.0, "view": 6.4, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.62},
	"jeep": {"model": "jeep/Jeep", "clip": "drive_car", "say": "Jeep", "box": Vector3(1.55, 1.5, 3.55),
		"wheel": 0.365, "top": 28.0, "accel": 15.0, "turn": 1.55, "steer": 0.45, "lean": 0.0, "view": 6.4, "engine": "auto_engine", "horn": "bike_horn", "pitch": 0.5},
	"police_car": {"model": "police_car/PoliceCar", "clip": "drive_car", "say": "Police car", "box": Vector3(1.75, 1.85, 3.9),
		"wheel": 0.353, "top": 34.0, "accel": 16.0, "turn": 1.6, "steer": 0.45, "lean": 0.0, "view": 6.8, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.55},
}


## Returns the model with its materials. It faces -Z like everything else in the game.
static func create(kind: String) -> Node3D:
	var path: String = "res://assets/" + VEHICLES[kind].model
	var node := (load(path + ".glb") as PackedScene).instantiate() as Node3D
	var paint := load(path + ".tres") as Material
	var glass := load("res://assets/glass/Glass.tres") as Material
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		mesh.set_surface_override_material(0, glass if mesh.name == "Glass" else paint)
		if mesh.name == "Glass":
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.name = "Model"
	node.rotation.y = PI
	return node
