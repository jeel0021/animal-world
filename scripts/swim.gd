extends RefCounted
## Swimming at the surface of the sea, the lake and the rivers. The body stays upright in its capsule with the feet
## under it, and the clips lay the model down. In shallow water it wades, and walks out where the ground comes up.

const Island := preload("res://world/island.gd")
const CHEST := 0.34  ## the swim clips have the surface this far above the hips
const EASY := 2.0  ## m/s
const FAST := 3.8
const LEAP := 5.5
const START := 11.0  ## a bird beats itself out of the water at this speed
const GRAVITY := 18.0

var body: CharacterBody3D
var active := false
var wade := 0.0  ## 0 on land to 1 where the feet leave the ground
var _deep := 1.25  # how far the feet hang under the surface
var _stroke := 0.0


func bind_body(actor: CharacterBody3D) -> void:
	body = actor
	active = false
	var skeleton := body.char_instance.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	_deep = skeleton.get_bone_global_rest(skeleton.find_bone("Hips")).origin.y + CHEST


func start() -> void:
	body.climb.cancel()
	body.special.stop()
	body.reactions.stop()
	body.reactions.guarding = false
	body.gait = ""
	body.upper.stop()
	body.visual_root.rotation.z = 0.0
	body._walk = body.velocity.slide(Vector3.UP).limit_length(FAST)
	body.sound("splash", clampf(12.0 + body.velocity.y * 1.5, 0.0, 12.0))
	active = true
	_stroke = 0.4


func leave() -> void:
	active = false
	body.anim_player.speed_scale = 1.0


## Out of the water by the arms where there is an edge, else a leap.
func jump() -> void:
	var way: Vector3 = body._stick_way()
	leave()
	if not body.climb.start(way if way != Vector3.ZERO else -body.global_basis.z, 0.0, true):
		body.spring(LEAP, "jump_start")
	body.sound("splash", 6.0)


## True while the body swims.
func step(delta: float) -> bool:
	var at := body.global_position
	var level := Island.water(at)
	wade = clampf((level - at.y) / _deep, 0.0, 1.0)
	if not active:
		if wade < 1.0 or body.velocity.y > 0.5:
			return false
		start()
	if level == -INF or (body.is_on_floor() and wade < 0.92):
		leave()
		body._was_on_floor = true
		return false
	body.reactions.step(delta)
	var way: Vector3 = body._stick_way() if body.reactions.can_move() else Vector3.ZERO
	var speed: float = (FAST if body.sprint_held else EASY) * float(body.gifts.get("swim", 1.0))
	body._walk = body._walk.move_toward(way * speed, delta * 4.5)
	if way != Vector3.ZERO:
		body.rotation.y += angle_difference(body.rotation.y, atan2(-way.x, -way.z)) * minf(1.0, delta * 4.0)
	# Water carries the body like a soft spring. Above it the body falls.
	var sunk := level - _deep - at.y
	var lift := sunk * 16.0 - body.velocity.y * 6.0 if sunk > -0.25 else -GRAVITY
	body.velocity = Vector3(body._walk.x, body.velocity.y + lift * delta, body._walk.z) + body.reactions.shove()
	body.move_and_slide()
	body._walk = body.velocity.slide(Vector3.UP) - body.reactions.shove()
	body._was_on_floor = body.is_on_floor()
	body.set_meta("ground", Plane(Vector3.UP, Vector3(at.x, Island.height(at.x, at.z), at.z)))
	_stay_on_map()
	if way != Vector3.ZERO and body.is_on_wall() and body.climb.start(way, 0.0, true):
		leave()
		return true
	if body.reactions.rank == body.Reactions.Rank.FREE:
		_pose(delta)
	return true


func _pose(delta: float) -> void:
	var speed: float = body._walk.length()
	var moving := speed > 0.6
	var fast := speed > EASY * float(body.gifts.get("swim", 1.0)) * 1.2
	body._play_anim("swim_idle" if not moving else "swim_fast" if fast else "swim", 0.35)
	body.anim_player.speed_scale = 1.0 if not moving else clampf(speed / (FAST if fast else EASY), 0.75, 1.3)
	_stroke -= delta * body.anim_player.speed_scale
	if _stroke <= 0.0:
		_stroke = 1.6 if not moving else 14.0 / 24.0 if fast else 44.0 / 24.0  # when an arm goes in
		body.sound("step_wet", 2.0 if moving else 9.0)


func _stay_on_map() -> void:
	var low := Island.origin + Vector2(40.0, 40.0)
	var high := Island.origin + Vector2(Island.wide - 1, Island.deep - 1) * Island.step - Vector2(40.0, 40.0)
	body.global_position.x = clampf(body.global_position.x, low.x, high.x)
	body.global_position.z = clampf(body.global_position.z, low.y, high.y)
