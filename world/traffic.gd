extends Node
## Cars travel along directed lane polylines. Each crossing has a single owner
## from the approach until the back wheels clear the exit.
const Signals := preload("res://world/signals.gd")
var _users := preload("res://scripts/road_users.gd").new()
var signals := Signals.new()
const Driver := preload("res://scripts/patrol.gd")
const FLEET := {
	"City": ["taxi", "bus", "taxi", "bus", "scooter", "van"],
	"Old City": ["scooter", "tempo", "taxi"],
	"Industry": ["truck", "tanker", "van", "scooter"],
	"Port": ["truck", "tempo", "tanker", "scooter"],
	"Farms": ["tractor", "tempo", "van", "scooter"],
	"Farmland": ["tractor", "tempo", "van", "scooter"],
	"Wetlands": ["tractor", "tempo", "scooter", "van"],
	"Airport": ["bus", "taxi", "van", "scooter"],
	"Beach": ["scooter", "taxi"],
	"Coast": ["van", "van", "bus", "taxi", "scooter"],
	"Hills": ["scooter", "van"],
	"Jungle": ["van", "tempo", "scooter"]
}
const Vehicles := preload("res://scripts/vehicles.gd")

class Model:
	var windows: ShaderMaterial
	var glass: ShaderMaterial
	var station: PackedScene
	var door: Vector3
	var shell: Mesh
	var distant: Mesh
	var tyres: Array[Mesh] = []
	var hubs: Array[Vector3] = []
	var steering: Array[bool] = []

class Lane:
	var points := PackedVector3Array()
	var run := PackedFloat32Array([0.0])
	var mouth: int
	var junction: int
	var next: int
	var zone: String
	var turn_limit := INF
	var offset := -1.0
	var line := 0.0
	var control := ""

class Car extends CharacterBody3D:
	var half_size := Vector3(.86,.85,1.84)
	var patrolled := false
	var parked := false
	var bay := -1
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
	var tyres: Array[MeshInstance3D] = []
	var wheels: MultiMesh  # Legacy fixture in check_signals.gd
	var model: Model
	var station: Node3D
	var glazing: MeshInstance3D
	var distant := true
	var steer := 0.0
	var body: MeshInstance3D
	var collider: CollisionShape3D
	var cruise := 10.0
	var gap := 3.0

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
var _wetlands := Vector3.ZERO

func build(game: Node, nearby: Array[CharacterBody3D]) -> void:
	_game = game
	_near = nearby
	signals = game.island.signals
	for place: Array in game.island.data.places:
		if place[0] == "Wetlands":
			_wetlands = Vector3(place[1],place[2],place[3])
	read_lanes(game.island.data.lanes,game.island.data.junctions)
	game.island.data.erase("lanes")
	var sets := {}
	for key: String in Vehicles.VEHICLES:
		var spec: Dictionary = Vehicles.VEHICLES[key]
		if not spec.has("part"):
			continue
		var path: String = "res://assets/" + spec.model
		if not sets.has(path):
			sets[path] = (load(path+".glb") as PackedScene).instantiate()
		register_model(key,sets[path],load(path+".tres"))
	for scene: Node in sets.values():
		scene.free()
	quality(game.weather_mgr.current_quality)
	game.weather_mgr.quality_changed.connect(quality)

# The scene contains eight sibling vehicles with repeated wheel names.
# Keep their own meshes and radii, including the tractor and trailer axles.
func register_model(key: String, scene: Node, paint: Material) -> void:
	var label: String = Vehicles.VEHICLES[key].part
	var root := scene.find_child(label, true, false)
	Vehicles.register_part(key,root)
	var model := Model.new()
	model.door = (root.get_node("Socket_Door") as Node3D).position
	model.shell = (root.get_node(label + "_Shell") as MeshInstance3D).mesh
	model.distant = (scene.find_child(label + "_Far", true, false) as MeshInstance3D).mesh
	for part: MeshInstance3D in root.find_children("Wheel_*", "MeshInstance3D", false, false):
		model.tyres.append(part.mesh)
		model.hubs.append(part.position)
		model.steering.append(str(part.name).begins_with("Wheel_F") and key != "scooter")
	assert(model.hubs.size() >= 2 and model.hubs.size() <= 6)
	for mesh: Mesh in model.tyres + [model.shell, model.distant]:
		mesh.surface_set_material(0, paint)
	# Keep the seat, controls and sockets for nearby moving vehicles only.
	# The shell and wheels already belong to the traffic pool.
	model.windows = Vehicles.windows(root,paint)
	model.glass = Vehicles.glazing(root)
	root.get_node(label+"_Shell").free()
	for wheel in root.find_children("Wheel_*","MeshInstance3D",false,false):
		wheel.free()
	for part: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		part.set_surface_override_material(0,paint)
	model.station = PackedScene.new()
	var result := model.station.pack(root)
	assert(result == OK)
	_models[key] = model

