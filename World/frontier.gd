extends Node3D

# Integer world coordinates keep both sides of a chunk seam identical.
const SIZE := 32
const RADIUS := 4
const SOIL = preload("res://Kit/Scans/forest_floor.tres")
const BARK = preload("res://Kit/Scans/bark_willow.tres")
const STONE = preload("res://Kit/Scans/rock_face_03.tres")
const MESHES = [
 preload("res://Kit/env_ghats_Evergreen_01_LOD2.res"),
 preload("res://Kit/env_ghats_Bamboo_01_LOD2.res"),
 preload("res://Kit/prop_ghats_Fern_01_LOD1.res"),
 preload("res://Kit/prop_ghats_Boulder_01_LOD1.res")]
var valley := FastNoiseLite.new()
var hills := FastNoiseLite.new()
var climate := FastNoiseLite.new()
var loaded := {}
var pending: Array[Vector2i] = []
var center := Vector2i.MAX
var indices := PackedInt32Array()
@onready var player = $"../Player"
@onready var pool = $"../River/Pool"

func _ready():
 valley.frequency = .045
 hills.seed = 818
 hills.frequency = .009
 hills.fractal_octaves = 3
 climate.seed = 1207
 climate.frequency = .004
 climate.fractal_octaves = 2
 for z in SIZE:
  for x in SIZE:
   var i = z*(SIZE+1)+x
   indices.append_array(PackedInt32Array([i,i+1,i+SIZE+1,i+1,i+SIZE+2,i+SIZE+1]))
 pool.mesh = pool.mesh.duplicate()
 pool.mesh.size = Vector2(400,400)
 refresh(Vector2i.ZERO)

func elevation(x: float,z: float) -> float:
 var distance = maxf(absf(x),absf(z))
 var h := 0.0
 if distance < 92:
  var d = absf(x)-5.-1.4*sin(z*.24)-.7*sin(z*.51)
  h = clampf(d*.54,-1.5,2.)+maxf(d,0.)*(.17+.22*valley.get_noise_2d(x,z))
  h += smoothstep(11.,12.,-z)*5.5+smoothstep(32.,89.,-z)*(15.+6.*valley.get_noise_2d(x,z))
  # A gradual climb out of the hand-built valley replaces the steep outer banks.
  var grade = smoothstep(16.,36.,absf(x)) * smoothstep(-14.,0.,z)
  h = lerpf(h,5.+.055*absf(x)+1.6*sin(z*.12),grade)
  # Lower the station footing in the collision surface too.
  var edge = maxf(absf(x)-5.3,absf(z-21)-3.8)
  h -= (1.-smoothstep(0.,1.2,edge))*maxf(h+.18,0.)
  var landing = (1.-smoothstep(1.6,4.,absf(z-13.5)))*smoothstep(3.,6.,absf(x))*(1.-smoothstep(9.,17.,absf(x)))
  h = lerpf(h,.23,landing)
 if distance > 38:
  var wet = climate.get_noise_2d(x,z)
  var relief = hills.get_noise_2d(x,z)
  var far_h = 5.+wet*11.+relief*(9.+16.*smoothstep(.0,.7,wet))
  var channel = absf(x-32.*sin(z*.017)-14.*sin(z*.037))
  far_h = lerpf(-1.8,far_h,smoothstep(3.,23.,channel))
  h = lerpf(h,far_h,smoothstep(38.,92.,distance))
 var rest = maxf(absf(absf(x)-48.),absf(z-18.))
 if rest<8.:h=lerpf(8.,h,smoothstep(3.,8.,rest))
 return h

func _process(_dt):
 var pos = player.get_node("Explore").global_position
 var next = Vector2i(floori(pos.x/SIZE),floori(pos.z/SIZE))
 if next!=center:
  refresh(next)
 if not pending.is_empty():
  build(pending.pop_back())

func refresh(next: Vector2i):
 center = next
 pool.position = Vector3(center.x*SIZE,0,center.y*SIZE)
 pending.clear()
 for cell in loaded.keys():
  var delta = (cell-center).abs()
  if maxi(delta.x,delta.y)>RADIUS:
   loaded[cell].queue_free()
   loaded.erase(cell)
 for z in range(-RADIUS,RADIUS+1):
  for x in range(-RADIUS,RADIUS+1):
   var cell = center+Vector2i(x,z)
   if loaded.has(cell):continue
   if maxi(absi(x),absi(z))<=1:
    build(cell)
   else:
    pending.append(cell)
 pending.sort_custom(func(a,b):return a.distance_squared_to(center)>b.distance_squared_to(center))

