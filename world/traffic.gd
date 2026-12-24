extends Node
## Cars travel along directed lane polylines. Each crossing has a single owner
## from the approach until the back wheels clear the exit.
const Signals := preload("res://world/signals.gd")
var _users := preload("res://scripts/road_users.gd").new()
var signals := Signals.new()
const Driver := preload("res://scripts/patrol.gd")
const FLEET := {
	"City": ["taxi", "bus", "scooter", "van"],
	"Old City": ["scooter", "tempo", "taxi"],
	"Industry": ["truck", "tanker", "van"],
	"Port": ["truck", "tempo", "tanker"],
	"Farms": ["tractor", "tempo", "van"],
	"Airport": ["bus", "taxi", "van"],
	"Beach": ["scooter", "taxi"],
	"Coast": ["van", "bus", "taxi"],
	"Hills": ["scooter", "van"],
	"Jungle": ["van", "tempo"]
}
const WHEELS := [Vector3(.67,.325,-1.2), Vector3(-.67,.325,-1.2), Vector3(.67,.325,1.2), Vector3(-.67,.325,1.2)]

class Lane:
	var points := PackedVector3Array()
	var run := PackedFloat32Array([0.0])
	var mouth: int
	var junction: int
	var next: int
	var zone: String
	var offset := -1.0
	var line := 0.0
	var control := ""

class Car extends CharacterBody3D:
	var half_size := Vector3(.86,.85,1.84)
	var patrolled := false
	var lane: Lane
	var segment := 0
	var distance := 0.0
	var shoulder := 0.0
	var speed := 0.0
	var wait := 0.0
	var stopped := 0.0
	var spin := 0.0
	var owner_id := -1
	var kind: String
	var wheels: MultiMesh
	var hubs := PackedVector3Array(WHEELS)
	var radius := .325
	var model_key := ""
	var body: MeshInstance3D

var pool: Array[Car] = []
var lanes: Array[Lane] = []
var _cells := {}
var _owners := {}
var _near: Array[CharacterBody3D]
var _game: Node
var _rng := RandomNumberGenerator.new()
var _no_planes: Array[Plane] = []
var _retry := 0.0
var _models := {}

func build(game: Node, nearby: Array[CharacterBody3D]) -> void:
	_game = game
	_near = nearby
	signals = game.island.signals
	read_lanes(game.island.data.lanes)
	game.island.data.erase("lanes")
	var scene := (load("res://assets/hatchback/TrafficHatchback.glb") as PackedScene).instantiate()
	var paint := load("res://assets/hatchback/Hatchback.tres") as Material
	register_model("Hatchback", scene, paint)
	scene.free()
	quality(game.weather_mgr.current_quality)
	game.weather_mgr.quality_changed.connect(quality)

# Register a body and its matching Wheel_FL, Wheel_FR, ... pivots once
# at load. Low uses the _Far set at all distances. The fallback stores one
# shared wheel at the origin and uses the driveable car's socket positions.
func register_model(key: String, scene: Node, paint: Material) -> void:
	var hubs := PackedVector3Array()
	var shell: Mesh
	var tyre: Mesh
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var label := str(part.name).trim_suffix("_Far")
		part.mesh.surface_set_material(0, paint)
		if label.begins_with("Wheel_"):
			var p := part.position
			hubs.append(Vector3(-p.x,p.y,-p.z))
			if label == "Wheel_FL" or tyre == null:
				tyre = part.mesh
		elif label == "Body" or label.to_lower() == key.trim_suffix("_Far"):
			shell = part.mesh
	if key == "Hatchback":
		hubs = PackedVector3Array(WHEELS)
	assert(shell != null and tyre != null and not hubs.is_empty())
	_models[key] = [shell, tyre, hubs, tyre.get_aabb().size.y*.5]

func _select_model(car: Car, far: bool) -> void:
	var key := car.kind + ("_Far" if far else "")
	if not _models.has(key):
		key = "Hatchback"
	if car.model_key == key:
		return
	var parts: Array = _models[key]
	car.model_key = key
	car.body.mesh = parts[0]
	car.wheels.mesh = parts[1]
	car.hubs = parts[2]
	car.radius = parts[3]
	car.wheels.instance_count = car.hubs.size()

func read_lanes(rows: Array) -> void:
	for entry: Dictionary in rows:
		var lane := Lane.new()
		lane.mouth = int(entry.mouth)
		lane.junction = int(entry.end)
		lane.next = int(entry.next)
		lane.zone = entry.zone
		for i in range(0, entry.xyz.size(), 3):
			var p := Vector3(entry.xyz[i], entry.xyz[i+1], entry.xyz[i+2]) * Vector3(.1,.01,.1)
			if i:
				lane.run.append(lane.run[-1] + p.distance_to(lane.points[-1]))
			lane.points.append(p)
		for j in range(4, lane.mouth - 8, 3):
			var key := _cell(lane.points[j])
			if not _cells.has(key):
				_cells[key] = []
			_cells[key].append([lane,j])
		var mouth := lane.points[lane.mouth]
		var arm := signals.nearest(mouth,10)
		if arm and arm.junction == lane.junction:
			lane.control = arm.control
			if signals.junctions.has(lane.junction):
				lane.offset = arm.offset
			# Intersect the lane with the painted line, allowing for grade
			# and the decimetre rounding of lane points in the baked map.
			var approach := mouth.direction_to(lane.points[lane.mouth-1])
			lane.line = lane.run[lane.mouth] - (arm.line-mouth).dot(arm.outward)/approach.dot(arm.outward)
		lanes.append(lane)

