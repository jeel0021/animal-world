extends RefCounted
## One opaque surface. RGB carries signed depth, inland water and aeration.
## Join rows using the next X on either side. This lets deep water skip
## samples without cracks or a second overlapping plane at the horizon.

var points := PackedVector3Array()
var colors := PackedColorArray()
var uv := PackedVector2Array()
var indices := PackedInt32Array()


func _row(first: int, middle: int) -> void:
	var a := first
	var b := middle
	while a+1<middle or b+1<points.size():
		indices.append(a)
		indices.append(b)
		if b+1 == points.size() or (a+1<middle and points[a+1].x<=points[b+1].x):
			a += 1
			indices.append(a)
		else:
			b += 1
			indices.append(b)


func _point(p: Vector3, depth: float, inland: float, foam := 0.0, along := Vector2.ZERO) -> void:
	points.append(p)
	colors.append(Color(clampf(.25+depth/8.0,0,1),inland,foam,0))
	uv.append(along)

func _terrain(grid: PackedFloat32Array, w: int, h: int, start: Vector2, step: float, x: float, z: float) -> float:
	var u := clampf((x-start.x)/step,0.0,w-1.001)
	var v := clampf((z-start.y)/step,0.0,h-1.001)
	var i := int(u)
	var j := int(v)
	u -= i
	v -= j
	var at := j*w+i
	if u+v<1.0:
		return grid[at]+(grid[at+1]-grid[at])*u+(grid[at+w]-grid[at])*v
	var far := grid[at+w+1]
	return far+(grid[at+w]-far)*(1.0-u)+(grid[at+1]-far)*(1.0-v)




func build(grid: PackedFloat32Array, types: PackedByteArray, data: Dictionary) -> ArrayMesh:
	var w := int(data.size[0])
	var h := int(data.size[1])
	var step := float(data.step)
	var sea := float(data.sea)
	var lake := float(data.lake)
	var start := Vector2(data.origin[0],data.origin[1])
	var previous := 0
	var low := Vector2i(data.lake_bounds[1],data.lake_bounds[0])
	var high := Vector2i(data.lake_bounds[3],data.lake_bounds[2])
	var rows := Marshalls.base64_to_raw(data.water_rows)
	var lily := int(data.surfaces.find("lily"))
	var cursor := 0
	for j in range(-1,h+1):
		var first := points.size()
		var z := start.y+j*step
		if j<0 or j>=h:
			z = -6000.0 if j<0 else 6000.0
		_point(Vector3(-6000,sea,z),6,0)
		if j>=0 and j<h:
			var i := -1
			while rows[cursor]:
				i += rows[cursor]
				cursor += 1
				var depth := sea-grid[j*w+i]
				var x := start.x+i*step
				var calm := smoothstep(0.0,90.0,x+780)*smoothstep(0.0,80.0,-170-x)*smoothstep(0.0,90.0,z-180)*smoothstep(0.0,80.0,760-z)
				var pool := 1.0 if (types[j*w+i] & 127) == lily else 0.0
				_point(Vector3(x,sea,z),depth,calm,0.0,Vector2(pool,0))
				colors[-1].a = calm
			cursor += 1
		_point(Vector3(6000,sea,z),6,0)
		if first>0:
			_row(previous,first)
		previous = first
	# The lake mask extends up the banks. Never extend the lake across
	# the dam. Use the same diagonal as the terrain at the shore.
	var base := points.size()
	var stride := high.x-low.x+1
	for j in range(low.y,high.y+1):
		for i in range(low.x,high.x+1):
			var index := j*w+i
			var k := points.size()
			_point(Vector3(start.x+i*step,lake,start.y+j*step),lake-grid[index],1)
			if k<base+stride or i==low.x or types[index]<128 or types[index-1]<128 or types[index-w]<128 or types[index-w-1]<128:
				continue
			indices.append_array(PackedInt32Array([k-stride-1,k-stride,k-1,k-1,k-stride,k]))
	var froth := 0.0
	var run := 0.0
	var last := Vector3.INF
	var previous_point := Vector3.INF
	for river_index in data.rivers.size():
		var river: Dictionary = data.rivers[river_index]
		var line := PackedVector3Array()
		for i in range(0,river.line.size(),3):
			line.append(Vector3(river.line[i],river.line[i+1],river.line[i+2]))
		var begins := line[0]!=last
		var ends := true
		var next := line[-1]
		if river_index+1<data.rivers.size():
			var following: Array = data.rivers[river_index+1].line
			ends = line[-1]!=Vector3(following[0],following[1],following[2])
			if not ends:
				next = Vector3(following[3],following[4],following[5])
		if begins:
			froth = 1.0 if river.get("spill",false) else 0.0
			run = 0.0
		for i in line.size():
			var to := line[i+1] if i+1<line.size() else next
			var from := line[maxi(i-1,0)] if i or begins else previous_point
			var way := (to-from).normalized()
			var side := Vector3(-way.z,0,way.x).normalized()
			if i:
				var length := line[i].distance_to(line[i-1])
				run += length
				froth = maxf(0,froth-length/30.0)
			var drop := smoothstep(.12,.54,-way.y)
			froth = maxf(froth,drop)
			var k := points.size()
			# Adjacent pool strips share both bank vertices at the join.
			var width := float(river.wide)
			if i == 0 and not begins:
				width = (width + float(data.rivers[river_index - 1].wide)) * .5
			elif i == line.size() - 1 and not ends:
				width = (width + float(data.rivers[river_index + 1].wide)) * .5
			for q: float in [-.5,-.38,0.0,.38,.5]:
				var edge_wobble := (0.22 * sin(run * 0.83 + q * 7.0) + 0.12 * sin(run * 1.71 - q * 11.0)) * smoothstep(0.15,0.55,drop)
				var across := q*width + signf(q) * edge_wobble * smoothstep(.38,.5,absf(q))
				if begins and not river.get("spill",false):
					across *= lerpf(.12,1.0,smoothstep(0,3,i))
				if ends and line[-1].y<lake:
					across *= lerpf(.12,1.0,smoothstep(0,4,line.size()-1-i))
				var p := line[i]+side*across
				if absf(q) > .38 and drop < .4:
					# Set the quiet-water rim onto the actual bank. The inner
					# rows keep the water level and conceal this narrow slope.
					var ground := _terrain(grid,w,h,start,step,p.x,p.z)
					p.y = lerpf(p.y,minf(p.y,ground+.08),1.0-smoothstep(.12,.4,drop))
				# Falls cross open air between their lip and foot. The terrain
				# builder carves the bed; forcing these vertices under the
				# cliff was making isolated white triangles in the rock.
				# The last pool empties onto the lake. Avoid a coplanar patch.
				if absf(p.y-lake)<.08:
					p.y = lake+.08
				_point(p,1.8,1,froth,Vector2(across,run))
				colors[-1].a = drop
			if i:
				for n in 4:
					indices.append_array(PackedInt32Array([k-5+n,k-4+n,k+n,k-4+n,k+1+n,k+n]))
		previous_point = line[-2]
		last = line[-1]
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh
