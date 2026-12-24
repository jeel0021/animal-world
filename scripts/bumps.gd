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
		var pose := vehicle.global_transform
		var half: Vector3 = vehicle.half_size
		var side := half.x + 0.3
		var end := half.z + 0.35
		var warns: bool = speed > 5.0 and not vehicle.patrolled
		var reach := speed * WARN
		# Hits use world height but local width and length. Allow for pitched
		# traffic on hills before rejecting anyone outside both tests.
		var up := absf(pose.basis.y.y)
		var radius := (Vector2(side, end).length() + 1.8) / up if up > 0.0 else INF
		var limit := maxf(radius * radius, reach * reach + 1.6 * 1.6 if warns else 0.0)
		for person: CharacterBody3D in people:
			if person.in_vehicle != null:
				continue
			var gap := person.global_position - pose.origin
			if gap.length_squared() > limit:
				continue
			var local := gap * pose.basis
			if absf(local.x) < side and absf(local.z) < end and absf(gap.y) < 1.8:
				if person.reactions.rank < person.Reactions.Rank.HIT:
					person.reactions.crash(Vector3(way.x, 0.0, way.z), speed)
					person.sound("crash", -6.0)
					person_hit.emit(vehicle,person.global_position)
			elif warns:  # nobody fears a patrol
				var ahead := gap.dot(way)
				if ahead > 0.0 and ahead < reach and (gap - way * ahead).length_squared() < 1.6 * 1.6:
					person.reactions.scared.emit(vehicle.global_position)
