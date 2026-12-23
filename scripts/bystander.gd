extends "res://scripts/character.gd"
## A person with a simple mind. A brave one fights back when hit. A timid one gives up, runs and hides.
## Someone with a route walks it to and fro with short rests. Far from the player everyone sleeps, to save the phone's work.

enum Mood { CALM, ANGRY, FLEE, COWER, SURRENDER }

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


func _ready() -> void:
	super()
	add_to_group("bystanders")
	home = position
	home_yaw = rotation.y
	rest_clip = habit
	_play_anim(habit)
	reactions.struck.connect(_on_struck)
	reactions.scared.connect(_on_scared)


func reset() -> void:
	reactions.stop()
	reactions.grit = Reactions.GRIT
	reactions.push = Vector3.ZERO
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
	rest_clip = {Mood.COWER: "scared", Mood.SURRENDER: "hands_up"}.get(mood, habit)


func _on_struck(from: Vector3) -> void:
	if brave:
		_feel(Mood.ANGRY, 9.0)
		_pause = maxf(_pause, 1.2)  # a steady combo keeps him from answering
	elif reactions.grit < Reactions.GRIT * 0.5:
		_feel(Mood.SURRENDER, 3.0)
		_fear = from
	else:
		_on_scared(from)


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
	_pause -= delta
	var goal := global_position
	var speed := 0.0
	match mood:
		Mood.CALM:
			goal = _stroll(delta)
			speed = WALK_SPEED if goal != global_position else 0.0
		Mood.ANGRY:
			goal = player.global_position
			var gap := global_position.distance_to(goal)
			speed = 0.0 if gap < 1.3 else (WALK_SPEED if gap < 3.5 else RUN_SPEED)
			if _mood_left <= 0.0 or player.in_vehicle != null or player.reactions.rank == Reactions.Rank.DOWN:
				_feel(Mood.CALM, 0.0)
			elif gap < 1.7 and _pause <= 0.0:
				reactions.attack()
				_pause = randf_range(1.3, 2.3)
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
