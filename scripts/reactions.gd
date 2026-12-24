extends Node
## Everything a body does besides moving: attacks, dodges, flinches, falls and emotes.
## Only this script plays those clips. A higher rank interrupts a lower one.

signal landed_blow(at: Vector3)
signal struck(from: Vector3)  ## a blow landed on this body
signal scared(from: Vector3)  ## something frightening happened at this place
signal jolt(power: float)  ## this body gave or took a blow, for the camera

enum Rank { FREE, EMOTE, ACTION, HIT, DOWN }

const REST := 4.0  ## seconds without a blow before grit comes back
const BRAKE := 14.0  ## m/s² that ends a push
const REACH := 1.55
const FPS := 24.0
## hit and open are clip frames: when the blow lands, and when the next one may start.
const COMBO := [
	{"clip": "punch", "hit": 9.0, "open": 14.0, "power": 1.0},
	{"clip": "punch_2", "hit": 9.0, "open": 14.0, "power": 1.0},
	{"clip": "hook", "hit": 9.0, "open": 15.0, "power": 1.0},
]
const FINISH_HIT := {"kick": 9, "headbutt": 10, "claw_left": 8, "claw_right": 8,
	"back_kick": 10, "tail_sweep": 12, "wing_slap": 9, "spin_kick": 12}
const HEAVY := {"clip": "heavy", "hit": 16.0, "open": 26.0, "power": 2.5}  ## slow enough to see it coming
const WISH := 0.25  ## seconds a press waits when it comes a little too early
const PARRY := 0.22  ## a guard raised this shortly before a blow throws the attacker off balance

var body: CharacterBody3D
var rank := Rank.FREE
var tough := 5.0  ## how much a body takes before it falls
var strength := 1.0
var grit := 5.0
var push := Vector3.ZERO  ## speed added to the body by blows, lunges and dodges
var guarding := false:
	set(on):
		if on and not guarding:
			_raised = 0.0
		guarding = on
var quick := false  ## the player: blows start halfway into the wind-up, and moving ends a blow that has landed
var pace := 1.0  ## speed of the blows
var aim := Vector3.ZERO  ## where the next blow should go, or zero for straight ahead

var _raised := 0.0  # seconds since the guard went up
var _wish := Callable()
var _wish_left := 0.0
var _still := 0.0  # seconds both bodies stand still after a blow, so it feels heavy
var _speed := 1.0
var _left := 0.0  # seconds until the clip now playing is over
var _next := ""  # clip that follows, used to get up after a fall
var _calm := 0.0
var _safe := 0.0  # seconds during which nothing can hit, while dodging
var _alternate := false
var _combo := 0
var _blow := {}  # the one on its way
var _combo_left := 0.0
var _hit_in := -1.0
var _open_in := 0.0


## Does it now, or in a moment when the body is still busy. what returns false when it cannot be done yet.
func ask(what: Callable) -> void:
	if not what.call():
		_wish = what
		_wish_left = WISH


## Whether the body obeys the stick again.
func can_move() -> bool:
	return rank < Rank.ACTION or (quick and rank < Rank.DOWN and _open_in <= 0.0 and _hit_in < 0.0)


## Whether a blow is on its way and has not landed yet.
func winding_up() -> bool:
	return rank == Rank.ACTION and _hit_in > 0.0


func step(delta: float) -> void:
	if _still > 0.0:
		_still -= delta
		if _still <= 0.0:
			body.anim_player.speed_scale = _speed
		return
	_raised += delta
	if _wish_left > 0.0:
		_wish_left -= delta
		if _wish.call():
			_wish_left = 0.0
	push = push.move_toward(Vector3.ZERO, BRAKE * delta)
	_safe -= delta
	_combo_left -= delta
	_calm -= delta
	if _calm <= 0.0:
		grit = minf(tough, grit + delta)
	if rank == Rank.FREE:
		return
	_left -= delta
	_open_in -= delta
	if _hit_in >= 0.0:
		_hit_in -= delta
		if _hit_in < 0.0:
			_land_blow()
			if _still > 0.0:
				return
	if _left <= 0.0:
		if _next.is_empty():
			stop()
		else:
			var clip := _next
			_next = ""
			_start(clip, Rank.DOWN, 1.15, 0.2)
			grit = tough


func stop() -> void:
	rank = Rank.FREE
	_open_in = 0.0
	_hit_in = -1.0
	_next = ""


