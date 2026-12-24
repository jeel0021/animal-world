extends RefCounted
## One row per counter. Animal, work clips, action, rest in seconds, goods, open all night.
const DATA := {
	"chai_tapri": ["Macaque", ["sell", "talk"], "Drink", 15, "TeaGlass", false],
	"sweet_shop": ["Peahen", ["sell", "sweep"], "Eat", 20, "TiffinBox", false],
	"city_shops": ["Fox", ["sell", "phone"], "Dress", 5, "ShoppingBag", false],
	"garage": ["Rhino", ["repair", "talk"], "Repair", 25, "ShoppingBag", false],
	"FruitStand": ["Goat", ["sell", "talk"], "Eat", 18, "ShoppingBag", false],
	"pan_shop": ["Fox", ["sell", "phone"], "Eat", 16, "ShoppingBag", false],
	"juice_stall": ["Goat", ["sell", "talk"], "Drink", 12, "TeaGlass", false],
	"cafe": ["Peahen", ["sell", "sweep"], "Drink", 14, "TeaGlass", false],
	"pizza_shop": ["Buffalo", ["sell", "talk"], "Eat", 22, "TiffinBox", false],
	"burger_shop": ["Macaque", ["sell", "phone"], "Eat", 21, "TiffinBox", false],
	"dhaba": ["Buffalo", ["sell", "sweep"], "Eat", 24, "TiffinBox", true],
	"salon": ["Fox", ["talk", "sweep"], "Dress", 5, "ShoppingBag", false],
	"kirana": ["Goat", ["sell", "talk"], "Eat", 18, "ShoppingBag", false],
	"mart": ["Nilgai", ["sell", "phone"], "Drink", 16, "ShoppingBag", false],
	"medical_store": ["LangurNurse", ["talk", "phone"], "Heal", 45, "ShoppingBag", true],
	"mobile_shop": ["Macaque", ["phone", "sell"], "Dress", 8, "ShoppingBag", false],
	"petrol_pump": ["Rhino", ["talk", "sweep"], "Fuel", 30, "ShoppingBag", true],
	"tyre_shop": ["Buffalo", ["repair", "phone"], "Repair", 20, "ShoppingBag", false],
}
const TOOLS := {"repair": "ToolBag", "phone": "MobilePhone", "sweep": "Broom"}
const GOODS := {"TeaGlass": "Chai, please!", "TiffinBox": "One tiffin, please!", "ShoppingBag": "Thank you!"}
# Older buildings have no sockets. Positions relative to the front wall, facing +Z.
const OLD := {
	"chai_tapri": [Vector3(0, 0, -1.85), Vector3(0, 0, 0.85)],
	"sweet_shop": [Vector3(1.7, 0.18, -0.66), Vector3(1.7, 0, 0.93)],
	"garage": [Vector3(1.5, 0, -0.6), Vector3(1.5, 0, 1.45)],
	"city_shops": [Vector3(0, 0, 0.5), Vector3(0, 0, 1.8)],
}

class Counter:
	var kind: String
	var staff: Vector3
	var marker: Vector3
	var front: Vector3
	var side: Vector3
	var door: Vector3
	var exit: Vector3
	var keeper: CharacterBody3D
	var line: Array[CharacterBody3D] = []
	var served := false
	var talking_until := 0.0
	var leaving: CharacterBody3D
	var next := 0.0
	var ready := 0.0
	var change := 0.0

# Keep only immutable placement data and a cooldown on distant buildings.
# At High, sixteen awake people leave eleven counters after residents and a line.
const MAX_COUNTERS := 11
var _spare: Array[Counter] = []
var _cells := {}
var _sites := {}
var _sockets := {}
var open: Array[Counter] = []
var clock := 0.0
var service := preload("res://world/shop_service.gd").new()


func _init() -> void:
	for i in MAX_COUNTERS:
		_spare.append(Counter.new())


