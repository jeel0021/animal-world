extends Node3D
## Engines, tyres, wind and the siren. The driver's engine has gears. The nearest cars in the street are heard too.

const Sounds := preload("res://scripts/audio_manager.gd")
## kind: engine turns per second in the slow and the fast loop, idling, at the top, number of gears
const KINDS := {
	"bike": [17.0, 58.0, 16.0, 92.0, 5], "auto": [21.0, 60.0, 20.0, 82.0, 4],
	"car": [15.0, 52.0, 13.0, 82.0, 5], "diesel": [10.0, 32.0, 9.5, 42.0, 6],
}
const NEAR := 3  ## other vehicles heard at once
const HEARD := 55.0  ## metres

var game: Node3D
var _loops := {}
var _slow: AudioStreamPlayer
var _fast: AudioStreamPlayer
var _road: AudioStreamPlayer
var _air: AudioStreamPlayer
var _skid: AudioStreamPlayer
var _rocket: AudioStreamPlayer
var _others: Array[AudioStreamPlayer3D] = []
var _cars: Array = [null, null, null]
var _siren: AudioStreamPlayer3D
var _kind := ""
var _gear := 0
var _turns := 0.0
var _shift := 0.0
var _flying := 0.0
var _tick := 0.0


func _ready() -> void:
	for kind: String in KINDS:
		for speed: String in ["_slow", "_fast"]:
			_loops[kind + speed] = Sounds.stream("vehicle/" + kind + speed, true)
	_slow = _player("")
	_fast = _player("")
	_road = _player("vehicle/road")
	_air = _player("vehicle/wind")
	_skid = _player("vehicle/skid")
	_rocket = _player("vehicle/rocket")
	for i in NEAR + 1:
		var other := AudioStreamPlayer3D.new()
		other.bus = &"Vehicles"
		other.unit_size = 7.0 if i < NEAR else 16.0
		other.max_distance = HEARD if i < NEAR else 190.0
		other.attenuation_filter_cutoff_hz = 20500.0
		add_child(other)
		if i < NEAR:
			_others.append(other)
		else:
			_siren = other
			_siren.stream = Sounds.stream("vehicle/siren", true)


func _player(file: String) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.bus = &"Vehicles"
	player.volume_db = -60.0
	if file != "":
		player.stream = Sounds.stream(file, true)
	add_child(player)
	return player


func stop() -> void:
	_kind = ""
	for player in [_slow, _fast, _road, _skid, _rocket]:
		player.stop()


## Turns a loop up or down, and off when nobody can hear it.
func _run(player: AudioStreamPlayer, loud: float, pitch := 1.0) -> void:
	if loud < 0.01:
		if player.playing:
			player.stop()
		return
	player.volume_linear = loud
	player.pitch_scale = pitch
	if not player.playing:
		player.play()


## effort: 0 standing, 1 at top speed. gas: how far the pedal is down.
func drive(vehicle: Dictionary, effort: float, boosting: bool, skidding: bool, gas: float, delta: float) -> void:
	var kind: String = vehicle.engine
	var spec: Array = KINDS[kind]
	if _kind != kind:
		_kind = kind
		_slow.stream = _loops[kind + "_slow"]
		_fast.stream = _loops[kind + "_fast"]
		_gear = 0
		_turns = spec[2]
	var gears: int = spec[4]
	_shift -= delta
	if _shift <= 0.0:
		if _gear < gears - 1 and effort > _top_of(_gear, gears) * 0.94:
			_gear += 1
			_shift = 0.22
		elif _gear > 0 and effort < _top_of(_gear - 1, gears) * 0.72:
			_gear -= 1
			_shift = 0.12
	var pull := clampf(absf(gas), 0.0, 1.0)
	var want: float = lerpf(spec[2], spec[3], clampf(effort / _top_of(_gear, gears), 0.0, 1.0))
	want = maxf(want, spec[2] * (1.0 + 0.9 * pull))
	_turns = lerpf(_turns, want, 1.0 - exp(-delta * (9.0 if want > _turns else 6.0)))
	# The loops meet in the middle between their own speeds
	var mix := clampf(inverse_lerp(log(spec[0] * 1.15), log(spec[1] * 0.85), log(_turns)), 0.0, 1.0)
	var loud := lerpf(0.42, 0.75, pull) * lerpf(0.8, 1.0, effort) * (0.6 if _shift > 0.0 else 1.0)
	_run(_slow, cos(mix * PI / 2.0) * loud, _turns / spec[0] * vehicle.pitch)
	_run(_fast, sin(mix * PI / 2.0) * loud, _turns / spec[1] * vehicle.pitch)
	var speed: float = effort * vehicle.top
	_run(_road, clampf(speed / 30.0, 0.0, 1.0) * 0.55, 0.8 + speed * 0.012)
	_flying = 0.0
	_run(_air, clampf((speed - 12.0) / 34.0, 0.0, 1.0) * 0.5, 0.8 + speed * 0.01)
	_run(_skid, 0.55 if skidding else 0.0, 0.92 + effort * 0.2)
	_run(_rocket, 0.8 if boosting else 0.0)


