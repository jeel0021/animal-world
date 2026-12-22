extends Node3D
## Smooth third-person orbit camera with vehicle & on-foot presets.

var target: Node3D
var camera: Camera3D
var yaw := 0.0
var pitch := -0.26
var distance := 4.8
var height_offset := 1.45
var auto_align := true
var _dragging := false
var _last_pointer := Vector2.ZERO
var _orbit_touch_id := -1


func _ready() -> void:
	camera = Camera3D.new()
	camera.fov = 66.0
	camera.near = 0.2
	camera.far = 260.0
	add_child(camera)
	camera.make_current()


func set_target(node: Node3D, dist: float = 4.8, h_off: float = 1.45, align: bool = true) -> void:
	target = node
	distance = dist
	height_offset = h_off
	auto_align = align


func reset_behind_target() -> void:
	if target != null:
		yaw = target.global_rotation.y
	pitch = -0.24


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_RIGHT or mb.button_index == MOUSE_BUTTON_MIDDLE:
			_dragging = mb.pressed
			_last_pointer = mb.position
	elif event is InputEventMouseMotion and _dragging:
		var mm := event as InputEventMouseMotion
		yaw -= mm.relative.x * 0.006
		pitch = clampf(pitch - mm.relative.y * 0.005, -0.78, 0.22)
	elif event is InputEventScreenTouch:
		var st := event as InputEventScreenTouch
		var vp_w := get_viewport().get_visible_rect().size.x
		if st.pressed and st.position.x > vp_w * 0.35 and _orbit_touch_id == -1:
			_orbit_touch_id = st.index
			_last_pointer = st.position
		elif not st.pressed and st.index == _orbit_touch_id:
			_orbit_touch_id = -1
	elif event is InputEventScreenDrag:
		var sd := event as InputEventScreenDrag
		if sd.index == _orbit_touch_id:
			yaw -= sd.relative.x * 0.0065
			pitch = clampf(pitch - sd.relative.y * 0.005, -0.78, 0.22)


func _physics_process(delta: float) -> void:
	if target == null:
		return
	if auto_align and not _dragging and _orbit_touch_id == -1:
		yaw = lerp_angle(yaw, target.global_rotation.y, minf(1.0, delta * 3.0))

	var focus := target.global_position + Vector3(0.0, height_offset, 0.0)
	var offset := Vector3(
		sin(yaw) * cos(pitch) * distance,
		-sin(pitch) * distance,
		cos(yaw) * cos(pitch) * distance
	)
	var desired := focus + offset
	desired.y = maxf(desired.y, 0.65)
	global_position = global_position.lerp(desired, minf(1.0, delta * 10.0))
	look_at(focus, Vector3.UP)
