extends SceneTree
## Run headless. Use real collision queries without loading an island scene.
const Police := preload("res://world/police.gd")
const Traffic := preload("res://world/traffic.gd")
const Patrol := preload("res://scripts/patrol.gd")

class Callout extends Police:
	# The real dispatch loads meshes. Keep the headless test asset-free.
	func _dispatch(at: Vector3) -> Node:
		var unit := Patrol.new()
		unit.vehicle = Car.new()
		unit.officer = Officer.new()
		unit.officer.in_vehicle = unit.vehicle
		unit.vehicle.position = at + Vector3.LEFT*20
		_game.add_child(unit.vehicle)
		_game.add_child(unit.officer)
		_game.vehicles.append(unit.vehicle)
		return unit

class Street extends Node3D:
	var vehicles := []
	var crowd := {"_cost":{}}
	var commands = self
	var warning := ""
	var _enter_until := 0

	func say(message: String) -> void:
		warning = message

	func _teleport_actor(at: Vector3, _yaw: float) -> void:
		player.position = at

	func _forget_vehicle(car: CharacterBody3D) -> void:
		vehicles.erase(car)

	var patrol: Node
	var active_vehicle: CharacterBody3D
	var player := Officer.new()

class Officer extends CharacterBody3D:
	var foe: CharacterBody3D
	var in_vehicle: CharacterBody3D
	var home: Vector3
	var reactions := preload("res://scripts/reactions.gd").new()

class Car extends CharacterBody3D:
	var half_size := Vector3.ONE
	var pursuit := false

func _shape(body: CollisionObject3D, size: Vector3) -> void:
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)

func _yield_test(street: Node3D) -> void:
	var traffic := Traffic.new()
	var driver := Traffic.Car.new()
	driver.lane = Traffic.Lane.new()
	driver.lane.points = PackedVector3Array([Vector3.ZERO,Vector3.FORWARD*50])
	driver.lane.run.append(50)
	driver.lane.mouth = 1
	driver.collision_layer = 0
	driver.body = MeshInstance3D.new()
	driver.add_child(driver.body)
	driver.wheels = MultiMesh.new()
	driver.wheels.transform_format = MultiMesh.TRANSFORM_3D
	driver.wheels.instance_count = 4
	var behind := Car.new()
	street.add_child(behind)
	behind.position = Vector3.BACK*8
	behind.pursuit = true
	traffic._drive(driver,.1,[behind])
	assert(driver.position.x < 0)
	behind.pursuit = false
	traffic._drive(driver,.1,[behind])
	assert(is_zero_approx(driver.position.x))
	driver.free()
	traffic.free()
	behind.free()

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var street := Street.new()
	root.add_child(street)
	street.add_child(street.player)
	var police := Callout.new()
	police._game = street
	var unit := Patrol.new()
	street.patrol = unit
	unit.officer = Officer.new()
	unit.vehicle = Car.new()
	street.add_child(unit.vehicle)
	street.add_child(unit.officer)
	unit.officer.in_vehicle = unit.vehicle
	var wall := StaticBody3D.new()
	_shape(wall,Vector3(5,4,1))
	wall.position = Vector3(0,1,5)
	street.add_child(wall)
	var car := Car.new()
	car.position = Vector3(10,1,0)
	_shape(car,Vector3(2,1,4))
	street.add_child(car)
	for z in [-3,3]:
		var block := StaticBody3D.new()
		_shape(block,Vector3(3,3,1))
		block.position = Vector3(10,1,z)
		street.add_child(block)
	await physics_frame
	await physics_frame
	_yield_test(street)
	assert(not police.sees(Vector3(0,0,10)))
	assert(police.sees(Vector3(0,0,-10)))
	assert(not police.sees(Vector3(0,0,-80)))
	assert(police._boxed(car))
	police._fight(Vector3(0,0,10))
	assert(police.level==0)
	police._fight(Vector3(0,0,-10))
	police._follow(unit,Vector3.ZERO,false)
	assert(police.level==1 and not unit.chasing and unit.target==Vector3(0,0,-10))
	police.report(Vector3.ZERO)
	assert(police.level==1)
	police._cooldown=0
	street.active_vehicle=car
	police._impact(unit.vehicle,Vector3.ZERO)
	assert(police.level==1)
	police._impact(car,car.position)
	police._follow(unit,car.position,false)
	assert(police.level==2 and unit.chasing and unit.vehicle.pursuit)
	for i in 2:
		police._cooldown=0
		police.report(Vector3.ZERO)
	assert(police.level==3)
	police.tick(.2)
	assert(police.units().size()==2 and police._backup.vehicle.pursuit)
	police._backup.officer.reactions.free()
	police._release()
	assert(police.units().size()==1 and street.vehicles.is_empty())
	assert(not police.advance(1,false,true))
	assert(not police.advance(1,true,true))
	assert(police.advance(.3,true,true))
	for expected in [2,1,0]:
		police.advance(Police.FADE,false,false)
		assert(police.level==expected)
	police._follow(unit,Vector3.ZERO,false)
	assert(not unit.chasing and not unit.vehicle.pursuit)
	police._posts.assign([Vector3.ZERO,Vector3.RIGHT*40])
	assert(police.nearest_post(Vector3.RIGHT*35)==Vector3.RIGHT*40)
	street.active_vehicle = null
	unit.officer.in_vehicle = null
	street.player.velocity = Vector3.RIGHT
	assert(not police._caught(Vector3.ZERO,null))
	street.player.velocity = Vector3.ZERO
	assert(police._caught(Vector3.ZERO,null))
	street.player.reactions.grit = 1
	police.level = 2
	await police._restart(Vector3.RIGHT*35)
	assert(street.player.position==Vector3.RIGHT*40 and police.level==0)
	assert(street.player.reactions.grit==street.player.reactions.tough and not street.warning.is_empty())
	unit.officer.reactions.free()
	street.player.reactions.free()
	unit.free()
	street.free()
	print("Police checks passed")
	quit()
