extends SceneTree
## godot --headless --path . --script scripts/world/check_signals.gd
const Traffic := preload("res://world/traffic.gd")
const Signals := preload("res://world/signals.gd")
const Lamps := preload("res://world/street_lights.gd")
const DT := .1

func _check_lamps(data: Dictionary) -> void:
	var plants := FileAccess.get_file_as_bytes("res://assets/island/things.bin").to_float32_array()
	var poles := 0
	for i in int(data.things):
		var kind: String = data.sorts[int(plants[i*6])]
		if not kind.trim_suffix("Far") in Signals.MODELS + ["StreetLamp","HighwayLamp","VillageLamp"]:
			continue
		assert(not data.tilt.has(str(i)) and not data.mark_pitch.has(str(i)))
		assert(plants[i*6+5]>0)
		poles+=1
	for up in [Vector3.UP,Vector3(.14,1,.2).normalized()]:
		var pool := Lamps.plane(Vector3.ZERO,up)
		assert(pool.basis.z.normalized().is_equal_approx(-up))
		assert(is_equal_approx(pool.origin.dot(up),.055))
	print("Level poles ",poles)

func _initialize() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/island/island.json"))
	_check_lamps(data)
	var traffic := Traffic.new()
	var signals := traffic.signals
	var plants := FileAccess.get_file_as_bytes("res://assets/island/things.bin").to_float32_array()
	signals.build(data,plants)
	assert(not signals.junctions.is_empty())
	var lit := {}
	for i in int(data.things):
		var k := i*6
		if data.sorts[int(plants[k])].trim_suffix("Far") in Signals.MODELS:
			var arm := signals.nearest(Vector3(plants[k+1],plants[k+2],plants[k+3]))
			assert(arm and arm.control=="Light" and signals.junctions.has(arm.junction))
			assert(arm.outward.dot(Vector3(sin(plants[k+4]),0,cos(plants[k+4])))>.95)
			lit[arm] = true
	var signs := {"StopSign":0,"GiveWay":0}
	for board: Array in data.boards:
		if signs.has(board[0]):
			var arm := signals.nearest(Vector3(board[1],board[2],board[3]),16)
			assert(arm and arm.control==board[0])
			signs[board[0]] += 1
	assert(signs.StopSign==4 and signs.GiveWay==31)
	print("Approach signs ",signs)
	assert(lit.size()==82)
	print("Distinct live signal approaches ",lit.size())
	var rural := signals.junctions.keys()
	var sample: Dictionary = data.junctions[rural[0]].duplicate(true)
	sample.town = false
	var test := {"junctions":[sample],"sorts":["TrafficLightFar"],"things":1,"roads":data.roads,"gap":data.gap}
	var probe := Signals.new()
	var post: Vector3 = signals.junctions[rural[0]][0].line
	probe.build(test,PackedFloat32Array([0,post.x,post.y,post.z,0,1]))
	assert(probe.junctions.has(0))
	test.things = 0
	var empty := Signals.new()
	empty.build(test,PackedFloat32Array())
	assert(empty.junctions.is_empty())
	traffic.read_lanes(data.lanes)
	var controls := {}
	for lane in traffic.lanes:
		controls[lane.control] = controls.get(lane.control,0)+1
	print("Baked traffic lanes ",controls)
	var checks := 0
	var longest := 0.0
	var crossed := 0
	var elapsed := 0
	var stripes := 0
	for id: int in signals.junctions:
		var arms: Array = signals.junctions[id]
		var lanes := traffic.lanes.filter(func(lane): return lane.junction==id)
		assert(not lanes.is_empty())
		for arm in arms:
			if arm.marked:
				stripes += 1
				assert(arm.ends.size()==2)
				assert(absf((arm.line-arm.ends[0]).dot(arm.outward)-2.06)<.35)
			if arm.control!="Light": continue
			var outside: Vector3 = arm.line + arm.outward
			var inside: Vector3 = arm.line - arm.outward
			signals.clock = fposmod(Signals.RED + .5 - arm.offset,Signals.CYCLE)
			assert(signals.ran_red(outside,inside))
			assert(not signals.ran_red(inside,outside))
			assert(signals.distance_to_stop(outside,-arm.outward)<1.01)
			signals.clock = fposmod(.5-arm.offset,Signals.CYCLE)
			assert(not signals.ran_red(outside,inside))
		signals.clock = 0
		for lane in lanes:
			assert(lane.offset >= 0)
			assert(absf(lane.run[lane.mouth]-lane.line-Signals.LINE)<.4)
		for j in 4:
			var car := Traffic.Car.new()
			car.lane = lanes[j%lanes.size()]
			car.distance = maxf(0,car.lane.run[car.lane.mouth]-20-9*(j/lanes.size()))
			while car.distance >= car.lane.run[car.segment+1]:
				car.segment+=1
			car.body = MeshInstance3D.new()
			car.add_child(car.body)
			car.wheels = MultiMesh.new()
			car.wheels.transform_format = MultiMesh.TRANSFORM_3D
			car.wheels.instance_count = 4
			car.collision_layer=0
			traffic.pool.append(car)
			traffic._pose(car,0)
		for frame in 6000:
			signals.tick(DT)
			var first: bool = signals.phase(arms[0].offset)<Signals.GREEN
			for i in arms.size():
				var same: bool = data.junctions[id].arms[i][0]==data.junctions[id].arms[0][0]
				var green: bool = signals.phase(arms[i].offset)<Signals.GREEN
				assert(first==green if same else not (first and green))
				assert(not signals.may_cross(arms[i]) or signals.phase(arms[i].offset)>=Signals.RED)
			var start := Time.get_ticks_usec()
			for car in traffic.pool:
				var lane := car.lane
				var before := car.distance
				traffic._drive(car,DT,[])
				longest = maxf(longest,car.wait)
				if car.wait>90:
					push_error("Queue at %s from %s" % [car.position,id])
					quit(1)
					return
				if lane.offset<0:
					continue
				var line := lane.line-car.half_size.z
				if before<=line and car.distance>line:
					assert(signals.phase(lane.offset)<Signals.GREEN)
					assert(lane.control!="StopSign" or car.stopped>=1.0)
					crossed+=1
				checks+=1
			elapsed += Time.get_ticks_usec()-start
		for car in traffic.pool:
			car.free()
		traffic.pool.clear()
		traffic._owners.clear()
	print("Junctions ",signals.junctions.size()," checks ",checks," crossed ",crossed," longest wait ",longest," zebras ",stripes," mean four-car step us ",elapsed/float(6000*signals.junctions.size()))
	traffic.free()
	quit()
