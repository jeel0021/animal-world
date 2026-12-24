extends OccluderInstance3D
## Hides what the player cannot see. One simple shape of all hills and buildings, never drawn itself. The engine
## looks from the camera at this shape and skips everything that stands completely behind it.
## The shape is always smaller than the real thing, so nothing that can be seen ever disappears.
## scripts/world/island.py writes the land (cover.bin), scripts/world/cover.py the boxes of the buildings (cover.json).

const Island := preload("res://world/island.gd")
const GAP := 5  ## ground squares between two points of the hidden land, as in island.py

static var _boxes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Island.PATH + "cover.json"))


## houses: five numbers each, as in things.bin. kinds: the names of the first number.
func build(houses: PackedFloat32Array, kinds: Array, sizes := {}) -> void:
	# Only the masonry below the eaves can hide another building.
	for kind: String in sizes:
		if kind.begins_with("terrace_"):
			var half := float(sizes[kind][0]) * .5
			_boxes[kind] = [-half + .3, half - .3, 3.0, .3 - sizes[kind][1], -.3]
	var points := PackedVector3Array()
	var index := PackedInt32Array()
	_land(points, index)
	for i in range(0, houses.size() - 4, 5):
		var kind: String = kinds[int(houses[i])]
		var spot := Vector3(houses[i + 1], houses[i + 2], houses[i + 3])
		if kind.begins_with("terrace_"):
			spot.y -= 3.0
		_box(points, index, kind, Transform3D(Basis(Vector3.UP, houses[i + 4]), spot))
	_finish(points, index)


## The same for a few buildings placed by hand. spots: name and place of each.
func build_few(spots: Array) -> void:
	var points := PackedVector3Array()
	var index := PackedInt32Array()
	for spot: Array in spots:
		_box(points, index, spot[0], spot[1])
	_finish(points, index)


func _finish(points: PackedVector3Array, index: PackedInt32Array) -> void:
	var shape := ArrayOccluder3D.new()
	shape.set_arrays(points, index)
	occluder = shape


## Four walls and a lid. An open shed has no box.
func _box(points: PackedVector3Array, index: PackedInt32Array, kind: String, spot: Transform3D) -> void:
	if not _boxes.has(kind):
		return
	var size: Array = _boxes[kind]  # left, right, height, back, front
	var o := points.size()
	for y: float in [0.0, size[2]]:
		for corner: Array in [[size[0], size[4]], [size[1], size[4]], [size[1], size[3]], [size[0], size[3]]]:
			points.append(spot * Vector3(corner[0], y, corner[1]))
	for k in 4:
		var n := (k + 1) % 4
		index.append_array([o + k, o + n, o + k + 4, o + n, o + n + 4, o + k + 4])
	index.append_array([o + 4, o + 5, o + 6, o + 4, o + 6, o + 7])


func _land(points: PackedVector3Array, index: PackedInt32Array) -> void:
	var low := FileAccess.get_file_as_bytes(Island.PATH + "cover.bin").to_float32_array()
	var wide := (Island.wide - 1) / GAP + 1
	for i in low.size():
		points.append(Vector3(Island.origin.x + i % wide * GAP * Island.step, low[i], Island.origin.y + i / wide * GAP * Island.step))
	for j in low.size() / wide - 1:
		for i in wide - 1:
			var a := j * wide + i
			if maxf(maxf(low[a], low[a + 1]), maxf(low[a + wide], low[a + wide + 1])) > Island.sea:
				index.append_array([a, a + 1, a + wide, a + 1, a + wide + 1, a + wide])
