extends RefCounted
## The special move of the player's animal. Which animal has which move stands in scripts/abilities.gd.

const REST := {"Roar": 3.0, "Pounce": 4.0, "Slam": 6.0, "Charge": 6.0, "Leap": 2.5, "Fly": 0.0}
const WISH := 0.4
const CHARGE := 10.0

var body: CharacterBody3D
var charge_left := 0.0
var _rest := 0.0
var _wish := 0.0  # seconds a press stays wanted, like a blow in reactions.gd
var _blast_in := -1.0  # until the blow of a slam
var _pounce := false  # the blow comes with the landing
var _air := 0.0
var _hit: Array[int] = []


## 1 when the move can be used, less while it comes back. For a flier the strength left in the wings.
func ready() -> float:
	return body.flight.strength if body.gifts.move == "Fly" else 1.0 - clampf(_rest / REST[body.gifts.move], 0.0, 1.0)


func stop() -> void:
	body.flight.stop()
	charge_left = 0.0
	_blast_in = -1.0
	_wish = 0.0
	_pounce = false
	body.gait = ""


## A new animal starts fresh.
func rested() -> void:
	_rest = 0.0
	body.flight.strength = 1.0


func use() -> void:
	var move: String = body.gifts.move
	if body.climb.active() or _rest > 0.0:
		return
	if move == "Fly":
		body.flight.toggle()
		return
	if not body.reactions.can_move() or not body.is_on_floor():
		if _wish <= 0.0:
			_wish = WISH
		return
	_wish = 0.0
	_rest = REST[move]
	match move:
		"Roar":
			body.roar()
		"Leap":
			body.spring(11.0, "leap_high")
			body.reactions.act("leap_high", 1.0, 0.0, 5.0)
		"Pounce":
			var way: Vector3 = _way()
			var far := 4.5
			var near: Array = body.reactions._targets(7.0, 0.3)
			if not near.is_empty():
				way = (near[0].global_position - body.global_position).slide(Vector3.UP)
				far = clampf(way.length() - 0.8, 1.0, 6.2)
				way = way.normalized()
			body.rotation.y = atan2(-way.x, -way.z)
			body.spring(4.6, "pounce")
			body.reactions.act("pounce", 1.0, 0.7, 4.0)
			body.reactions.push = way * (far / 0.51 + body.reactions.BRAKE * 0.25)
			_pounce = true
			_air = 0.0
		"Slam":
			body.reactions.act("slam", 1.5, 0.75)
			_blast_in = 16.0 / 24.0 / 1.5
		"Charge":
			charge_left = 0.9
			body.gait = "charge"
			_hit.clear()
			body.sound("jump", -4.0)


## Runs before the body moves. Returns the way to run while a charge lasts, else zero.
func step(delta: float) -> Vector3:
	_rest -= delta
	if _wish > 0.0:
		_wish -= delta
		if _wish > 0.0:
			use()
	if body.is_on_floor() and body.velocity.y <= 0.0:
		_air += delta
		if _pounce and _air > 0.1:
			_pounce = false
			_blast(1.9, 2.0)
	if _blast_in >= 0.0:
		_blast_in -= delta
		if _blast_in < 0.0:
			_blast(3.5, 2.5)
	if charge_left <= 0.0:
		if body.gait == "charge":
			body.gait = ""
		return Vector3.ZERO
	charge_left -= delta
	if not body.reactions.can_move() or (body.is_on_wall() and charge_left < 0.7):
		charge_left = 0.0
	for other: CharacterBody3D in body.reactions._targets(1.5, 0.2):
		var id := other.get_instance_id()
		if id not in _hit:
			_hit.append(id)
			other.reactions.knock_down(-body.global_basis.z, 3.0 * body.gifts.power)
			other.reactions.struck.emit(body.global_position)
			body.reactions.jolt.emit(2.5)
			body.sound("punch", -2.0)
	return -body.global_basis.z


func _way() -> Vector3:
	return body.reactions.aim if body.reactions.aim != Vector3.ZERO else -body.global_basis.z


## A blow to everybody around.
func _blast(reach: float, power: float) -> void:
	body.sound("land", -2.0)
	body.reactions.jolt.emit(power)
	for other in body.reactions._targets(reach, -1.0):
		other.reactions.hit(body.global_position, power * body.gifts.power)
