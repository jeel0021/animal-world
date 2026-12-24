extends SceneTree
## Run check_retaliation.sh at 30 and 60 render FPS. Both use 60 Hz physics.
## The matrix reuses two capsules and advances the real combat code in fixed
## physics steps. It measures the first contact after the opponent recovers.

const Heroes := preload("res://scripts/heroes.gd")
const Bystander := preload("res://scripts/bystander.gd")
const Player := preload("res://scripts/player_controller.gd")
const STEP := 1.0 / 60.0
const SEEDS := 12
const LIMIT := 180

var _actors := {}
var _player: CharacterBody3D
var _opponent: CharacterBody3D
var _landed := false
var _failed := false
var _samples := PackedFloat32Array()
var _misses := 0
var _over_target := 0
var _windup_min := INF


func _initialize() -> void:
	_run.call_deferred()


func _box(at: Vector3, size: Vector3) -> StaticBody3D:
	var box := StaticBody3D.new()
	box.position = at
	var part := CollisionShape3D.new()
	part.shape = BoxShape3D.new()
	part.shape.size = size
	box.add_child(part)
	root.add_child(box)
	return box


func _actor(who: String, player: bool) -> CharacterBody3D:
	var key := [who, player]
	if not _actors.has(key):
		var actor: CharacterBody3D = Player.new() if player else Bystander.new()
		actor.current_char = who
		actor.set_physics_process(false)
		_actors[key] = actor
		# Use the model's real animation lengths without advancing the skeleton.
		root.add_child(actor)
		actor.set_physics_process(false)
		actor.collision_mask = 1  # Keep hitting geometry while reusing the capsules across trials.
		actor.anim_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		root.remove_child(actor)
	return _actors[key]


func _land(_at: Vector3) -> void:
	_landed = true


func _prepare() -> void:
	_player.reactions.stop()
	_player.reactions.grit = _player.reactions.tough
	_player.reactions.push = Vector3.ZERO
	_player.reactions._still = 0.0
	_player.reactions._safe = 0.0
	_player.reactions._wish_left = 0.0
	_player.reactions._combo_left = 0.0
	_player._walk = Vector3.ZERO
	_player.reactions.guarding = false
	_player.global_position = Vector3(0, 0.001, -1.22)
	_player.rotation.y = PI
	_player.velocity = Vector3.DOWN
	_player.move_and_slide()
	_opponent.reset()
	_opponent.reactions._still = 0.0
	_opponent.reactions._safe = 0.0
	_opponent.reactions._combo_left = 0.0
	_opponent._walk = Vector3.ZERO
	_opponent._circle = 1.0
	_opponent._pause = 0.0
	_opponent.global_position = Vector3(0, 0.001, 0)
	_opponent.rotation.y = 0.0
	_opponent.velocity = Vector3.DOWN
	_opponent.move_and_slide()
	_landed = false


func _trial(index: int, knockdown: bool) -> Vector3:
	seed(index)
	_prepare()
	if index % 4 == 1:
		# A brief hit can leave time on an interrupted combo.
		_opponent.reactions._combo = 3
		_opponent.reactions._combo_left = 1.35
	var power: float = _opponent.reactions.tough if knockdown else _player.gifts.power
	_opponent.reactions.hit(_player.global_position, power)
	var ready := -1
	var windup := -1
	var last_hit := -1.0
	for tick in 560 if knockdown else LIMIT:
		_player.reactions.step(STEP)
		if ready < 0 and _opponent.reactions.can_move() and _opponent.is_on_floor():
			ready = tick
		_opponent._physics_process(STEP)
		if _opponent.reactions.winding_up() and _opponent.reactions._hit_in > last_hit:
			windup = tick
		last_hit = _opponent.reactions._hit_in
		if _landed:
			return Vector3((tick - ready) * STEP, (tick - windup + 1) * STEP, tick * STEP)
	return Vector3(-1.0, -1.0, ready * STEP)


