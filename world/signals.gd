extends RefCounted
## One clock. Offsets are baked into lane records and pole instances.
const MODELS := ["TrafficLight", "SignalPole", "SignalArm"]
const HALF := 22.0
const CYCLE := 2.0 * HALF
const GREEN := 16.0
const RED := 19.0
const LINE := 3.34  # metres outward from the mouth, as in Road.gdshader

class Arm:
	var offset: float
	var control := ""
	var junction: int
	var line: Vector3
	var outward: Vector3
	var width: float
	var marked: bool
	var ends: Array[Vector3] = []

var clock := 0.0
var junctions := {}
var _cells := {}
var _paints := {}

static func point(road: Dictionary, i: int) -> Vector3:
	var p: Array = road.line
	return Vector3(p[5*i], p[5*i+1]+0.02, p[5*i+2])

func build(data: Dictionary, plants: PackedFloat32Array) -> void:
	var roads := {}
	for road: Dictionary in data.roads:
		roads[road.name] = road
	for id in data.junctions.size():
		var j: Dictionary = data.junctions[id]
		if j.arms.size() < 2:
			continue
		var arms: Array[Arm] = []
		for entry: Array in j.arms:
			var road: Dictionary = roads[entry[0]]
			var k := int(entry[1])
			var side := int(entry[2])
			var a := Arm.new()
			a.junction = id
			var mouth := point(road,k)
			var segment := point(road,k+side)-mouth
			a.outward = (segment * Vector3(1,0,1)).normalized()
			a.line = mouth + segment * (LINE / data.gap)
			a.width = road.wide * .5
			a.marked = [entry[1],entry[2]] in road.marks
			a.offset = fmod(id * 13.71, CYCLE)
			if entry[0] != j.arms[0][0]:
				a.offset += HALF
			if a.marked:
				var across := a.outward.cross(Vector3.UP)
				var centre: Vector3 = mouth + segment * (1.28 / data.gap)
				for sign_ in [-1,1]:
					a.ends.append(centre + across * sign_ * (a.width + .55))
			arms.append(a)
			var cell := _cell(a.line)
			if not _cells.has(cell):
				_cells[cell] = []
			_cells[cell].append(a)
		junctions[id] = arms

	# Match the actual post to its own mouth, not just the junction centre.
	# A long arm and its temporary short post can share the same location.
	var controlled := {}
	var kinds := {}
	for i in data.sorts.size():
		if data.sorts[i].trim_suffix("Far") in MODELS:
			kinds[i] = true
	for i in int(data.things):
		var k := i*6
		if kinds.has(int(plants[k])):
			var arm := nearest(Vector3(plants[k+1],plants[k+2],plants[k+3]),16)
			if arm:
				arm.control = "Light"
				controlled[arm.junction] = true
	for board: Array in data.get("boards",[]):
		var name: String = board[0].trim_suffix("Far")
		if name in ["GiveWay","StopSign"] or name in MODELS:
			var arm := nearest(Vector3(board[1],board[2],board[3]),16)
			if arm:
				if name in MODELS:
					arm.control = "Light"
					controlled[arm.junction] = true
				else:
					arm.control = name
	for id in junctions.keys():
		if not controlled.has(id):
			junctions.erase(id)

static func _cell(at: Vector3) -> Vector2i:
	return Vector2i(floori(at.x/64),floori(at.z/64))

func nearest(at: Vector3, reach := 42.0) -> Arm:
	var best: Arm
	var dist := reach*reach
	var cell := _cell(at)
	for x in range(-1,2):
		for y in range(-1,2):
			var key := cell + Vector2i(x,y)
			if not _cells.has(key):
				continue
			for a: Arm in _cells[key]:
				var d := a.line.distance_squared_to(at)
				if d < dist:
					best = a
					dist = d
	return best

func tick(dt: float) -> void:
	clock = fmod(clock + dt,CYCLE)
	for key in _paints:
		var paint: ShaderMaterial = _paints[key]
		paint.set_shader_parameter("clock",clock)

func phase(offset: float) -> float:
	return fmod(clock + offset,CYCLE)

func may_cross(arm: Arm) -> bool:
	var t := phase(arm.offset)
	# Allow the last vehicle to clear, then leave time to reach the far kerb.
	return t >= RED + 4.0 and t + (2*arm.width+1.1)/1.15 + 1.0 < CYCLE

func distance_to_stop(at: Vector3, forward: Vector3) -> float:
	var a := nearest(at,21)
	if a == null or a.control != "Light" or forward.dot(a.outward) > -.7 or phase(a.offset) < GREEN:
		return INF
	var gap := at-a.line
	if absf(gap.dot(a.outward.cross(Vector3.UP))) > a.width or absf(gap.y)>3:
		return INF
	var d := gap.dot(a.outward)
	return d if d >= 0 else INF

func ran_red(before: Vector3, now: Vector3) -> bool:
	if before.distance_squared_to(now)>100:
		return false
	var a := nearest(now,12)
	if a == null or a.control != "Light" or phase(a.offset)<RED or absf(now.y-a.line.y)>3:
		return false
	var gap := now-a.line
	return gap.dot(a.outward)<0 and (before-a.line).dot(a.outward)>=0 and absf(gap.dot(a.outward.cross(Vector3.UP)))<a.width

func faces(what: String, source: StandardMaterial3D) -> ShaderMaterial:
	if not _paints.has(what):
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://world/signals.gdshader")
		paint.set_shader_parameter("atlas",source.albedo_texture)
		paint.set_shader_parameter("legacy",what=="TrafficLight")
		paint.set_shader_parameter("clock",clock)
		paint.set_shader_parameter("cycle",CYCLE)
		paint.set_shader_parameter("green",GREEN)
		paint.set_shader_parameter("red",RED)
		_paints[what] = paint
	return _paints[what]
