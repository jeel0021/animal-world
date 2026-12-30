extends RefCounted
## Seat transforms come from the same placed props the island draws.

const Things := preload("res://scripts/things.gd")
const SEATS := ["Bench", "ViewBench", "DeckChair", "PlasticChair", "Stool", "WaitSeats"]
# The four backrests are on local -Z in the imported meshes (Blender +Y).
# The two backless seats use +Z as their approach side.
const FRONT := {"Bench": 1.0, "ViewBench": 1.0, "DeckChair": 1.0,
	"PlasticChair": 1.0, "Stool": 1.0, "WaitSeats": 1.0}
static var measured := {}
const CELL := 16.0
var cells := {}
var game: Node3D


func build(owner: Node3D, ground: Node3D) -> void:
	game = owner
	var plants: PackedFloat32Array = game.island._plants
	for i in int(game.island.data.things):
		var kind: String = game.island.data.sorts[int(plants[i * 6])]
		if kind in SEATS:
			var at := Vector3(plants[i * 6 + 1], plants[i * 6 + 2], plants[i * 6 + 3])
			_add(kind, Transform3D(game.island._plant_basis(i, kind, at), at))
	for group: Array in ground._cells.values():
		for item: Array in group:
			if item[0] in SEATS:
				_add(item[0], item[1])


func _add(kind: String, pose: Transform3D) -> void:
	var shape: Dictionary = measure(kind)
	var chairs: Array[float] = [0.0]
	if kind == "WaitSeats":
		chairs = [-shape.width * 0.25, shape.width * 0.25]
	for offset: float in chairs:
		var at: Vector3 = pose * (shape.centre + Vector3.RIGHT * offset)
		var front: Vector3 = (pose.basis * Vector3(0.0, 0.0, shape.front)).normalized()
		var standing: Vector3 = at + front * maxf(0.8, shape.depth * pose.basis.z.length() * 0.5 + 0.4)
		standing.y = pose.origin.y
		var key := Vector2i(floori(standing.x / CELL), floori(standing.z / CELL))
		if not cells.has(key):
			cells[key] = []
		cells[key].append({"kind": kind, "at": at, "front": front, "standing": standing})


static func measure(kind: String) -> Dictionary:
	if measured.has(kind):
		return measured[kind]
	var mesh: Mesh = Things.mesh(kind)
	var bounds: AABB = mesh.get_aabb()
	var scores := {}
	var centres := {}
	var widths := {}
	for surface in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for t in range(0, indices.size(), 3):
			var a: Vector3 = vertices[indices[t]]
			var b: Vector3 = vertices[indices[t + 1]]
			var c: Vector3 = vertices[indices[t + 2]]
			var normal: Vector3 = (b - a).cross(c - a)
			var y: float = (a.y + b.y + c.y) / 3.0
			if absf(normal.y) < normal.length() * 0.7 or y < bounds.position.y + bounds.size.y * 0.2 or y > bounds.position.y + minf(bounds.size.y * 0.72, 0.85):
				continue
			var band: int = roundi(y * 25.0)
			var area: float = normal.length() * 0.5
			scores[band] = float(scores.get(band, 0.0)) + area
			centres[band] = centres.get(band, Vector3.ZERO) + (a + b + c) * (area / 3.0)
			widths[band] = maxf(float(widths.get(band, 0.0)), maxf(a.x, maxf(b.x, c.x)) - minf(a.x, minf(b.x, c.x)))
	if scores.is_empty():
		measured[kind] = {"centre": bounds.get_center(), "front": 1.0, "width": bounds.size.x, "depth": bounds.size.z}
		return measured[kind]
	var best: int = scores.keys()[0]
	for band: int in scores:
		if scores[band] > scores[best]:
			best = band
	var centre: Vector3 = centres[best] / maxf(scores[best], 0.001)
	var back_z := 0.0
	var back_count := 0
	for surface in mesh.get_surface_count():
		var vertices: PackedVector3Array = mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
		for vertex: Vector3 in vertices:
			if vertex.y > centre.y + 0.18:
				back_z += vertex.z
				back_count += 1
	var front: float = FRONT[kind]
	measured[kind] = {"centre": centre, "front": front, "width": maxf(float(widths[best]), bounds.size.x), "depth": bounds.size.z}
	return measured[kind]


func near(player: CharacterBody3D) -> Dictionary:
	var at: Vector3 = player.global_position
	var key := Vector2i(floori(at.x / CELL), floori(at.z / CELL))
	var distance := 2.8
	var result := {}
	for x in range(-1, 2):
		for z in range(-1, 2):
			for seat: Dictionary in cells.get(key + Vector2i(x, z), []):
				var occupied := false
				for person: CharacterBody3D in game.people + game.bystanders + game.crowd.pool:
					if person.visible and person._current_anim == "sit_bench" and person.visual_root.global_position.distance_to(seat.at) < 0.75:
						occupied = true
						break
				if occupied:
					continue
				var gap: float = at.distance_to(seat.standing)
				if gap < distance and absf(at.y - seat.standing.y) < 1.2:
					distance = gap
					result = seat
	return result


func toggle() -> void:
	if game.player.seated:
		game.player.stand_up()
		return
	if game.active_vehicle != null or game.looking or game.player.swim.active or game.player.flight.active:
		return
	var seat := near(game.player)
	if not seat.is_empty():
		game.player.sit_at(seat)