func _markers(kind: String) -> Array:
	if OLD.has(kind):
		return OLD[kind]
	if _sockets.has(kind):
		return _sockets[kind]
	if kind == "FruitStand":
		var box := preload("res://scripts/things.gd").mesh(kind).get_aabb()
		_sockets[kind] = [Vector3(0, 0, box.position.z - 0.5), Vector3(0, 0, box.end.z + 0.8)]
		return _sockets[kind]
	var path := "res://assets/%s/%s.glb" % [kind, kind.to_pascal_case()]
	_sockets[kind] = []
	if not ResourceLoader.exists(path):
		return []
	var scene := (load(path) as PackedScene).instantiate()
	var pair := {}
	for node: Node3D in scene.find_children("*", "Node3D", true, false):
		for role: String in ["keeper", "customer"]:
			if role in node.name.to_lower():
				var at := node.position
				var parent := node.get_parent()
				while parent != scene:
					at = parent.transform * at
					parent = parent.get_parent()
				pair[role] = at
	scene.free()
	if pair.size() == 2:
		_sockets[kind] = [pair.keeper, pair.customer]
	return _sockets[kind]


func _cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / 24), floori(p.z / 24))


func add(kind: String, spot: Transform3D) -> void:
	var pair := _markers(kind)
	if pair.is_empty():
		return
	var front: Vector3 = spot * pair[1]
	_sites[front] = [kind, spot * pair[0], spot.basis.z.normalized(), 0.0]
	var key := _cell(front)
	if not _cells.has(key):
		_cells[key] = PackedVector3Array()
	_cells[key].append(front)


func _near(at: Vector3, night: bool) -> Array[Vector3]:
	var found: Array[Vector3] = []
	var cell := _cell(at)
	for x in range(-1, 2):
		for z in range(-1, 2):
			for p: Vector3 in _cells.get(cell + Vector2i(x, z), PackedVector3Array()):
				if p.distance_squared_to(at) < 400 and (not night or DATA[_sites[p][0]][5]):
					found.append(p)
	found.sort_custom(func(a, b): return a.distance_squared_to(at) < b.distance_squared_to(at))
	return found


# The pavement can slope above the model's local floor outside its door.
func _feet(crowd: RefCounted, marker: Vector3) -> Vector3:
	crowd._floor.from = marker + Vector3.UP * 0.35
	crowd._floor.to = marker - Vector3.UP * 0.35
	var hit: Dictionary = crowd._space.intersect_ray(crowd._floor)
	return hit.position if hit and hit.normal.y > 0.85 else marker


func _staff(crowd: RefCounted, front: Vector3, budget: int) -> Counter:
	for shop in open:
		if shop.marker == front:
			return shop
	if _spare.is_empty() or budget <= 0:
		return null
	var row: Array = _sites[front]
	var customer := _feet(crowd, front)
	if not crowd._clear(customer):
		return null
	var staff := _feet(crowd, row[1])
	var keeper := _borrow(crowd, DATA[row[0]][0], staff, front, budget)
	if not keeper:
		return null
	var shop: Counter = _spare.pop_back()
	shop.kind = row[0]
	shop.staff = staff
	shop.door = row[2]
	shop.ready = row[3]
	shop.marker = front
	shop.front = customer
	shop.side = (front - shop.staff).cross(Vector3.UP).normalized()
	shop.keeper = keeper
	shop.change = 0
	shop.next = 0
	open.append(shop)
	return shop


func _borrow(crowd: RefCounted, who: String, at: Vector3, facing: Vector3, budget: int) -> CharacterBody3D:
	var pick: CharacterBody3D
	for body: CharacterBody3D in crowd.pool:
		if body.current_char == "LangurNurse" and who != body.current_char:
			continue
		if body.visible or body.hand == null or crowd._cost[body] > budget or body.current_char in ["Lion", "Lioness", "Wolf", "Langur"]:
			continue
		pick = body
		if who == "" or who == body.current_char:
			break
	if pick == null or not crowd._clear(at):
		return null
	pick.assigned = true
	pick.brave = false
	pick.rain = false
	pick.hand.carry("")
	crowd._place(pick, at, facing, "idle")
	return pick


func _release(crowd: RefCounted, body: CharacterBody3D) -> void:
	body.hand.restore()
	body.assigned = false
	if body.free_for_job():
		crowd._awake(body, false)