func _clear_driver(car: Car) -> void:
	if car.station != null:
		car.station.free()
		car.station = null
		car.body.material_override = null
	if car.glazing != null:
		car.glazing.free()
		car.glazing = null

func _seat_driver(car: Car) -> void:
	if car.parked or car.distant or car.model.station == null:
		return
	car.station = car.model.station.instantiate()
	car.body.add_child(car.station)
	car.body.material_override = car.model.windows
	if car.model.glass != null:
		car.glazing = Vehicles.add_glazing(car.body,car.model.glass)
	var actor := preload("res://scripts/heroes.gd").create("Macaque",true)
	car.station.get_node("Socket_Seat_Driver").add_child(actor)
	car.station.set_meta("vehicle_kind",car.kind)
	car.station.set_meta("ride",Vehicles.VEHICLES[car.kind].clip)
	actor.position.y = preload("res://scripts/heroes.gd").seat_height("Macaque",Vehicles.VEHICLES[car.kind].clip,car.kind)
	var contact := preload("res://scripts/contact.gd").new()
	actor.find_children("*","Skeleton3D",true,false)[0].add_child(contact)
	var turner := car.station.find_child("Socket_Grip_L").get_parent() as Node3D
	contact.hold(car.station,turner.basis)
	var motion := actor.get_node("Motion") as AnimationPlayer
	motion.play(Vehicles.VEHICLES[car.kind].clip)
	motion.advance(0)

func _select_model(car: Car, far: bool) -> void:
	var model: Model = _models[car.kind]
	if car.model == model and car.distant == far:
		return
	_clear_driver(car)
	car.model = model
	car.distant = far
	car.body.mesh = model.distant if far else model.shell
	_seat_driver(car)
	for i in car.tyres.size():
		var wheel := car.tyres[i]
		wheel.visible = not far and i < model.hubs.size()
		if wheel.visible:
			wheel.mesh = model.tyres[i]
			wheel.position = model.hubs[i]

func _roll(car: Car) -> void:
	if car.distant:
		return
	for i in car.model.hubs.size():
		var hub := car.model.hubs[i]
		var turn := car.steer if car.model.steering[i] else 0.0
		car.tyres[i].basis = Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, car.spin / hub.y)

func read_lanes(rows: Array, junctions: Array = []) -> void:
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
	if not junctions.is_empty():
		for lane in lanes:
			_measure_turn(lane,junctions[lane.junction])

# Limit the rigid body length by the swept kerb clearance, including the
# approach and departure overhangs. A point on the lane alone is insufficient.
func _measure_turn(lane: Lane, node: Dictionary) -> void:
	var exit := lanes[lane.next]
	var route := lane.points.slice(maxi(lane.mouth-4,0))
	route.append_array(exit.points.slice(1,5))
	var edges := PackedVector2Array()
	for arc: Array in node.arcs:
		for i in range(0,arc.size()-4,4):
			edges.append(Vector2(arc[i],arc[i+1]))
			edges.append(Vector2(arc[i+4],arc[i+5]))
	var centre := Vector2(node.pos[0],node.pos[1])
	var radius := float(node.radius)*.4
	for j in range(1,route.size()-2):
		var a := route[j]
		var b := route[j+1]
		var before := (b-route[j-1]).normalized()
		var after := (route[j+2]-a).normalized()
		var steps := ceili(a.distance_to(b)/.6)
		for k in steps:
			var t := float(k)/steps
			var pos := a.lerp(b,t)
			var dir := before.lerp(after,t)
			var local := Transform2D(Vector2(dir.x,dir.z).angle(),Vector2(pos.x,pos.z)).inverse()
			var island := local*centre
			var half := minf(5.45,lane.turn_limit*.5+.2)
			var box := Rect2(-half,-1.39,half*2,2.78)
			if radius>0 and island.distance_to(island.clamp(box.position,box.end)) < radius:
				lane.turn_limit = 4.32
				return
			for i in range(0,edges.size(),2):
				var u := local*edges[i]
				var v := local*edges[i+1]
				if minf(u.y,v.y)>1.39 or maxf(u.y,v.y)<-1.39:
					continue
				if minf(u.x,v.x)>half or maxf(u.x,v.x)<-half:
					continue
				var n := (v-u).orthogonal()
				if absf(n.dot(u)) <= half*absf(n.x)+1.39*absf(n.y):
					lane.turn_limit = 4.32
					return