func _run() -> void:
	_box(Vector3.DOWN, Vector3(30, 2, 30))
	await physics_frame
	var names := Heroes.HEROES.keys() + Heroes.OUTFITS.keys() + Heroes.PEOPLE.keys() + Heroes.COLOURS.keys()
	for who: String in names:
		_opponent = _actor(who, false)
		_opponent.brave = true
		_opponent.alone = true
		root.add_child(_opponent)
		_opponent.reactions.landed_blow.connect(_land)
		for hero: String in names:
			_player = _actor(hero, true)
			root.add_child(_player)
			_opponent.player = _player
			var times := PackedFloat32Array()
			var windups := PackedFloat32Array()
			var misses := 0
			for index in SEEDS:
				var result := _trial(index, index % 2 == 0)
				if result.x < 0.0:
					misses += 1
					_misses += 1
				else:
					_samples.append(result.x)
					_over_target += int(result.x > 0.60 + 0.001)
					_windup_min = minf(_windup_min, result.y)
					times.append(result.x)
					windups.append(result.y)
			times.sort()
			windups.sort()
			print("PAIR ", who, " ", hero, " ", misses, " ", times[0] if times.size() else -1.0, " ", times[times.size() / 2] if times.size() else -1.0, " ", times[-1] if times.size() else -1.0, " ", windups[0] if windups.size() else -1.0)
			root.remove_child(_player)
		_opponent.reactions.landed_blow.disconnect(_land)
		root.remove_child(_opponent)
		await process_frame
		await physics_frame
	_samples.sort()
	_check(not _samples.is_empty() and _misses == 0, "All opponents must land a counter")
	if not _samples.is_empty():
		var median := _samples[_samples.size() / 2]
		print("SUMMARY ", _samples.size(), " ", _misses, " ", _over_target, " ", _samples[0], " ", median, " ", _samples[-1], " ", _windup_min)
		_check(_samples[0] >= 0.399 and median <= 0.501 and _samples[-1] <= 0.601, "Retaliation took longer than the target or started too soon")
	_check(_windup_min >= 0.349, "Counterattack wind-up is too short")
	await _practice_test()
	await _wall_test()
	for actor: Node in _actors.values():
		actor.free()
	print("Retaliation check passed" if not _failed else "Retaliation check failed")
	quit(1 if _failed else 0)


func _check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		_failed = true


func _practice_test() -> void:
	_player = _actor("Tiger", true)
	_opponent = _actor("Bear", false)
	root.add_child(_player)
	root.add_child(_opponent)
	_opponent.player = _player
	_opponent.reactions.landed_blow.connect(_land)
	await physics_frame
	var recoveries := 0
	var longest := 0.0
	for index in 32:
		seed(index)
		_prepare()
		_player.global_position = Vector3.ZERO
		_player.rotation.y = 0.0
		_opponent.global_position = Vector3.FORWARD * 2.2
		_opponent.rotation.y = PI
		var down := false
		var ready := -1
		var contact := -1
		for tick in 600:
			# Eight taps at the touch test's 60 ms hold and 300 ms pause.
			if tick <= 154 and tick % 22 == 0:
				_player.trigger_attack()
			_player.foe = _opponent if _opponent.mood == Bystander.Mood.ANGRY else null
			_player._physics_process(STEP)
			_opponent._physics_process(STEP)
			down = down or _opponent.reactions.rank == _opponent.Reactions.Rank.DOWN
			if down and ready < 0 and _opponent.reactions.can_move():
				ready = tick
			if _landed and ready >= 0:
				contact = tick
				break
			_landed = false
		if ready >= 0:
			_check(contact >= ready, "Practice bear recovered without landing a reply in seed %d" % index)
			if contact >= ready:
				recoveries += 1
				longest = maxf(longest, (contact - ready) * STEP)
		await physics_frame
	_check(recoveries > 0 and longest <= 1.25, "Practice combo retaliation timing")
	print("PRACTICE ", recoveries, " recovery replies in 32 seeds, longest ", longest)
	_player.foe = null
	_opponent.reactions.landed_blow.disconnect(_land)
	root.remove_child(_opponent)
	root.remove_child(_player)


func _wall_test() -> void:
	_player = _actor("Tiger", true)
	_opponent = _actor("Bear", false)
	root.add_child(_player)
	root.add_child(_opponent)
	_opponent.player = _player
	_opponent.reactions.landed_blow.connect(_land)
	var wall := _box(Vector3(0.0, 1.5, -0.61), Vector3(20.0, 3.0, 0.18))
	await physics_frame
	_prepare()
	_opponent.reactions.hit(_player.global_position, 1.0)
	_player.trigger_attack()
	for i in 120:
		_player.reactions.step(STEP)
		_opponent._physics_process(STEP)
		_check(not _opponent.reactions.winding_up(), "Opponent wound up through a wall")
	_check(not _landed and is_equal_approx(_player.reactions.grit, _player.reactions.tough), "Opponent struck through a wall")
	_check(is_equal_approx(_opponent.reactions.grit, _opponent.reactions.tough - 1.0), "Player struck through a wall")
	_player.global_position.z = -2.2
	_opponent._blows = 2  # an attack had already reserved the turn before reaching the wall
	for i in 120:
		_player.reactions.step(STEP)
		_opponent._physics_process(STEP)
	_check(_opponent._blows == 0 and not _landed, "An obstructed opponent kept the attack turn")
	wall.free()
	await physics_frame
	# Take away the obstruction while the angry bear still has its turn.
	_player.global_position = _opponent.global_position - Vector3(0, 0, 1.2)
	for i in 160:
		_player.reactions.step(STEP)
		_opponent._physics_process(STEP)
		if _landed:
			break
	_check(_landed, "Opponent did not return to the fight after the wall was removed")
	_prepare()
	_opponent.brave = false
	_opponent.reactions.hit(_player.global_position, 1.0)
	_check(_opponent.mood == Bystander.Mood.FLEE, "A timid opponent did not flee")