func _close(crowd: RefCounted, shop: Counter) -> void:
	if service.shop == shop:
		service.finish()
	for body in shop.line:
		_release(crowd, body)
	shop.line.clear()
	if shop.leaving:
		_release(crowd, shop.leaving)
		shop.leaving = null
	shop.served = false
	_release(crowd, shop.keeper)
	shop.keeper = null
	_sites[shop.marker][3] = shop.ready
	open.erase(shop)
	_spare.append(shop)


func tick(game: Node3D, slots: int, budget: int) -> void:
	var crowd: RefCounted = game.crowd
	var player: CharacterBody3D = game.player
	var at := player.global_position
	var near := _near(at, game.weather_mgr.current_mood == "night")
	# Allow room for the patrol and local residents. Mission contacts and reactions always win.
	slots -= 3
	var limit := maxi(1, slots - 2)  # Leave two places in line.
	budget -= 9000
	for body: CharacterBody3D in crowd.pool:
		if body.visible and not body.free_to_move():
			slots -= 1
			budget -= crowd._cost[body]
	for shop in open.duplicate():
		if shop.marker not in near or near.find(shop.marker) >= limit or slots < 0 or budget < 0:
			if shop.leaving and shop.leaving.free_for_job():
				slots += 1
				budget += crowd._cost[shop.leaving]
			for body: CharacterBody3D in shop.line + [shop.keeper]:
				if body.free_for_job():
					slots += 1
					budget += crowd._cost[body]
			_close(crowd, shop)
	var hired: bool = crowd._reserve
	for front: Vector3 in near.slice(0, limit):
		var before := open.size()
		var shop := _staff(crowd, front, budget if not hired and slots > 0 else 0)
		if not shop:
			continue
		hired = hired or before != open.size()
		var keeper := shop.keeper
		if service.shop == shop or not keeper.free_for_job():
			continue
		if at.distance_squared_to(shop.front) < 64 and (player.reactions.winding_up() or player.foe != null or player.reactions.rank == player.Reactions.Rank.HIT):
			keeper._feel(keeper.Mood.COWER, 5.0)
			continue
		if clock >= shop.change:
			var clip: String = DATA[shop.kind][1].pick_random()
			keeper.habit = clip if keeper.anim_player.has_animation(clip) else "talk"
			keeper.rest_clip = keeper.habit
			keeper.hand.carry(DATA[shop.kind][4] if clip == "sell" else TOOLS.get(clip, ""), clip)
			shop.change = clock + randf_range(4, 8)
		if shop.marker == near[0] and not hired and slots > 0 and shop.line.size() < 2 and clock >= shop.next:
			hired = _join(crowd, shop, at, budget)
		_serve(game, shop)


func _pavement(crowd: RefCounted, front: Vector3, way: Vector3) -> Vector3:
	for length in [3.5, 2.4]:
		var p: Vector3 = front + way * length
		crowd._floor.from = p + Vector3.UP * 0.8
		crowd._floor.to = p - Vector3.UP * 0.8
		var hit: Dictionary = crowd._space.intersect_ray(crowd._floor)
		if hit and hit.normal.y > 0.9 and crowd._clear(hit.position) and crowd.clear_way(front, hit.position):
			return hit.position
	return Vector3.INF


func _join(crowd: RefCounted, shop: Counter, at: Vector3, budget: int) -> bool:
	# Interior counters need a path through the doorway for both directions.
	var ways := [shop.side, -shop.side, shop.door, shop.door.rotated(Vector3.UP, 0.85), shop.door.rotated(Vector3.UP, -0.85)]
	for way: Vector3 in ways:
		if not shop.line.is_empty() and way != shop.side:
			break
		if way.dot(shop.staff - shop.front) > 0.5:
			continue
		var start := _pavement(crowd, shop.front, way)
		if start == Vector3.INF:
			continue
		if at.distance_to(start) < 0.9 or crowd.pool.any(func(p): return p.visible and p.global_position.distance_to(start) < 0.9):
			continue
		if shop.line.is_empty():
			shop.exit = Vector3.ZERO
			for out: Vector3 in ways:
				if out.dot(way) > 0.76 or out.dot(shop.staff - shop.front) > 0.5:
					continue
				var end := _pavement(crowd, shop.front, out)
				if end != Vector3.INF:
					shop.exit = end
					break
			if shop.exit == Vector3.ZERO:
				continue
		var body := _borrow(crowd, "", start, shop.front, budget)
		if body:
			shop.side = way
			shop.line.append(body)
			return true
	return false


