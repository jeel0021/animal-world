extends Node
## Jugaad upgrades of one vehicle: the rocket and the monster tyres.

const Things := preload("res://scripts/things.gd")
const GROW := 1.25  ## monster tyres are the vehicle's own tyres, made this much bigger

var rocket := false
var monster := false
var heat := 0.0
var lift := 0.0  ## how much higher the body stands on monster tyres
var overheated := false

var _booster: Node3D
var _flames: Array[CPUParticles3D] = []
var _axles := {}  ## wheel socket and its height on normal tyres


func set_rocket(on: bool, model: Node3D) -> void:
	rocket = on
	if on and _booster == null:
		_booster = Node3D.new()
		model.find_child("Socket_Rear").add_child(_booster)
		for side in [-0.2, 0.2]:  # two gas cylinders lying down, each with a bucket for a nozzle
			for part in [["GasCylinder", 0.05, 0.72, 0.0], ["Bucket", -0.62, 0.62, 0.0]]:
				var thing := Things.node(part[0])
				thing.scale = Vector3.ONE * part[2]
				thing.rotation.x = PI / 2.0
				thing.position = Vector3(side, 0.0, part[1])
				_booster.add_child(thing)
			var flame := _make_flame()
			flame.position = Vector3(side, 0.0, -0.66)
			_booster.add_child(flame)
			_flames.append(flame)
	if _booster != null:
		_booster.visible = on
		burn(false)


## Bigger wheels sit lower, so the tyre keeps clear of the mudguard and the body rises.
func set_monster(on: bool, model: Node3D, radius: float) -> void:
	monster = on
	if _axles.is_empty():
		for socket: Node3D in model.find_children("Socket_Wheel_*"):
			_axles[socket] = socket.position.y
	var extra := radius * (GROW - 1.0) if on else 0.0
	for socket: Node3D in _axles:
		socket.position.y = _axles[socket] - extra
		socket.scale = Vector3.ONE * (GROW if on else 1.0)
	lift = extra * 2.0
	model.position.y = lift


## Heats up or cools down. Returns true while the rocket pushes.
func boost(delta: float, wanted: bool) -> bool:
	var pushing := rocket and wanted and not overheated
	heat = clampf(heat + delta * (0.32 if pushing else -0.28), 0.0, 1.0)
	if heat >= 1.0:
		overheated = true
	elif heat < 0.25:
		overheated = false
	burn(pushing)
	return pushing


func burn(on: bool) -> void:
	for flame in _flames:
		flame.emitting = on


func _make_flame() -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 28
	p.lifetime = 0.24
	p.direction = Vector3(0.0, 0.0, -1.0)
	p.spread = 14.0
	p.gravity = Vector3(0.0, 1.5, 0.0)
	p.initial_velocity_min = 6.0
	p.initial_velocity_max = 11.0
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.4
	var ball := SphereMesh.new()
	ball.radius = 0.11
	ball.height = 0.22
	ball.radial_segments = 6
	ball.rings = 4
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.0, 0.52, 0.12, 0.92)
	mat.emission_enabled = true
	mat.emission = Color(1.0, 0.45, 0.08)
	mat.emission_energy_multiplier = 2.5
	ball.material = mat
	p.mesh = ball
	return p