func _long_route(lane: Lane, distance: float) -> bool:
	# Normally recycled off camera within 150 m. Check both sides of that range.
	var remaining := 320.0
	while lane.run[lane.mouth]-distance < remaining:
		if lane.turn_limit < 6.8:
			return false
		remaining -= lane.run[-1]-distance
		lane = lanes[lane.next]
		distance = 0.0
	return true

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
		car.collider = shape
		car.add_child(shape)
		car.body = MeshInstance3D.new()
		car.body.rotation.y = PI
		car.body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		car.add_child(car.body)
		for i in 6:
			var wheel := MeshInstance3D.new()
			wheel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			car.body.add_child(wheel)
			car.tyres.append(wheel)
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
	_clear_driver(car)
	car.model = null
	_owners.erase(car.owner_id)
	car.owner_id = -1
	car.visible = false
	car.parked = false
	car.bay = -1
	car.velocity = Vector3.ZERO
	car.collision_layer = 0
	car.collision_mask = 0

# Roadside placements borrow an available pool slot, never a ninth traffic body.
func park(kind: String, pose: Transform3D) -> Car:
	if not _models.has(kind):
		return null
	for car in pool:
		if not car.visible:
			_assign(car,kind)
			car.parked = true
			car.lane = null
			car.speed = 0
			car.wait = 0
			car.steer = 0
			car.body.rotation.z = 0
			car.global_transform = pose
			car.visible = true
			_select_model(car,true)
			car.reset_physics_interpolation()
			return car
	return null

func stopped_near(at: Vector3, reach: float) -> Car:
	var best: Car
	for car in pool:
		if car.visible and car.speed < .1 and car.model != null:
			var distance := at.distance_to(car.body.to_global(car.model.door))
			if distance < reach:
				reach = distance
				best = car
	return best

func release(car: Car) -> void:
	if car.bay >= 0:
		_taken[car.bay] = true
	_near.erase(car)
	_hide(car)

func _assign(car: Car, kind: String) -> void:
	car.kind = kind
	car.half_size = Vehicles.VEHICLES[kind].box * .5
	car.cruise = Vehicles.VEHICLES[kind].cruise
	car.gap = Vehicles.VEHICLES[kind].gap
	car.spin = 0.0
	var box := car.collider.shape as BoxShape3D
	box.size = car.half_size * 2.0 - Vector3(0,.15,0)
	car.collider.position.y = car.half_size.y + .075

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
			var wet := Vector2(p.x-_wetlands.x,p.z-_wetlands.y).length_squared() < _wetlands.z*_wetlands.z
			var fleet: Array = FLEET.get("Wetlands" if wet else lane.zone, FLEET.Coast)
			var kind: String = fleet[_rng.randi_range(0,fleet.size()-1)]
			if Vehicles.VEHICLES[kind].box.z>4.32 and not _long_route(lane,car.distance):
				kind = "van" if _rng.randf()<.5 else "scooter"
			_assign(car,kind)
			car.speed = minf(6.0,car.cruise)
			car.shoulder = 0.0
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
	car.spin += car.speed * dt
	car.steer = clampf(before.signed_angle_to(after,Vector3.UP),-.45,.45)