func quality(level: int) -> void:
	var count := 4 + level * 2
	while pool.size() > count:
		var car: Car = pool.pop_back()
		_hide(car)
		_near.erase(car)
		car.queue_free()
	while pool.size() < count:
		var car := Car.new()
		car.visible = false
		car.collision_layer = 0
		car.collision_mask = 0
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = car.half_size * 2.0
		shape.position.y = car.half_size.y + .18
		car.add_child(shape)
		car.body = MeshInstance3D.new()
		car.body.rotation.y = PI
		car.body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		car.add_child(car.body)
		car.wheels = MultiMesh.new()
		car.wheels.transform_format = MultiMesh.TRANSFORM_3D
		_select_model(car,true)
		var wheels := MultiMeshInstance3D.new()
		wheels.multimesh = car.wheels
		wheels.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		car.add_child(wheels)
		add_child(car)
		pool.append(car)

func _cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / 130.0), floori(p.z / 130.0))

func _hidden(p: Vector3, planes: Array[Plane]) -> bool:
	for plane in planes:
		if plane.distance_to(p + Vector3.UP) > 4.0:
			return true
	return false

func _hide(car: Car) -> void:
	_owners.erase(car.owner_id)
	car.owner_id = -1
	car.visible = false
	car.velocity = Vector3.ZERO
	car.collision_layer = 0
	car.collision_mask = 0

func _spawn(car: Car, at: Vector3, planes: Array[Plane], obstacles: Array) -> void:
	var key := _cell(at)
	var first := _rng.randi_range(0,8)
	for j in 9:
		var k := (first+j)%9
		var choices: Array = _cells.get(key + Vector2i(k%3-1,k/3-1),[])
		if choices.is_empty():
			continue
		var start := _rng.randi_range(0,choices.size()-1)
		for i in mini(choices.size(),24):
			var sample: Array = choices[(start+i)%choices.size()]
			var lane: Lane = sample[0]
			var p := lane.points[sample[1]]
			var d := p.distance_squared_to(at)
			if d < 6400 or d > 16900 or not _hidden(p,planes):
				continue
			var free := true
			for other in pool:
				if other.visible and other.position.distance_squared_to(p)<225:
					free = false
			for other: Node3D in obstacles:
				if other.visible and other.global_position.distance_squared_to(p)<100:
					free = false
			if not free:
				continue
			car.lane = lane
			car.segment = sample[1]
			car.distance = lane.run[car.segment]
			var fleet: Array = FLEET[lane.zone]
			car.kind = fleet[_rng.randi_range(0,fleet.size()-1)]
			car.shoulder = 0.0
			car.speed = 6.0
			car.wait = 0.0
			car.stopped = 0.0
			car.position = p
			car.visible = true
			_pose(car,0.0)
			car.reset_physics_interpolation()
			return

func _pose(car: Car, dt: float) -> void:
	var lane := car.lane
	var j := car.segment
	var a := lane.points[j]
	var b := lane.points[j+1]
	var t := (car.distance-lane.run[j]) / (lane.run[j+1]-lane.run[j])
	var dir := (b-a).normalized()
	var before := (b-lane.points[maxi(0,j-1)]).normalized()
	var after := (lane.points[mini(j+2,lane.points.size()-1)]-a).normalized()
	car.position = a.lerp(b,t) - dir.cross(Vector3.UP)*car.shoulder
	car.basis = Basis.looking_at(before.lerp(after,t),Vector3.UP)
	car.velocity = dir*car.speed
	car.body.rotation.z = clampf(before.cross(after).y*car.speed*.035,-.07,.07)
	car.spin = fmod(car.spin+car.speed*dt/car.radius,TAU)
	var spin := Basis(Vector3.RIGHT,-car.spin)
	var opposite := spin * Basis(Vector3.UP,PI)
	for i in car.hubs.size():
		car.wheels.set_instance_transform(i,Transform3D(opposite if car.hubs[i].x<0 else spin,car.hubs[i]))

