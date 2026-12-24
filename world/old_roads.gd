extends RefCounted
## The two ribbons omitted from the baked roads. Along increases south or east.
## Across follows the same left normal as Island._lay, west or south.

const HEIGHT := 0.02
const WALK := 0.12
const RAMP := 1.5
const CROSS := Vector2(40, -20)


static func taper(z: float) -> float:
	return clampf((absf(z) - 126.0) / 18.0, 0.0, 1.0)


static func half_width(main: bool, along: float) -> float:
	return 6.0 - 2.0 * taper(along) if main else 4.0


static func pavement(main: bool, along: float) -> float:
	# Finish before the shop sills at x=32.4 and 47.6.
	if not main:
		return 2.25
	var widen := clampf(maxf(along - 30.0, -92.0 - along) / 4.0, 0.0, 1.0)
	return lerpf(1.35, 2.25, widen)


static func opening(main: bool, side: float) -> Vector2:
	if main:
		# The passage north of the square's garage row.
		return Vector2(-10, -4) if side > 0 else Vector2.INF
	return Vector2(-22, 22) if side > 0 else Vector2(-6.4, 6.4)


static func rise(main: bool, along: float, side: float) -> float:
	var gap := opening(main, side)
	var clear := maxf(gap.x - along, along - gap.y)
	# End the banks outside the other road's pavement and lower both
	# sides at each zebra. The cross street occupies the full opening.
	var corner := absf(along - (CROSS.y if main else CROSS.x)) - (6.6 if main else 7.6)
	return clampf(minf(clear, corner) / RAMP, 0.0, 1.0)


## Height under a prop or a pedestrian at build time.
static func foot(x: float, z: float) -> float:
	for main: bool in [true, false]:
		var along := z if main else x
		var across := CROSS.x - x if main else z - CROSS.y
		var out := absf(across) - half_width(main, along)
		if out < 0 or out > pavement(main, along):
			continue
		var up := rise(main, along, signf(across))
		if up > 0:
			return HEIGHT + WALK * up * minf(1.0, out / 0.12)
	return 0.0


static func build(island: Node3D) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for road: Dictionary in island.data.roads:
		if road.name in ["north_south", "west_east"]:
			_ribbon(island, tool, road)
	return tool.commit()


static func _ribbon(island: Node3D, tool: SurfaceTool, road: Dictionary) -> void:
	var main: bool = road.name == "north_south"
	var axis := Vector3.BACK if main else Vector3.RIGHT
	var normal := Vector3.LEFT if main else Vector3.BACK
	var origin := Vector3(CROSS.x, HEIGHT, 0) if main else Vector3(0, HEIGHT, CROSS.y)
	var centre := CROSS.y if main else CROSS.x
	var radius := 4.0 if main else 6.0
	var first := int(road.skip.min())
	var last := int(road.skip.max())
	var coord := 2 if main else 0
	var start := float(road.line[first * 5 + coord])
	var finish := float(road.line[last * 5 + coord])
	var cuts := [start, finish, centre - radius, centre + radius]
	var circles := []
	var stripes := []
	for junction: Dictionary in island.data.junctions:
		if junction.radius < 12 or absf(junction.pos[0]) > 150 or absf(junction.pos[1]) > 150:
			continue
		var mouths := []
		for arm: Array in junction.arms:
			if arm[0] != road.name:
				continue
			var along: float = road.line[int(arm[1]) * 5 + coord]
			var exit_: float = along + 4.0 * arm[2]
			mouths.append(along)
			cuts.append_array([along, exit_])
			stripes.append(Vector2(minf(along,exit_), maxf(along,exit_)))
		if mouths.size() == 2:
			circles.append(Vector2(mouths.min(), mouths.max()))
	if main:
		cuts.append_array([-144.0, -126.0, -96.0, -92.0, 30.0, 34.0, 126.0, 144.0])
	for side: float in [-1.0, 1.0]:
		var corner := centre + side * (6.6 if main else 7.6)
		cuts.append_array([corner, corner + side * RAMP, centre + side * (radius + 4), centre + side * (radius + 8)])
		var gap := opening(main, side)
		if gap != Vector2.INF:
			cuts.append_array([gap.x - RAMP, gap.x, gap.y, gap.y + RAMP])
	cuts.sort()
	for i in range(1, cuts.size()):
		var a: float = cuts[i - 1]
		var b: float = cuts[i]
		var mid := (a + b) * 0.5
		var distance := absf(mid - centre) - radius
		if mid < start or mid > finish:
			continue
		var circle := false
		for span: Vector2 in circles:
			circle = circle or (mid > span.x and mid < span.y)
		if circle:
			continue
		if not main and distance < 0:
			continue  # only Main road fills the junction
		var paint := 42.0
		if distance < 0 or (distance >= 4 and distance < 8):
			paint = 8.0
		var stripe_start := 0.0
		for span: Vector2 in stripes:
			if mid >= span.x and mid < span.y:
				paint = 43.0
				stripe_start = span.x
				break
		var ends := []
		for along: float in [a, b]:
			var run := lerpf(first, last, inverse_lerp(start, finish, along)) * float(island.data.gap)
			var half := half_width(main, along)
			ends.append([origin + axis * along, half, run, along])
		for k: int in [0, 1, 2, 1, 3, 2]:
			var end: Array = ends[k / 2]
			var across: float = end[1] * (-1 if k % 2 == 0 else 1)
			var uv := Vector2(across, end[2])
			if paint == 43.0:
				# Road.gdshader reverses the four-metre interval for kind 34.
				uv.y = end[3] - stripe_start
			island._corner(tool, end[0] + normal * across, uv, Vector2(end[1] * 2, paint), Vector3.UP)
		for side: float in [-1.0, 1.0]:
			if rise(main, mid, side) == 0.0:
				continue
			var bank := []
			for end: Array in ends:
				var out := normal * side
				var kerb: Vector3 = end[0] + out * end[1]
				var width := pavement(main, end[3])
				var up := rise(main, end[3], side)
				var toe := 0.0
				if end[3] == start or end[3] == finish:
					var sample := first if end[3] == start else last
					toe = road.line[5 * sample + (3 if side < 0 else 4)]
				bank.append([kerb, out, end[2], toe, toe, false, 682, up, width, width + (0.25 if width < 2.25 else 0.35)])
			island._bank(tool, bank, 0.0, 1)
