extends SceneTree
## Walks a body over every kind of low edge. godot --headless --fixed-fps 60 --script scripts/world/check_steps.gd
## First bare boxes, then the real banks of town roads: from the pavement into the land and back.

const Character := preload("res://scripts/character.gd")
const Island := preload("res://world/island.gd")
const FAR := Vector3(0, 500, 0)

var _failed := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for edge: Array in [[0.05, true], [0.12, true], [0.2, true], [0.33, true], [0.6, false], [2.0, false]]:
		var stage := Node3D.new()
		root.add_child(stage)
		_box(stage, FAR + Vector3(0, -0.5, 0), Vector3(12, 1, 12))
		_box(stage, FAR + Vector3(0, edge[0] / 2.0, -3.5), Vector3(12, edge[0], 4))
		var body := await _body(stage, FAR + Vector3(0, 0.02, 0))
		var top := await _walk(body, Vector3.FORWARD, 150)
		var over: bool = body.global_position.y > FAR.y + float(edge[0]) - 0.05 and body.global_position.z < -2.0
		_check(over == edge[1], "edge of %.2f m, over it: %s, fastest rise %.3f m" % [edge[0], over, top])
		stage.free()
	var game := (load("res://world/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	while game.loading < 1.0:
		await process_frame
	var island: Node3D = game.find_children("*", "", true, false).filter(func(n: Node) -> bool: return n.get_script() == Island)[0]
	var tried := 0
	var stuck := []
	for road: Dictionary in island.data.roads:
		if road.edges.is_empty() or road.name.begins_with("runway") or road.name.begins_with("taxiway"):
			continue
		var count: int = road.line.size() / 5
		for k in range(12, count - 12, maxi(60, count / 4)):
			var bits := int(road.edges[k])
			if road.bridge.has(float(k)) or road.skip.has(float(k)):
				continue
			for side: int in 2:
				if (bits >> (6 * side)) & 32 == 0:
					continue
				var at := Vector3(road.line[k * 5], road.line[k * 5 + 1], road.line[k * 5 + 2])
				var next := Vector3(road.line[k * 5 + 5], 0, road.line[k * 5 + 7])
				var way := (next - at) * Vector3(1, 0, 1)
				var out := Vector3(-way.z, 0, way.x).normalized() * (-1.0 if side == 0 else 1.0)
				var from := at + out * (float(road.wide) / 2.0 + 6.0)
				from.y = Island.height(from.x, from.z) + 0.05
				if absf(from.y - at.y) > 1.2:
					continue  # a dam, nobody walks up there
				island.follow(from, true)
				for i in 3:
					await physics_frame
				var body := await _body(root, from)
				if body.is_on_floor():
					tried += 1
					await _walk(body, -out, 260)
					var left := (body.global_position - at).dot(out) - float(road.wide) / 2.0
					if left > 1.6 and _open(body, -out):
						stuck.append("%s %d side %d, stopped %.1f m from the road at %s" % [road.name, k, side, left, body.global_position])
				body.free()
	_check(stuck.is_empty() and tried > 20, "%d town banks, stuck at %d\n%s" % [tried, stuck.size(), "\n".join(stuck)])
	quit(_failed)


## Nothing tall in the way: a wall or a lamp may stop a body.
func _open(body: CharacterBody3D, way: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(body.global_position + Vector3.UP * 0.6, body.global_position + Vector3.UP * 0.6 + way * 0.8, 1, [body.get_rid()])
	return body.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _body(at: Node, place: Vector3) -> CharacterBody3D:
	var body: CharacterBody3D = Character.new()
	at.add_child(body)
	body.collision_mask = 1
	body.global_position = place
	for i in 12:
		await physics_frame
		body.move(1.0 / 60.0, Vector3.ZERO, 0.0)
	return body


func _walk(body: CharacterBody3D, way: Vector3, ticks: int) -> float:
	var most := 0.0
	for i in ticks:
		await physics_frame
		var seen: float = body.visual_root.global_position.y
		body.move(1.0 / 60.0, way, 1.6)
		most = maxf(most, body.visual_root.global_position.y - seen)
	return most


func _box(at: Node, place: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var part := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	part.shape = shape
	body.add_child(part)
	body.position = place
	at.add_child(body)


func _check(good: bool, text: String) -> void:
	print("PASS " if good else "FAIL ", text)
	_failed += int(not good)
