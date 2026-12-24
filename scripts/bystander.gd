extends "res://scripts/character.gd"
## A person with a simple mind. A brave one fights back when hit. A timid one gives up, runs and hides.
## Someone with a route walks it to and fro with short rests. Far from the player everyone sleeps, to save the phone's work.

enum Mood { CALM, ANGRY, FLEE, COWER, SURRENDER }

const RING := 2.3  ## metres an angry person keeps from the player between blows
const CALL := 12.0  ## metres in which other brave people come to help
const LOST := 20.0  ## a player this far away has escaped
const FALLS := 2  ## after so many falls a person gives up

var brave := false
var home := Vector3.ZERO
var home_yaw := 0.0
var player: CharacterBody3D
var habit := "idle"  ## what they do while calm
var route: Array[Vector3] = []
var _stop := 0  # the end of the route they walk to
var _rest := 0.0
var _stuck := 0.0
var mood := Mood.CALM
var _mood_left := 0.0
var _fear := Vector3.ZERO  # place to run from
var _pause := 0.0  # seconds before the next own blow
var _reply := false  # after a hit, wait on our feet and then step in
var _blows := 0  # blows left in this attack
var _heavy := false  # one slow strong blow instead of a combo
var _circle := 1.0  # which way round the player
var _guard := 0.0  # seconds the guard stays up
var _seen := false  # has already decided what to do about the player's present blow
var _notice := 0.0  # seconds until that decision takes effect
var _falls := 0
var alone := false  ## a practice partner: nobody comes to help


func _street_model() -> bool:
	return true


func _ready() -> void:
	might = 0.6  # a fight with one of them should last
	super()
	add_to_group("bystanders")
	home = position
	home_yaw = rotation.y
	rest_clip = habit
	_play_anim(habit)
	reactions.struck.connect(_on_struck)
	reactions.scared.connect(_on_scared)
	reactions.pace = 1.1


func reset() -> void:
	reactions.stop()
	reactions.grit = reactions.tough
	reactions.push = Vector3.ZERO
	_falls = 0
	velocity = Vector3.ZERO
	global_position = home
	rotation.y = home_yaw
	reset_physics_interpolation()
	_feel(Mood.CALM, 0.0)


## A loud noise at a place in the world, heard as far as reach.
func hear(from: Vector3, reach: float) -> void:
	if global_position.distance_to(from) < reach:
		reactions.scared.emit(from)


func _feel(new_mood: Mood, time: float) -> void:
	mood = new_mood
	_mood_left = time
	fleeing = mood == Mood.FLEE
	rest_clip = {Mood.COWER: "scared", Mood.SURRENDER: "hands_up", Mood.ANGRY: "fight_idle"}.get(mood, habit)
	reactions.guarding = false
	watching = Vector3.ZERO
	_guard = 0.0
	_blows = 0
	_reply = false


func _on_struck(from: Vector3) -> void:
	if reactions.rank == Reactions.Rank.DOWN:
		_falls += 1
	if brave and _falls >= FALLS and not alone:
		_fear = from
		_feel(Mood.SURRENDER, 5.0)
	elif brave:
		var fresh := mood != Mood.ANGRY
		if fresh:
			_feel(Mood.ANGRY, 9.0)
			if not alone:
				get_tree().call_group("bystanders", "help", global_position)
		_mood_left = 9.0
		_blows = 0
		_reply = true
		_pause = randf_range(0.05, 0.12)
	elif reactions.grit < reactions.tough * 0.5:
		_feel(Mood.SURRENDER, 3.0)
		_fear = from
	else:
		_on_scared(from)


## A brave person near a fight joins it.
func help(at: Vector3) -> void:
	if brave and not alone and visible and in_vehicle == null and mood == Mood.CALM and global_position.distance_to(at) < CALL:
		_feel(Mood.ANGRY, 9.0)
		_pause = randf_range(0.8, 1.6)


## Only one person attacks at a time. The others wait around the player.
func _my_turn() -> bool:
	for other in get_tree().get_nodes_in_group("bystanders"):
		if other == self or other._blows <= 0 or other.mood != Mood.ANGRY:
			continue
		if other.visible and other.in_vehicle == null and other.can_process() and other.is_physics_processing():
			return false
	return true


