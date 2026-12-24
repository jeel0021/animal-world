extends Node
## Lets vehicles hit and frighten the people around them. Vehicles and people do not push each other as solid bodies.

signal person_hit(vehicle: CharacterBody3D, at: Vector3)

const WARN := 0.9  ## seconds ahead of a vehicle in which people notice it

var _users := preload("res://scripts/road_users.gd").new()
var traffic: Array[CharacterBody3D] = []
var vehicles: Array[CharacterBody3D]


func _physics_process(_delta: float) -> void:
	var people := _users.members(get_tree(), &"characters")
	_check(vehicles, people)
	_check(traffic, people)


func _check(cars: Array[CharacterBody3D], people: Array[Node]) -> void:
	for vehicle in cars:
		var speed := vehicle.velocity.length()
		if speed < 1.0:
			continue
		var way := vehicle.velocity / speed
		for person: CharacterBody3D in people:
			if person.in_vehicle != null:
				continue
			var gap := person.global_position - vehicle.global_position
			var local := gap * vehicle.global_basis
			if absf(local.x) < vehicle.half_size.x + 0.3 and absf(local.z) < vehicle.half_size.z + 0.35 and absf(gap.y) < 1.8:
				if person.reactions.rank < person.Reactions.Rank.HIT:
					person.reactions.crash(Vector3(way.x, 0.0, way.z), speed)
					person.sound("crash", -6.0)
					person_hit.emit(vehicle,person.global_position)
			elif speed > 5.0 and not vehicle.patrolled:  # nobody fears a patrol
				var ahead := gap.dot(way)
				if ahead > 0.0 and ahead < speed * WARN and (gap - way * ahead).length() < 1.6:
					person.reactions.scared.emit(vehicle.global_position)