static func _top_of(gear: int, gears: int) -> float:
	return pow((gear + 1.0) / gears, 1.2)


## Air along the wings.
func wind(speed: float) -> void:
	_flying = speed
	_run(_air, clampf((speed - 3.0) / 30.0, 0.0, 0.8), 0.75 + speed * 0.014)


func _process(delta: float) -> void:
	if game == null or game.loading < 1.0:
		return
	_tick -= delta
	if _tick <= 0.0:
		_tick = 0.25
		if game.active_vehicle == null and _flying == 0.0 and _air.playing:
			_air.stop()
		_pick()
	for i in NEAR:
		var car: Variant = _cars[i]
		if is_instance_valid(car):
			_others[i].position = car.global_position
			var speed: float = _speed_of(car)
			var spec: Array = KINDS[game.Vehicles.VEHICLES[_kind_of(car)].engine]
			_others[i].pitch_scale = lerpf(_others[i].pitch_scale, 1.0 + fmod(speed, 7.0) * 0.085 + speed * 0.012, minf(1.0, delta * 5.0))
			_others[i].volume_db = lerpf(-9.0, 0.0, clampf(speed / (spec[1] * 0.2), 0.0, 1.0))
	var hunter := _hunter()
	if hunter != null:
		_siren.position = hunter.global_position
	if (hunter != null) != _siren.playing:
		if hunter != null:
			_siren.volume_db = -5.0
			_siren.play()
		else:
			_siren.stop()


func _speed_of(car: CharacterBody3D) -> float:
	return absf(car.speed) if car.get("speed") != null else car.get_speed_kmh() / 3.6


func _kind_of(car: CharacterBody3D) -> String:
	return car.kind if car.get("kind") != null else car.vehicle_kind


func _hunter() -> CharacterBody3D:
	for v: CharacterBody3D in game.vehicles:
		if v.pursuit and v != game.active_vehicle:
			return v
	return null


## The nearest cars with a running engine. A car keeps its player while it stays near, so nothing jumps.
func _pick() -> void:
	var ear: Vector3 = game.cam_rig.camera.global_position
	var found := []
	for car: CharacterBody3D in game.traffic.pool:
		if car.visible and not car.parked:
			found.append([ear.distance_squared_to(car.global_position), car])
	for car: CharacterBody3D in game.vehicles:
		if car.patrolled and car != game.active_vehicle:
			found.append([ear.distance_squared_to(car.global_position), car])
	found = found.filter(func(entry: Array) -> bool: return entry[0] < HEARD * HEARD)
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var nearest := found.slice(0, NEAR).map(func(entry: Array) -> CharacterBody3D: return entry[1])
	for i in NEAR:
		if not is_instance_valid(_cars[i]) or _cars[i] not in nearest:
			_cars[i] = null
			_others[i].stop()
	for car: CharacterBody3D in nearest:
		if car in _cars:
			continue
		var i := _cars.find(null)
		_cars[i] = car
		_others[i].stream = _loops[game.Vehicles.VEHICLES[_kind_of(car)].engine + "_slow"]
		_others[i].position = car.global_position
		_others[i].play(randf())