func emote(clip: String) -> void:
	if rank > Rank.EMOTE:
		return
	if body.is_walking():
		body.upper.play(body.anim_player.get_animation(clip))
	else:
		_start(clip, Rank.EMOTE, 1.0, 0.1)


func attack(heavy := false, restart_combo := false) -> bool:
	if not (can_move() or (rank == Rank.ACTION and _open_in <= 0.0)) or not body.is_on_floor():
		return false
	if restart_combo or _combo_left <= 0.0:
		_combo = 0
	_swing(heavy)
	return true


## Gets out of the way, even out of the middle of an own blow.
func dodge(way: Vector3) -> bool:
	if not (can_move() or rank == Rank.ACTION) or not body.is_on_floor() or _safe > 0.0:
		return false
	stop()
	_start("dodge", Rank.ACTION, 1.35)
	_open_in = 0.26
	_safe = 0.4
	push = way.normalized() * 7.5
	return true


## A blow from a place in the world. Returns false when it missed because the body dodged or is already down.
func hit(from: Vector3, power: float) -> bool:
	if rank == Rank.DOWN or _safe > 0.0:
		return false
	_wish_left = 0.0
	var way := _away(from)
	_calm = REST
	push = way * (1.6 + power * 1.4)
	var side := _side(-way)
	if guarding and side == "front":
		grit = maxf(0.5, grit - power * 0.2)
		push *= 0.6
		body.upper.play(body.anim_player.get_animation("block_hit"))
	else:
		grit -= power
		if grit <= 0.0:
			knock_down(way, 1.0)
		elif body.is_walking():
			body.upper.play(body.anim_player.get_animation("hit_" + side))
		else:
			stop()
			_start("hit_heavy" if power >= 2.0 and side == "front" else "hit_" + side, Rank.HIT, 1.1)
			_open_in = 0.28 if power < 2.0 else 0.45
	jolt.emit(power)
	hold(power)
	struck.emit(from)
	return true


## Hands and feet belong to the climb for this long. Nothing hits a climbing body.
func climb(clip: String, time: float) -> void:
	stop()
	push = Vector3.ZERO
	_start(clip, Rank.ACTION, body.anim_player.get_animation(clip).length / time, 0.06 if clip == "vault" else 0.0)
	_open_in = time
	_safe = time


## A move of its own animal, see special.gd. free is the seconds until something else may follow.
func act(clip: String, speed: float, free: float, from := 0.0) -> void:
	stop()
	_start(clip, Rank.ACTION, speed, 0.06, 0.0, from / FPS)
	_open_in = free


## Comes down hard but keeps running.
func roll(way: Vector3) -> void:
	stop()
	_start("land_roll", Rank.ACTION, 1.3)
	_open_in = 0.45
	_safe = 0.45
	push = way * 7.0


## Speed that blows, lunges and dodges add now.
func shove() -> Vector3:
	return Vector3.ZERO if _still > 0.0 else push


## A blow met a guard that had just gone up.
func parried(by: Vector3) -> void:
	stop()
	push = _away(by) * 3.0
	_combo_left = 0.0
	_start("stumble", Rank.HIT, 0.9)
	_open_in = 0.7


## The short stop of a blow that lands.
func hold(power: float) -> void:
	_still = 0.03 + 0.025 * power
	body.anim_player.speed_scale = 0.0


func fresh_guard() -> bool:
	return quick and guarding and _raised < PARRY


## Run into by a vehicle, or a landing that was too hard.
func crash(way: Vector3, speed: float) -> void:
	if rank == Rank.DOWN:
		return
	if speed > 3.5:
		knock_down(way, clampf(speed * 0.5, 1.0, 8.0))
	elif rank < Rank.HIT:
		stop()
		push = way * maxf(speed, 1.5)
		_start("stumble", Rank.HIT, 1.1)
		_open_in = 0.4
	struck.emit(body.global_position - way)


## Falls away from the blow: onto the back when it came from ahead, onto the front when it came from behind.
func knock_down(way: Vector3, force: float) -> void:
	stop()
	var backwards := (-body.global_basis.z).dot(way) < 0.0
	var facing := -way if backwards else way
	body.rotation.y = atan2(-facing.x, -facing.z)
	body.reset_physics_interpolation()
	push = way * (2.0 + force)
	_start("fall_back" if backwards else "fall_front", Rank.DOWN, 1.15, 0.05, 0.8)
	_next = "get_up" if backwards else "get_up_front"


