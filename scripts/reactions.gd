extends Node
## Everything a body does besides moving: attacks, dodges, flinches, falls and emotes.
## Only this script plays those clips. A higher rank interrupts a lower one.

signal struck(from: Vector3)  ## a blow landed on this body
signal scared(from: Vector3)  ## something frightening happened at this place

enum Rank { FREE, EMOTE, ACTION, HIT, DOWN }

const GRIT := 5.0  ## how much a body takes before it falls
const REST := 4.0  ## seconds without a blow before grit comes back
const BRAKE := 14.0  ## m/s² that ends a push
const REACH := 1.55
const FPS := 24.0
## hit and open are clip frames: when the blow lands, and when the next one may start.
const COMBO := [
	{"clip": "punch", "hit": 9.0, "open": 14.0, "power": 1.0, "speed": 1.35},
	{"clip": "punch_2", "hit": 9.0, "open": 14.0, "power": 1.0, "speed": 1.35},
	{"clip": "kick", "hit": 9.0, "open": 22.0, "power": 2.0, "speed": 1.25},
]

var body: CharacterBody3D
var rank := Rank.FREE
var grit := GRIT
var push := Vector3.ZERO  ## speed added to the body by blows, lunges and dodges
var guarding := false

var _left := 0.0  # seconds until the clip now playing is over
var _next := ""  # clip that follows, used to get up after a fall
var _calm := 0.0
var _safe := 0.0  # seconds during which nothing can hit, while dodging
var _combo := 0
var _combo_left := 0.0
var _hit_in := -1.0
var _open_in := 0.0
var _queued := false


func step(delta: float) -> void:
	push = push.move_toward(Vector3.ZERO, BRAKE * delta)
	_safe -= delta
	_combo_left -= delta
	_calm -= delta
	if _calm <= 0.0:
		grit = minf(GRIT, grit + delta)
	if rank == Rank.FREE:
		return
	_left -= delta
	_open_in -= delta
	if _hit_in >= 0.0:
		_hit_in -= delta
		if _hit_in < 0.0:
			_land_blow()
	if _queued and _open_in <= 0.0:
		_swing()
	elif _left <= 0.0:
		if _next.is_empty():
			stop()
		else:
			var clip := _next
			_next = ""
			_start(clip, Rank.DOWN, 1.15, 0.2)
			grit = GRIT


func stop() -> void:
	rank = Rank.FREE
	_queued = false
	_hit_in = -1.0
	_next = ""


func emote(clip: String) -> void:
	if rank > Rank.EMOTE:
		return
	if body.is_walking():
		body.upper.play(body.anim_player.get_animation(clip))
	else:
		_start(clip, Rank.EMOTE, 1.0, 0.1)


func attack() -> void:
	if rank > Rank.ACTION or not body.is_on_floor():
		return
	if rank == Rank.ACTION:
		_queued = _open_in > 0.0
		return
	if _combo_left <= 0.0:
		_combo = 0
	_swing()


func dodge(way: Vector3) -> void:
	if rank > Rank.ACTION or not body.is_on_floor() or _safe > 0.0:
		return
	stop()
	_start("dodge", Rank.ACTION, 1.1)
	_open_in = 0.0
	_safe = 0.45
	push = way.normalized() * 7.0


## A blow from a place in the world. Returns false when it missed because the body dodged or is already down.
func hit(from: Vector3, power: float) -> bool:
	if rank == Rank.DOWN or _safe > 0.0:
		return false
	var way := _away(from)
	_calm = REST
	push = way * (2.2 + power)
	var side := _side(-way)
	if guarding and side == "front":
		grit = maxf(0.5, grit - power * 0.2)
		push *= 0.6
	else:
		grit -= power
		if grit <= 0.0:
			knock_down(way, 1.0)
		elif body.is_walking():
			body.upper.play(body.anim_player.get_animation("hit_" + side))
		else:
			stop()
			_start("hit_" + side, Rank.HIT, 1.1)
	struck.emit(from)
	return true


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


func _start(clip: String, new_rank: Rank, speed: float, blend := 0.06, hold := 0.0) -> void:
	rank = new_rank
	body.upper.stop()
	_left = body.anim_player.get_animation(clip).length / speed + hold
	body.play_once(clip, blend, speed)


func _swing() -> void:
	var blow: Dictionary = COMBO[_combo]
	_combo = (_combo + 1) % COMBO.size()
	_queued = false
	_start(blow.clip, Rank.ACTION, blow.speed)
	_combo_left = _left + 0.35
	_hit_in = blow.hit / FPS / blow.speed
	_open_in = blow.open / FPS / blow.speed
	# Help a thumb on a phone: turn to whoever is close and step up to them.
	var near := _targets(2.6, 0.2)
	if near.is_empty():
		near = _targets(1.6, -1.0)
	if not near.is_empty():
		var way := -_away(near[0].global_position)
		body.rotation.y = atan2(-way.x, -way.z)
		var gap := body.global_position.distance_to(near[0].global_position) - 0.95
		push = way * sqrt(2.0 * BRAKE * clampf(gap, 0.0, 1.4))
	body.sound("swing", -12.0)


func _land_blow() -> void:
	var power: float = COMBO[posmod(_combo - 1, COMBO.size())].power
	for other in _targets(REACH, 0.4):
		if other.reactions.hit(body.global_position, power):
			body.sound("block" if other.reactions.guarding else "punch", -4.0)


## Bodies on foot within reach, nearest first. facing is the smallest cosine between forward and the target.
func _targets(reach: float, facing: float) -> Array:
	var found := []
	for other: CharacterBody3D in get_tree().get_nodes_in_group("characters"):
		if other == body or other.in_vehicle != null or other.reactions.rank == Rank.DOWN:
			continue
		var gap := other.global_position - body.global_position
		if gap.length() < reach and absf(gap.y) < 1.0 and (-body.global_basis.z).dot(gap.normalized()) >= facing:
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
