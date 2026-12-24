extends RefCounted
## Every vehicle in one table. A new one needs one line here, a model from scripts/models/.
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
	"bus": {"model": "traffic/Traffic", "part": "CityBus", "clip": "drive_truck", "say": "City Bus", "box": Vector3(2.50,3.34,10.50), "wheel": 0.54184, "top": 19, "accel": 5, "turn": 0.69, "steer": 0.38, "lean": 0, "view": 12, "brake": 12, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.43, "cruise": 8, "gap": 4},
	"truck": {"model": "traffic/Traffic", "part": "CargoTruck", "clip": "drive_truck", "say": "Cargo Truck", "box": Vector3(2.44,3.32,7.50), "wheel": 0.56934, "top": 21, "accel": 5.8, "turn": 0.76, "steer": 0.4, "lean": 0, "view": 10, "brake": 13, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.46, "cruise": 8.5, "gap": 4},
	"van": {"model": "traffic/Traffic", "part": "MiniVan", "clip": "drive_car", "say": "Mini Van", "box": Vector3(1.56,2.19,3.70), "wheel": 0.322, "top": 26, "accel": 12, "turn": 1.4, "steer": 0.43, "lean": 0, "view": 6.6, "brake": 24, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.74, "cruise": 10, "gap": 3},
	"taxi": {"model": "traffic/Traffic", "part": "TaxiCar", "clip": "drive_car", "say": "Taxi Car", "box": Vector3(1.70,2.14,4.32), "wheel": 0.35948, "top": 30, "accel": 13, "turn": 1.48, "steer": 0.44, "lean": 0, "view": 7, "brake": 25, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.61, "cruise": 11, "gap": 3},
	"tempo": {"model": "traffic/Traffic", "part": "TempoVan", "clip": "drive_auto", "say": "Tempo Van", "box": Vector3(1.54,2.22,3.32), "wheel": 0.28966, "top": 19, "accel": 9, "turn": 1.53, "steer": 0.4, "lean": 0, "view": 6, "brake": 22, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.91, "cruise": 7, "gap": 2.5},
	"tanker": {"model": "traffic/Traffic", "part": "WaterTanker", "clip": "drive_truck", "say": "Water Tanker", "box": Vector3(2.42,2.96,7.00), "wheel": 0.54155, "top": 18, "accel": 4.8, "turn": 0.71, "steer": 0.36, "lean": 0, "view": 9.8, "brake": 11, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.4, "cruise": 7.5, "gap": 4.5},
	"scooter": {"model": "traffic/Traffic", "part": "DeliveryScooter", "clip": "drive_scooter", "say": "Delivery Scooter", "box": Vector3(.71,1.23,1.90), "wheel": 0.22481, "top": 23, "accel": 13, "turn": 2, "steer": 0.22, "lean": 0.4, "view": 4.6, "brake": 24, "engine": "bike_engine", "horn": "bike_horn", "pitch": 1.14, "cruise": 9, "gap": 1.6},
	"tractor": {"model": "traffic/Traffic", "part": "Tractor", "clip": "drive_truck", "say": "Tractor", "box": Vector3(1.98,2.37,6.80), "wheel": 0.675, "top": 12, "accel": 4.2, "turn": 0.73, "steer": 0.35, "lean": 0, "view": 9, "brake": 11, "engine": "auto_engine", "horn": "auto_horn", "pitch": 0.36, "cruise": 5, "gap": 3.5},
}


# Pack only the selected branch at load time. Mesh resources stay shared with traffic.
static var _parts := {}

static func register_part(kind: String, root: Node3D) -> void:
	var packed := PackedScene.new()
	for child in root.find_children("*", "", true, false):
		# The scene importer adds numeric suffixes even across separate branches.
		child.name = str(child.name).rstrip("0123456789")
		child.owner = root
	var result := packed.pack(root)
	assert(result == OK)
	_parts[kind] = packed

static func _wheel_pivots(node: Node3D) -> void:
	for wheel: MeshInstance3D in node.find_children("Wheel_*", "MeshInstance3D", false, false):
		var suffix := str(wheel.name).trim_prefix("Wheel_")
		var parent := node
		var hub := wheel.position
		var names := ["Socket_Wheel_"+suffix, "Spin_"+suffix]
		if suffix.begins_with("F"):
			names.push_front("Steering" if suffix=="F" else "Steering_"+suffix.right(1))
		for label in names:
			var pivot := Node3D.new()
			pivot.name = label
			parent.add_child(pivot)
			pivot.owner = node
			pivot.position = hub if parent==node else Vector3.ZERO
			parent = pivot
		wheel.owner = null
		wheel.reparent(parent,false)
		wheel.position = Vector3.ZERO
		wheel.owner = node
		parent.set_meta("radius",hub.y)

## Returns the model with its materials. It faces -Z like everything else in the game.
static func create(kind: String) -> Node3D:
	var path: String = "res://assets/" + VEHICLES[kind].model
	var scene: PackedScene = _parts.get(kind)
	if scene == null:
		scene = load(path + ".glb")
		if VEHICLES[kind].has("part"):
			var fleet := scene.instantiate()
			register_part(kind,fleet.find_child(VEHICLES[kind].part,true,false))
			fleet.free()
			scene = _parts[kind]
	var node := scene.instantiate() as Node3D
	if VEHICLES[kind].has("part"):
		_wheel_pivots(node)
	var paint := load(path + ".tres") as Material
	var glass := load("res://assets/glass/Glass.tres") as Material
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		mesh.set_surface_override_material(0, glass if mesh.name == "Glass" else paint)
		if mesh.name == "Glass":
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if node.has_node("Window_Lower"):
		var shell := node.get_node(VEHICLES[kind].part + "_Shell") as MeshInstance3D
		shell.set_surface_override_material(0,windows(node,paint))
		add_glazing(shell,glazing(node))
	node.set_meta("vehicle_kind",kind)
	node.set_meta("ride",VEHICLES[kind].clip)
	node.name = "Model"
	node.rotation.y = PI
	return node

static func add_glazing(shell: MeshInstance3D, material: ShaderMaterial) -> MeshInstance3D:
	var pane := MeshInstance3D.new()
	pane.mesh = shell.mesh
	pane.material_override = material
	pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shell.add_child(pane)
	return pane


static func glazing(node: Node3D) -> ShaderMaterial:
	if not node.has_node("Window_Lower"):
		return null
	var pane := ShaderMaterial.new()
	pane.shader = preload("res://scripts/driver_glass.gdshader")
	pane.set_shader_parameter("lower",node.get_node("Window_Lower").position)
	pane.set_shader_parameter("upper",node.get_node("Window_Upper").position)
	return pane


static func windows(node: Node3D, paint: Material) -> ShaderMaterial:
	if not node.has_node("Window_Lower"):
		return null
	var panel := ShaderMaterial.new()
	panel.shader = preload("res://scripts/driver_windows.gdshader")
	var finish := paint as StandardMaterial3D
	panel.set_shader_parameter("paint",finish.albedo_texture)
	panel.set_shader_parameter("rma",finish.roughness_texture)
	panel.set_shader_parameter("lower",node.get_node("Window_Lower").position)
	panel.set_shader_parameter("upper",node.get_node("Window_Upper").position)
	return panel