func _serve(game: Node3D, shop: Counter) -> void:
	if shop.leaving and (clock >= shop.next or shop.leaving.global_position.distance_to(shop.front) > 3.5):
		shop.leaving.assigned = false
		shop.leaving = null
	for i in shop.line.size():
		var body := shop.line[i]
		if not body.free_for_job():
			continue
		body.home = shop.front + shop.side * i * 1.15
		body.home_yaw = shop.keeper.home_yaw + PI
		if i > 0 or shop.leaving or body.global_position.distance_to(shop.front) > 0.35:
			continue
		var item: String = DATA[shop.kind][4]
		if not shop.served:
			var word: String = DATA[shop.kind][2]
			if word in ["Eat", "Drink", "Repair"] or shop.kind == "salon":
				if service.shop:
					continue
				service.start(shop, body, word)
			else:
				body.rest_clip = "talk"
				body.hand.carry(item, "talk")
			shop.served = true
			shop.talking_until = clock + 0.9
			if game.missions.active.is_empty() and game.player.global_position.distance_to(shop.front) < 5:
				game.commands.say(GOODS[item], 1.4)
		elif clock >= shop.talking_until:
			shop.line.pop_front()
			shop.served = false
			body.rest_clip = "idle"
			body.home = shop.exit
			shop.leaving = body
			shop.next = clock + 5
		break


func _counter(game: Node3D) -> Counter:
	var player: CharacterBody3D = game.player
	if player.reactions.grit <= 0 or player.foe != null or not player.reactions.can_move():
		return null
	for shop in open:
		var row: Array = DATA[shop.kind]
		if clock < shop.ready or (not shop.keeper.free_for_job() and service.shop != shop) or (game.weather_mgr.current_mood == "night" and not row[5]):
			continue
		if shop.keeper.global_position.distance_to(shop.staff) > 0.6 or player.reactions.winding_up():
			continue
		var vehicle: CharacterBody3D = game.active_vehicle
		if row[2] in ["Repair", "Fuel"]:
			if vehicle == null:
				vehicle = game._nearest_vehicle(6)
			if vehicle == null or vehicle.patrolled or vehicle.velocity.length() > 1:
				continue
		elif vehicle != null:
			continue
		var at := player.global_position if game.active_vehicle == null else vehicle.global_position
		if at.distance_to(shop.front) < (2.0 if game.active_vehicle == null else 4.0) and (at - shop.staff).dot(shop.front - shop.staff) > 0:
			return shop
	return null


func action(game: Node3D) -> String:
	var shop := _counter(game)
	return DATA[shop.kind][2] if shop else ""


func use(game: Node3D, word: String) -> bool:
	var shop := _counter(game)
	if not shop or DATA[shop.kind][2] != word:
		return false
	shop.ready = clock + DATA[shop.kind][3]
	if word in ["Eat", "Drink", "Repair"] or shop.kind == "salon":
		service.start(shop, game.player, word, true)
	var health = game.player.reactions
	match word:
		"Eat", "Drink": health.grit = minf(health.tough, health.grit + (2 if word == "Eat" else 1))
		"Heal": health.grit = health.tough
		"Repair", "Fuel":
			var vehicle: CharacterBody3D = game.active_vehicle if game.active_vehicle else game._nearest_vehicle(6)
			if word == "Fuel":
				vehicle.fuel_left = 10
			else:
				service.bonnet(game, vehicle)
				vehicle.upgrades.heat = 0
				vehicle.upgrades.overheated = false
				vehicle.service_left = 20
		"Dress": return shop.kind != "salon"
	return false