func build(cell: Vector2i):
 var origin = Vector3(cell.x*SIZE,0,cell.y*SIZE)
 var tile = MeshInstance3D.new()
 tile.position = origin
 tile.name = "Ground_%d_%d" % [cell.x,cell.y]
 var vertices := PackedVector3Array()
 var normals := PackedVector3Array()
 var heights := PackedFloat32Array()
 for z in range(-1,SIZE+2):
  for x in range(-1,SIZE+2):
   heights.append(elevation(origin.x+x,origin.z+z))
 var stride = SIZE+3
 for z in SIZE+1:
  for x in SIZE+1:
   var i = (z+1)*stride+x+1
   vertices.append(Vector3(x,heights[i],z))
   normals.append(Vector3(heights[i-1]-heights[i+1],2,heights[i-stride]-heights[i+stride]).normalized())
 var arrays = []
 arrays.resize(Mesh.ARRAY_MAX)
 arrays[Mesh.ARRAY_VERTEX] = vertices
 arrays[Mesh.ARRAY_NORMAL] = normals
 arrays[Mesh.ARRAY_INDEX] = indices
 var mesh = ArrayMesh.new()
 mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
 tile.mesh = mesh
 tile.material_override = SOIL
 var body = StaticBody3D.new()
 var shape = CollisionShape3D.new()
 shape.shape = mesh.create_trimesh_shape()
 body.add_child(shape)
 tile.add_child(body)
 scatter(tile,cell,origin)
 if cell.y==0 and cell.x in [-2,1]:
  shelter(tile,Vector3(signi(cell.x)*48,8,18)-origin)
 add_child(tile)
 loaded[cell] = tile

func scatter(tile,cell,origin):
 var rng = RandomNumberGenerator.new()
 rng.seed = hash([cell.x,cell.y,447])
 var batches = [[],[],[],[]]
 for n in 132:
  var x = rng.randf_range(.5,31.5)
  var z = rng.randf_range(.5,31.5)
  var wx = origin.x+x
  var wz = origin.z+z
  var h = elevation(wx,wz)
  if h<.2 or (absf(wx)<10 and wz> -15 and wz<29):continue
  var trail=13.5+3.*sin(wx*.08)*smoothstep(14.,34.,absf(wx))
  if absf(wz-trail)<1.9 and absf(wx)<96:continue
  if absf(absf(wx)-48.)<4. and absf(wz-18.)<4.:continue
  var density = hills.get_noise_2d(wx*2,wz*2)
  var kind = 2 if n>=30 else (3 if n<6 else (1 if density>.32 else 0))
  if kind<2 and (density<-.22 or (absf(wx)<24 and absf(wz)<32)):continue
  var size = rng.randf_range(.42,.99) if kind<2 else rng.randf_range(.55,1.8)
  var pose = Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size),Vector3(x,h-(.34 if kind<2 else .12),z))
  batches[kind].append(pose)
  if kind==0:
   var trunk = CapsuleShape3D.new()
   trunk.radius=.26*size
   trunk.height=4.*size
   collider(tile.get_child(0),trunk,pose.origin+Vector3.UP*size*1.7)
 for kind in 4:
  if batches[kind].is_empty():continue
  var node = MultiMeshInstance3D.new()
  var mm = MultiMesh.new()
  mm.transform_format = MultiMesh.TRANSFORM_3D
  mm.mesh = MESHES[kind]
  mm.instance_count = batches[kind].size()
  for i in mm.instance_count:mm.set_instance_transform(i,batches[kind][i])
  node.multimesh = mm
  if kind==0:node.material_override = BARK
  if kind==3:node.material_override = STONE
  node.visibility_range_end = [134,98,42,70][kind]
  node.visibility_range_end_margin = 5
  tile.add_child(node)

func collider(body,shape,at):
 var hit = CollisionShape3D.new()
 hit.shape = shape
 hit.position = at
 body.add_child(hit)

func shelter(tile,at):
 var hut = Node3D.new()
 hut.name = "TrailShelter"
 hut.position = at
 tile.add_child(hut)
 var body = StaticBody3D.new()
 hut.add_child(body)
 for x in [-1.65,1.65]:
  for z in [-1.65,1.65]:
   var pillar = preload("res://Kit/PSX/pillar_1.glb").instantiate()
   pillar.position = Vector3(x,-.1,z)
   hut.add_child(pillar)
   var box = BoxShape3D.new()
   box.size = Vector3(.5,3.,.5)
   collider(body,box,Vector3(x,1.4,z))
 var roof = preload("res://Kit/PSX/floor_ceiling_2.glb").instantiate()
 roof.position.y = 2.9
 hut.add_child(roof)
 for z in [-1.7,1.7]:
  var beam = preload("res://Kit/PSX/beam_1.glb").instantiate()
  beam.position = Vector3(0,2.8,z)
  hut.add_child(beam)
 var lamp = preload("res://Kit/PSX/ceiling_lamp_1_on.glb").instantiate()
 lamp.position.y = 2.87
 hut.add_child(lamp)
 var glow = OmniLight3D.new()
 glow.position.y = 2.36
 glow.light_color = Color(1,.52,.21)
 glow.light_energy = 3.2
 glow.omni_range = 5.
 hut.add_child(glow)
 var crate = preload("res://Kit/PSX/wooden_crate_1.glb").instantiate()
 crate.position = Vector3(1.1,0,1.)
 hut.add_child(crate)
 var crate_box = BoxShape3D.new()
 crate_box.size = Vector3(.72,.36,.5)
 collider(body,crate_box,crate.position+Vector3.UP*.18)