func _drive(car: Car, dt: float, obstacles: Array) -> void:
	var lane := car.lane
	var to_cross := lane.run[lane.mouth]-car.distance
	if car.owner_id>=0 and car.owner_id!=lane.junction and car.distance>maxf(6,car.half_size.z+1.5):
		_owners.erase(car.owner_id)
		car.owner_id=-1
	var room := 100.0
	# A player following a heavy vehicle can keep it alive beyond the spawn horizon.
	if car.half_size.z*2 > lane.turn_limit:
		room = maxf(0,to_cross-car.half_size.z-car.gap)
	if to_cross < 16 and car.owner_id!=lane.junction and car.half_size.z*2 <= lane.turn_limit:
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
			room = maxf(0,stop-.55) if controlled else maxf(0,to_cross-car.half_size.z-car.gap)
		elif not controlled:
			_owners[lane.junction] = car
			car.owner_id = lane.junction
	var forward := -car.basis.z
	for other in pool:
		if other==car or not other.visible:
			continue
		var gap := other.position-car.position
		if other.lane==lane and other.distance>car.distance:
			room=minf(room,other.distance-car.distance-car.half_size.z-other.half_size.z-car.gap)
		elif gap.length_squared()<324 and gap.dot(forward)>0 and absf(gap.dot(car.basis.x))<car.half_size.x+other.half_size.x+.35:
			room=minf(room,gap.dot(forward)-car.half_size.z-other.half_size.z-car.gap)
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
			room=minf(room,ahead-car.half_size.z-(other.half_size.z if vehicle else .4)-car.gap)
	# Only the two nearest cars sweep against scenery and loose objects.
	if car.collision_layer and car.test_move(car.global_transform,forward * maxf(.25,car.speed*dt)):
		room = 0.0
	var aim := lane.points[mini(car.segment+3,lane.points.size()-1)]-car.position
	var bend := forward.angle_to(aim)
	var speed := Driver.cruise_speed(car.cruise,bend)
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
		_game.audio_mgr.play(Vehicles.VEHICLES[car.kind].horn,car.global_position)
	# Reserve a controlled junction only when the bumper actually enters it.
	if (lane.offset >= 0 or lane.control == "StopSign") and car.owner_id < 0 and car.distance+car.speed*dt+car.half_size.z >= lane.line:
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

# Surveyed level pull-ins parallel to the frontage. Keep the door on the
# forecourt side. A taken bay stays empty until the player leaves the area.
const BAYS := [
	# Port warehouses and the service stop on the ring
	["truck", Vector3(-703.419,-.558,-179.748), -2.41909],
	["tanker", Vector3(-657.215,-.381,-90.952), -3.13762],
	# Airport terminal and cargo approach
	["bus", Vector3(-.7,1,550.5), -PI/2],
	["taxi", Vector3(79.4,1,550.5), -PI/2],
	["van", Vector3(-46,1,430.5), -PI/2],
	# Barn entrances
	["tractor", Vector3(-518.548,5.334,-16.432), 3.0892],
	["tempo", Vector3(-511.409,5.334,33.481), 3.15725],
	["tractor", Vector3(-461.176,5.172,184.227), 3.17581],
	# Grocer, beach and city shops, roadside cafes and service stops
	["scooter", Vector3(-244.934,3.293,-87.248), -.07592],
	["scooter", Vector3(974.302,.874,-130.383), -2.87174],
	["taxi", Vector3(628.619,6.903,218.533), -1.29834],
	["van", Vector3(624.066,10.874,713.243), -1.49469],
	["tempo", Vector3(746.434,15.15,-804.408), -2.46026],
	["van", Vector3(453.989,18.734,-932.742), -1.3221],
	["scooter", Vector3(699.235,8.884,-481.711), -.93451],
	["tempo", Vector3(-723.366,1.523,472.792), .53992],
	["van", Vector3(-769.979,2.47,227.316), -1.0228],
	["tempo", Vector3(-323.286,6.478,858.993), -1.34867],
]
var _taken := {}

func _parking(at: Vector3, planes: Array[Plane], obstacles: Array) -> void:
	var occupied := {}
	var spare: Car
	for car in pool:
		if car.parked:
			occupied[car.bay] = true
		elif not car.visible:
			spare = car
		elif spare == null and car.position.distance_squared_to(at)>6400 and _hidden(car.position,planes):
			spare = car
	for i in BAYS.size():
		var p: Vector3 = BAYS[i][1]
		var d := p.distance_squared_to(at)
		if d>22500:
			_taken.erase(i)
			continue
		if d>12100 or spare==null or occupied.has(i) or _taken.has(i) or occupied.size()>=2:
			continue
		var clear := true
		for other: Node3D in obstacles:
			if other.visible and other.global_position.distance_squared_to(p)<36:
				clear = false
		for car in pool:
			if car.visible and car.position.distance_squared_to(p)<100:
				clear = false
		if clear:
			if spare.visible:
				_hide(spare)
			var parked := park(BAYS[i][0],Transform3D(Basis(Vector3.UP,BAYS[i][2]),p))
			if parked != null:
				parked.bay = i
			return

func tick(dt: float, at: Vector3, planes: Array[Plane], obstacles: Array) -> void:
	signals.tick(dt)
	_retry-=dt
	if _retry<=0 and not _models.is_empty():
		_parking(at,planes,obstacles)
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
		if not car.parked:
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
		# At most two detailed vehicles. Drivers use the street mesh at this distance only.
		if car.visible:
			_select_model(car, pool.size()==4 or not enabled or car.position.distance_squared_to(at)>45*45)
			_roll(car)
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
