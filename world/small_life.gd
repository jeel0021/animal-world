extends Node3D
## Add at world origin after Island. Call follow once per frame with world positions.

const Island := preload("res://world/island.gd")
const PATH := "res://assets/small_life/SmallLife"
enum { PIGEON, CROW, PARROT, GULL, EGRET, KITE, BUTTERFLY, DRAGONFLY, FISH, PAPER, LEAF }
const NAMES := ["Pigeon", "Crow", "Parrot", "Seagull", "Egret", "Kite", "Butterfly", "Dragonfly", "Fish", "PaperKite", "DriftLeaf"]
const COUNT := [10, 3, 5, 9, 5, 1, 7, 6, 3, 4, 14]
const RATE := [32.0, 7.0, 47.0, 16.0, 4.0, 6.0, 60.0, 91.0, 23.0, 3.0, 4.5]
const DISTRICTS := {
	"Old City": [PIGEON, CROW, PAPER, BUTTERFLY],
	"Jungle reserve": [PARROT, BUTTERFLY, LEAF],
	"Farmland": [EGRET, BUTTERFLY, PARROT],
	"Lake": [FISH, DRAGONFLY, BUTTERFLY],
	"Waterfall": [DRAGONFLY, BUTTERFLY],
	"Wetlands": [DRAGONFLY, EGRET],
	"Beach island": [GULL, BUTTERFLY],
	"Port Bandar": [GULL],
	"Southern islands": [GULL],
	"Lighthouse": [GULL],
	"Fishing village": [GULL],
	"Hill fort": [KITE, BUTTERFLY],
	"Pahadi Hills": [KITE, BUTTERFLY],
	"Suryanagar": [BUTTERFLY],
}
# Clear patches in the old square. Each hop is 22 to 29 m.
const SQUARE := [Vector3(-12,0,5), Vector3(11,0,21), Vector3(-12,0,22), Vector3(11,0,6)]
# Two wire midpoints (including sag), then the tea shop roof post.
const PERCH := [Vector3(-4.85,6.85,-36.5), Vector3(46.25,6.85,48), Vector3(14.773,2.499,-2.034)]
const EMPTY := []
const FLIGHT := 8.0
var _pool: Array[MultiMesh] = []
var _active: Array = EMPTY
var _zone := ""
var _origin := Vector3.INF
var _flowers := Vector3.ZERO
var _from_tree := Vector3.ZERO
var _to_tree := Vector3.ZERO
var _clock := 0.0
var _air := -1.0
var _spot := 0
var _enabled := true
var _check_at := Vector3.INF
var _lane := 0
var _fresh := 0
var _offsets := PackedVector3Array()
var _pigeon_data := PackedColorArray()
var _resting := false
var _blend := -1.0


func _ready() -> void:
	if not _enabled:
		return
	var source := (load(PATH + ".glb") as PackedScene).instantiate()
	var paint := load(PATH + ".tres") as ShaderMaterial
	for k in NAMES.size():
		var mesh := (source.find_child(NAMES[k], true, false) as MeshInstance3D).mesh
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_custom_data = true
		batch.mesh = mesh
		batch.instance_count = COUNT[k]
		batch.visible_instance_count = 0
		_pool.append(batch)
		var part := MultiMeshInstance3D.new()
		part.multimesh = batch
		part.material_override = paint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.extra_cull_margin = 1.0
		add_child(part)
		for i in batch.instance_count:
			_motion(k, i, 0.0 if k == CROW or k == EGRET or k == PIGEON else 1.0)
	for i in _pool[PIGEON].instance_count:
		_offsets.append(Vector3(cos(i*2.4),0,sin(i*2.4)) * (0.5+0.22*i))
		_pigeon_data.append(Color(2.4*i, RATE[PIGEON]*(1.0+0.027*i), 0.0, 0.66))
	source.free()


func _motion(k: int, i: int, flying: float) -> void:
	var span := _pool[k].mesh.get_aabb().size.x
	_pool[k].set_instance_custom_data(i, Color(2.4*i, RATE[k]*(1.0+0.027*i), flying, span))


func calm() -> void:
	_enabled = false
	hide()
	for batch in _pool:
		batch.visible_instance_count = 0


func _ground(x: float, z: float, lift := 0.0) -> Vector3:
	return Vector3(x, Island.height(x,z) + lift, z)


func _enter(zone: String, at: Vector3) -> void:
	for k: int in _active:
		_pool[k].visible_instance_count = 0
	_zone = zone
	_active = DISTRICTS.get(zone, EMPTY)
	_air = -1.0
	_resting = false
	_origin = _ground(at.x,at.z)
	# Flower pots and hibiscus, and tree pairs measured in the island planting list.
	match zone:
		"Old City": _flowers = Vector3(9,0.8,29.3)
		"Jungle reserve":
			_flowers = _ground(-350,-526,1.2)
			_from_tree = _ground(-350.1,-594.8,6)
			_to_tree = _ground(-333.7,-591.9,6)
		"Farmland":
			_flowers = _ground(-427,-58,1.2)
			_from_tree = _ground(-457.2,-52.1,7)
			_to_tree = _ground(-410.9,-44.2,7)
		"Beach island": _flowers = _ground(991,-99,1.2) if at.z < 30 else _ground(940,166,1.2)
		"Lake": _flowers = _ground(575,-722,1.2)
		"Waterfall": _flowers = _ground(355,-992,1.2)
		"Hill fort": _flowers = _ground(113,-1168,1.2)
		"Pahadi Hills": _flowers = _ground(-82,-1080,1.2)
		"Suryanagar": _flowers = _ground(548,-69,1.2)
	_fresh = 2