## Keeps a distance, circles, waits for the turn, steps in, strikes one to three times and steps back.
## Returns the speed vector to move with.
func _fight(delta: float) -> Vector3:
	var gap := player.global_position - global_position
	gap.y = 0.0
	var far := gap.length()
	var way := gap / maxf(far, 0.01)
	watching = way if far < 4.0 else Vector3.ZERO
	_answer(delta, far)
	var continuing := _blows > 0 and reactions.rank == Reactions.Rank.ACTION
	if reactions.guarding or (not continuing and not reactions.can_move()):
		return Vector3.ZERO
	var clear := false
	if (_blows > 0 or _reply or _pause <= 0.0) and far <= RING + 2.0:
		clear = absf(player.global_position.y - global_position.y) < 1.0 and reactions.clear_to(player)
	if not clear:
		_blows = 0  # leave the turn free while circling around a wall
	var near := far <= 1.45
	if continuing and clear and near:
		_strike()
	if not reactions.can_move():
		return Vector3.ZERO
	if clear and _blows == 0 and _pause <= 0.0 and far < RING + 1.0 and _my_turn():
		_heavy = randf() < 0.25 and not _reply  # a counter opens with a quick blow
		_blows = 1 if _heavy else randi_range(1, 4)
	if _blows > 0:
		if not near:
			return way * (2.4 if far < 4.0 else RUN_SPEED)
		_strike()
		return Vector3.ZERO
	if _reply and clear and far < RING + 1.0:
		return Vector3.ZERO if near else way * 2.4  # close the gap left by the hit
	if far > 4.0:
		return way * (RUN_SPEED if far < 8.0 else 5.4)
	var round_him := way.cross(Vector3.UP) * _circle
	return (round_him * 0.9 + way * clampf((far - RING) * 2.0, -1.6, 1.6)).limit_length(2.0)


func _strike() -> void:
	if reactions.attack(_heavy, _reply):
		_reply = false
		_heavy = false
		_blows -= 1
		if _blows == 0:
			_pause = randf_range(1.2, 2.2)
			_circle = -_circle if randf() < 0.4 else _circle


## Sees a blow of the player coming. Sometimes blocks it, sometimes hops back, sometimes is too slow.
func _answer(delta: float, far: float) -> void:
	_guard -= delta
	if _guard <= 0.0:
		reactions.guarding = false
	rest_clip = "block" if reactions.guarding else "fight_idle"
	if not player.reactions.winding_up():
		_seen = false
		return
	if not _seen and far < 2.6:
		_seen = true
		_notice = randf_range(0.04, 0.14)
	elif _notice > 0.0:
		_notice -= delta
		if _notice <= 0.0 and reactions.can_move() and not reactions.guarding:
			var luck := randf()
			if luck < 0.3:
				reactions.guarding = true
				_guard = 0.5
			elif luck < 0.45:
				reactions.dodge(global_position - player.global_position)


func _on_scared(from: Vector3) -> void:
	if not brave:
		_fear = from
		_feel(Mood.FLEE, 3.5)


## People further away than this are neither drawn nor moved.
func wake_near(at: Vector3, reach: float) -> void:
	var awake := global_position.distance_to(at) < reach
	if awake != visible:
		visible = awake
		process_mode = PROCESS_MODE_INHERIT if awake else PROCESS_MODE_DISABLED


## The place to walk to on a calm day, or here to stand still.
func _stroll(delta: float) -> Vector3:
	if route.is_empty():
		return home if global_position.distance_to(home) > 1.0 else global_position
	_rest -= delta
	if _rest > 0.0:
		return global_position
	var goal := route[_stop]
	_stuck = _stuck + delta if _walk.length() < 0.4 else 0.0
	if Vector2(goal.x - global_position.x, goal.z - global_position.z).length() < 0.6 or _stuck > 1.5:
		_stop = (_stop + 1) % route.size()
		_rest = randf_range(1.5, 5.0)
		_stuck = 0.0
	return goal


func _physics_process(delta: float) -> void:
	if in_vehicle != null:
		return
	_mood_left -= delta
	if not _reply or (reactions.can_move() and is_on_floor()):
		_pause -= delta
	var goal := global_position
	var speed := 0.0
	match mood:
		Mood.CALM:
			goal = _stroll(delta)
			speed = WALK_SPEED if goal != global_position else 0.0
		Mood.ANGRY:
			if global_position.distance_to(player.global_position) < 6.0:
				_mood_left = maxf(_mood_left, 4.0)
			if player.reactions.rank == Reactions.Rank.DOWN and reactions.can_move():
				reactions.emote(["laugh", "angry"].pick_random())
			if _mood_left <= 0.0 or global_position.distance_to(player.global_position) > LOST or player.in_vehicle != null or player.reactions.rank == Reactions.Rank.DOWN:
				_feel(Mood.CALM, 0.0)
			else:
				var going := _fight(delta)
				speed = going.length()
				goal = global_position + going
		Mood.FLEE:
			goal = global_position * 2.0 - _fear
			speed = RUN_SPEED
			if _mood_left <= 0.0:
				_feel(Mood.COWER, 2.5)
		Mood.COWER:
			if _mood_left <= 0.0:
				_feel(Mood.CALM, 0.0)
		Mood.SURRENDER:
			if _mood_left <= 0.0:
				_on_scared(_fear)
	var way := goal - global_position
	way.y = 0.0
	move(delta, way.normalized(), speed)