func _drive(car: Car, dt: float, obstacles: Array) -> void:
	var lane := car.lane
	var to_cross := lane.run[lane.mouth]-car.distance
	if car.owner_id>=0 and car.owner_id!=lane.junction and car.distance>6:
		_owners.erase(car.owner_id)
		car.owner_id=-1
	var room := 100.0
	if to_cross < 16 and car.owner_id!=lane.junction:
		var leader := true
		for other in pool:
			if other.visible and other.lane == lane and other.distance > car.distance:
				leader = false
				break
		var stop := lane.line - car.distance - car.half_size.z
		var controlled := lane.offset >= 0
		var closed := controlled and signals.phase(lane.offset) >= Signals.GREEN
		if lane.control == "StopSign":
			if stop<=.6 and car.speed<.1:
				car.stopped += dt
			closed = closed or car.stopped<1.0
			controlled = true
		if closed or not leader or _owners.has(lane.junction) or car.owner_id>=0:
			room = maxf(0,stop-.55) if controlled else maxf(0,to_cross-6)
		elif not controlled:
			_owners[lane.junction] = car
			car.owner_id = lane.junction
	var forward := -car.basis.z
	for other in pool:
		if other==car or not other.visible:
			continue
		var gap := other.position-car.position
		if other.lane==lane and other.distance>car.distance:
			room=minf(room,other.distance-car.distance-7)
		elif gap.length_squared()<324 and gap.dot(forward)>0 and absf(gap.dot(car.basis.x))<2.1:
			room=minf(room,gap.dot(forward)-5)
	var pull_over := false
	var here := car.position
	for other: Node3D in obstacles:
		var gap := other.global_position-here
		if gap.length_squared()>400 or absf(gap.y)>2.5 or other==car or not other.is_visible_in_tree():
			continue
		var ahead := gap.dot(forward)
		var vehicle := other.get("half_size")!=null
		if vehicle and other.get("pursuit") and ahead<0 and absf(gap.dot(car.basis.x))<4 and to_cross>12:
			pull_over = true
		if ahead>0 and absf(gap.dot(car.basis.x))<(2.8 if vehicle else 1.45):
			room=minf(room,ahead-(5.0 if vehicle else 2.6))
	# Only the two nearest cars sweep against scenery and loose objects.
	if car.collision_layer and car.test_move(car.global_transform,forward * maxf(.25,car.speed*dt)):
		room = 0.0
	var aim := lane.points[mini(car.segment+3,lane.points.size()-1)]-car.position
	var bend := forward.angle_to(aim)
	var speed := Driver.cruise_speed(6.0 if car.kind=="tractor" else 10.0,bend)
	if lane.control == "GiveWay" and to_cross<16 and to_cross>0:
		speed = minf(speed,3.0)
	var shoulder := .85 if pull_over else 0.0
	car.shoulder = move_toward(car.shoulder,shoulder,dt*1.5)
	if pull_over:
		speed = minf(speed,2.5)
	if to_cross<10:
		speed=minf(speed,5.5)
	room=maxf(room,0)
	car.speed=minf(Driver.approach(car.speed,minf(speed,sqrt(14*room)),dt),room/dt)
	car.wait = car.wait+dt if car.speed<.1 else 0.0
	if car.wait>=2 and car.wait-dt<2 and _game!=null and car.position.distance_squared_to(_game.player.global_position)<45*45:
		_game.audio_mgr.play_sfx("auto_horn",-6.0)
	# Reserve a controlled junction only when the bumper actually enters it.
	if lane.offset >= 0 and car.owner_id < 0 and car.distance+car.speed*dt+car.half_size.z >= lane.line:
		_owners[lane.junction] = car
		car.owner_id = lane.junction
	car.distance+=car.speed*dt
	if car.distance>=lane.run[-1]:
		car.distance-=lane.run[-1]
		car.stopped = 0.0
		car.lane=lanes[lane.next]
		lane=car.lane
		car.segment=0
	while car.distance>=lane.run[car.segment+1]:
		car.segment+=1
	_pose(car,dt)

func tick(dt: float, at: Vector3, planes: Array[Plane], obstacles: Array) -> void:
	signals.tick(dt)
	_retry-=dt
	var first: Car
	var second: Car
	var nearest := INF
	var next := INF
	for car in pool:
		var check := car.visible and (car.position.distance_squared_to(at)>150*150 or car.wait>90)
		if (check or (not car.visible and _retry<=0)) and planes.is_empty() and _game!=null:
			planes = _game.cam_rig.camera.get_frustum()
		if check and _hidden(car.position,planes):
			_hide(car)
		if not car.visible and _retry<=0:
			_spawn(car,at,planes,obstacles)
		if not car.visible:
			continue
		_select_model(car,pool.size()==4 or car.position.distance_squared_to(at)>45*45)
		_drive(car,dt,obstacles)
		var d := car.position.distance_squared_to(at)
		if d<nearest:
			second=first
			next=nearest
			first=car
			nearest=d
		elif d<next:
			second=car
			next=d
	if _retry<=0:
		_retry=.3
	_near.clear()
	for car in pool:
		var enabled := car==first or car==second
		var layer := 4 if enabled else 0
		if car.collision_layer!=layer:
			car.collision_layer=layer
			car.collision_mask = 1 | 4 | 8 if enabled else 0
		if enabled:
			_near.append(car)

func _physics_process(delta: float) -> void:
	if _game==null or _game.loading<1:
		return
	var actor: Node3D = _game.active_vehicle if _game.active_vehicle!=null else _game.player
	tick(delta,actor.global_position,_no_planes,
		_users.members(get_tree(), &"characters", _game.vehicles))