func follow(delta: float, at: Vector3, vehicles: Array[CharacterBody3D], fight := Vector3.INF) -> void:
	if not _enabled:
		return
	_clock += delta
	# District lookup scans every place. Repeat only after moving two metres.
	if at.distance_squared_to(_check_at) >= 4.0:
		_check_at = at
		var zone := Island.place(at)
		if zone != _zone:
			_enter(zone,at)
		elif Vector2(at.x-_origin.x,at.z-_origin.z).length_squared() > 2500.0:
			_origin = _ground(at.x,at.z)
	# Update alternating instances at 30 Hz. Use absolute time for their paths.
	# The responsive flock stays together and checks threats on every tick.
	_lane ^= 1
	for k: int in _active:
		if k == PIGEON:
			_flock(delta,at,vehicles,fight)
		elif _fresh > 0 or (k != CROW and k != EGRET):
			var i := (_lane + k) & 1
			while i < COUNT[k]:
				_move(k,i)
				i += 2
		if _fresh == 1:
			_pool[k].visible_instance_count = COUNT[k]
	if _fresh > 0:
		_fresh -= 1


func _near(point: Vector3) -> bool:
	if point.distance_squared_to(SQUARE[_spot]) > 81.0:
		return false
	for i in _pool[PIGEON].instance_count:
		if point.distance_squared_to(SQUARE[_spot] + _offsets[i]) <= 36.0:
			return true
	return false


func _flock(delta: float, at: Vector3, vehicles: Array[CharacterBody3D], fight: Vector3) -> void:
	var next := (_spot+1) % SQUARE.size()
	var start: Vector3 = SQUARE[_spot]
	var end: Vector3 = SQUARE[next]
	if _air < 0:
		if _near(at) or start.distance_squared_to(fight) < 225.0:
			_air = 0.0
		else:
			for vehicle in vehicles:
				if _near(vehicle.global_position):
					_air = 0.0
					break
	if _air >= 0:
		_air += delta
		_resting = false
	elif _resting:
		return
	else:
		_resting = true
	var u := clampf(_air/FLIGHT,0,1)
	var a := TAU*u
	var centre := start.lerp(end,smoothstep(0,1,u)) + Vector3(8*sin(a),9*sin(PI*u),8*(1-cos(a)))
	var tangent := (end-start)*(6*u*(1-u)) + Vector3(8*TAU*cos(a),0,8*TAU*sin(a))
	var fly := smoothstep(0,0.06,minf(u,1-u))
	var heading := atan2(tangent.x,tangent.z)
	for i in _pool[PIGEON].instance_count:
		var pos := centre + _offsets[i]*(1.0+fly*0.65)
		var yaw := lerp_angle(i*2.4,heading,fly)
		if fly != _blend:
			var data := _pigeon_data[i]
			data.b = fly
			_pool[PIGEON].set_instance_custom_data(i,data)
		_pool[PIGEON].set_instance_transform(i, Transform3D(Basis(Vector3.UP,yaw),pos))
	_blend = fly
	if u >= 1.0:
		_spot = next
		_air = -1.0


func _move(k: int, i: int) -> void:
	var t := _clock + i*2.4
	var p := _origin
	var yaw := i*2.4
	var pitch := 0.0
	match k:
		CROW: p = PERCH[i]
		PARROT:
			var a := _clock*0.6+i*0.4
			p = _from_tree.lerp(_to_tree,0.5+0.5*sin(a)) + Vector3(0,sin(t)*0.6,2*cos(a)+i*0.35)
			var v := (_to_tree-_from_tree)*cos(a)*0.5
			yaw = atan2(v.x,v.z-2*sin(a))
		GULL, KITE:
			var a := _clock*(0.17 if k == KITE else 0.34)+i*2.4
			var r := 45.0 if k == KITE else 15.0+i
			p += Vector3(r*sin(a),(65.0 if k == KITE else 14.0+i)+sin(t),r*cos(a))
			yaw = a+PI/2
		EGRET:
			p = _ground(-450+i*2.3,-64+sin(i*2.4)*4) if _zone == "Farmland" else _ground(-527+i*1.7,469)
		BUTTERFLY:
			p = _flowers + Vector3(sin(t*1.6),0.35*sin(t*2.6),cos(t*1.6))*(0.45+0.11*i)
			yaw = t*1.6+PI/2
		DRAGONFLY:
			if _zone == "Lake":
				p = Vector3(394,Island.lake,-730)
			p += Vector3(3*sin(t),1.4+0.28*sin(t*3),1.8*cos(t))
			yaw = atan2(3*cos(t),-1.8*sin(t))
		FISH:
			var u := clampf(fmod(t,6.0),0,1)
			p = Vector3(395+i*3,Island.lake-0.35+4.9*u*(1-u),-730+2*u)
			pitch = -atan2(4.9*(1-2*u),2)
			yaw = 0
		PAPER:
			p = Vector3(-22+i*14+sin(t),19+i*2+0.6*sin(t),33+cos(t))
			yaw = PI+0.25*sin(t)
			pitch = 0.32
		LEAF:
			var u := fmod(t,7.0)
			p += Vector3(4*sin(i*2.4)+sin(t),7.0-u,4*cos(i*2.4)+0.5*u)
			yaw = t
			pitch = 0.5*sin(3*t)
	_pool[k].set_instance_transform(i, Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,pitch),p))
