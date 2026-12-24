extends StaticBody3D
## One overhead collider per streamed tile. Only open flight checks this
## layer, so the canopy cannot obstruct traffic or catch a climbing hand.

const LAYER := 16
var _crowns := {}


func _init() -> void:
	collision_layer = LAYER
	collision_mask = 0


func wires(lines: PackedVector3Array) -> void:
	for i in range(0, lines.size(), 2):
		var span := lines[i + 1] - lines[i]
		var wire := BoxShape3D.new()
		wire.size = Vector3(0.09, 0.09, span.length() + 0.04)
		_add(wire, Transform3D(Basis.looking_at(span), lines[i] + span * 0.5))


func crown(kind: String, bounds: AABB, place: Transform3D) -> void:
	var scale := snappedf(place.basis.x.length(), 0.1)
	var key := [kind, scale]
	if not _crowns.has(key):
		var box := BoxShape3D.new()
		box.size = bounds.size * Vector3(0.84, 0.58, 0.84) * scale
		_crowns[key] = box
	var centre := bounds.get_center() + Vector3.UP * bounds.size.y * 0.21
	_add(_crowns[key], Transform3D(place.basis.orthonormalized(), place * centre))


func _add(shape: Shape3D, pose: Transform3D) -> void:
	var id := create_shape_owner(self)
	shape_owner_set_transform(id, pose)
	shape_owner_add_shape(id, shape)