## from is the second of the clip to begin with, rest the seconds its last picture stays.
func _start(clip: String, new_rank: Rank, speed: float, blend := 0.06, rest := 0.0, from := 0.0) -> void:
	rank = new_rank
	_speed = speed
	_still = 0.0
	body.upper.stop()
	_left = (body.anim_player.get_animation(clip).length - from) / speed + rest
	body.play_once(clip, blend, speed, from)


func _swing(heavy: bool) -> void:
	var blow: Dictionary
	if heavy:
		blow = HEAVY
		_combo = 0
	elif _combo < COMBO.size():
		blow = COMBO[_combo]
		_combo += 1
	else:
		var gifts: Dictionary = body.gifts
		var clip: String = gifts.get("alternate", gifts.finisher) if _alternate else gifts.finisher
		var contact: float = FINISH_HIT[clip]
		blow = {"clip": clip, "hit": contact, "open": contact + 7.0, "power": 2.0}
		_alternate = not _alternate
		_combo = 0
	_blow = blow
	var from := 3.0 if quick else 0.0
	_start(blow.clip, Rank.ACTION, pace, 0.06, 0.0, from / FPS)
	_combo_left = _left + 0.35
	_hit_in = (blow.hit - from) / FPS / pace
	_open_in = (blow.open - from) / FPS / pace
	# Help a thumb on a phone: turn to whoever is close, first where the stick points, and step up to them.
	if aim != Vector3.ZERO:
		body.rotation.y = atan2(-aim.x, -aim.z)
	var near := _targets(3.0, 0.2)
	if near.is_empty():
		near = _targets(1.6, -1.0)
	if not near.is_empty():
		var way := -_away(near[0].global_position)
		body.rotation.y = atan2(-way.x, -way.z)
		var gap := body.global_position.distance_to(near[0].global_position) - 1.1
		push = way * sqrt(2.0 * BRAKE * clampf(gap, 0.0, 1.8))
	body.sound("swing")


## Talons reach the head below the feet. Resolve guard, hit and feedback
## exactly as for the kick at the end of a combo.
func swoop() -> bool:
	var targets := _targets(2.3, 0.0, 2.1)
	if targets.is_empty():
		return false
	_strike(targets, 2.0 * strength)
	return true


func _land_blow() -> void:
	_strike(_targets(REACH, 0.4), _blow.power * strength)


func _strike(targets: Array, power: float) -> void:
	for other in targets:
		if other.reactions.fresh_guard() and other.reactions._side(_away(other.global_position)) == "front":
			landed_blow.emit(other.global_position)
			body.sound("block")
			other.reactions.jolt.emit(1.0)
			other.upper.play(other.anim_player.get_animation("parry"))
			parried(other.global_position)
			return
		if other.reactions.hit(body.global_position, power):
			landed_blow.emit(other.global_position)
			other.sound("block" if other.reactions.guarding else "heavy" if power >= 2.0 else "punch")
			jolt.emit(power)
			hold(power)


## Check the midline between bodies against solid scenery.
func clear_to(other: CharacterBody3D) -> bool:
	var from := body.global_position + Vector3.UP
	var to := other.global_position + Vector3.UP
	var ray := PhysicsRayQueryParameters3D.create(from, to, 1)
	ray.hit_from_inside = true
	return body.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


## Bodies on foot within reach, nearest first. facing is the smallest cosine between forward and the target.
func _targets(reach: float, facing: float, height := 1.0) -> Array:
	var found := []
	for other: CharacterBody3D in get_tree().get_nodes_in_group("characters"):
		if other == body or other.in_vehicle != null or other.reactions.rank == Rank.DOWN:
			continue
		var gap := other.global_position - body.global_position
		if gap.length() < reach and absf(gap.y) < height and (-body.global_basis.z).dot(gap.normalized()) >= facing:
			if clear_to(other):
				found.append(other)
	found.sort_custom(func(a, b): return body.global_position.distance_squared_to(a.global_position) < body.global_position.distance_squared_to(b.global_position))
	return found


func _away(from: Vector3) -> Vector3:
	var way := body.global_position - from
	way.y = 0.0
	return way.normalized() if way.length_squared() > 0.0001 else body.global_basis.z


func _side(towards: Vector3) -> String:
	var local := towards * body.global_basis
	if absf(local.x) > absf(local.z):
		return "left" if local.x < 0.0 else "right"
	return "front" if local.z < 0.0 else "back"
