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
const GROVE = [
 preload("res://Kit/Canopy/tree_01_umbrella_canopy.glb"),
 preload("res://Kit/Canopy/tree_08_columnar_green.glb"),
 preload("res://Kit/Canopy/tree_09_round_green.glb"),
 preload("res://Kit/Canopy/tree_12_oak_green.glb")]
const FAR_GROVE = [
 preload("res://Kit/Canopy/far_tree_01_umbrella_canopy.glb"),
 preload("res://Kit/Canopy/far_tree_08_columnar_green.glb"),
 preload("res://Kit/Canopy/far_tree_09_round_green.glb"),
 preload("res://Kit/Canopy/far_tree_12_oak_green.glb")]
const LOD_NEAR = [
 preload("res://Kit/Canopy/lod/tree_01_umbrella_canopy_near.glb"),
 preload("res://Kit/Canopy/lod/tree_08_columnar_green_near.glb"),
 preload("res://Kit/Canopy/lod/tree_09_round_green_near.glb"),
 preload("res://Kit/Canopy/lod/tree_12_oak_green_near.glb")]
const LOD_MID = [
 preload("res://Kit/Canopy/lod/tree_01_umbrella_canopy_mid.glb"),
 preload("res://Kit/Canopy/lod/tree_08_columnar_green_mid.glb"),
 preload("res://Kit/Canopy/lod/tree_09_round_green_mid.glb"),
 preload("res://Kit/Canopy/lod/tree_12_oak_green_mid.glb")]
const LOD_FAR = [
 preload("res://Kit/Canopy/lod/tree_01_umbrella_canopy_far.glb"),
 preload("res://Kit/Canopy/lod/tree_08_columnar_green_far.glb"),
 preload("res://Kit/Canopy/lod/tree_09_round_green_far.glb"),
 preload("res://Kit/Canopy/lod/tree_12_oak_green_far.glb")]
const LITTER = [
 preload("res://Kit/Grove/RockMossy.glb"),
 preload("res://Kit/Grove/TreeStump.glb"),
 preload("res://Kit/Grove/FallenLog.glb")]
var distant: Array[Mesh] = []
var lod_near_meshes: Array[Mesh] = []
var lod_mid_meshes: Array[Mesh] = []
var lod_far_meshes: Array[Mesh] = []
const RANGE = [134,98,42,70,127,127,107,85,57,57,64,49,57,32]
var vegetation: Array[Mesh] = []
var valley := FastNoiseLite.new()
var hills := FastNoiseLite.new()
var climate := FastNoiseLite.new()
var loaded := {}
var pending: Array[Vector2i] = []
var center := Vector2i.MAX
var indices := PackedInt32Array()
@onready var eye = $"../Player/Explore"
@onready var pool = $"../River/Pool"

func _ready():
 prepare_grove()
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
 # Rounded moat island, continuous with the river water plane at y=0.
 var r = moat_distance(x,z)
 if r<44.:
  var bank = 1.2-3.25*smoothstep(17.,21.,r)+3.25*smoothstep(25.,29.,r)
  h = lerpf(bank,h,smoothstep(31.,44.,r))
 if x>50. and x<74.:
  var slope = lerpf(8.,1.2,smoothstep(50.,74.,x))
  var offset = absf(z-trail_z(x))
  h = lerpf(h,slope,smoothstep(50.,55.,x)*(1.-smoothstep(3.,10.,offset)))
 return h

func moat_distance(x:float,z:float) -> float:
 var q = Vector2(absf(x-104.),absf(z-13.5))-Vector2(13.,13.)
 return q.max(Vector2.ZERO).length()+minf(maxf(q.x,q.y),0.)+13.

func trail_z(x:float) -> float:
 return 13.5+3.*sin(x*.08)*smoothstep(14.,34.,absf(x))*(1.-smoothstep(53.,72.,x))

func _process(_dt):
 var pos = eye.global_position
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
 var stride: int = SIZE+3
 var vertices := PackedVector3Array()
 var normals := PackedVector3Array()
 var heights := PackedFloat32Array()
 var map_heights := PackedFloat32Array()
 var grid_w: int = SIZE+1
 heights.resize(stride*stride)
 vertices.resize(grid_w*grid_w)
 normals.resize(grid_w*grid_w)
 map_heights.resize(grid_w*grid_w)
 for z in range(-1,SIZE+2):
  var row: int = (z+1)*stride
  for x in range(-1,SIZE+2):
   heights[row+x+1] = elevation(origin.x+x,origin.z+z)
 for z in grid_w:
  var h_row: int = (z+1)*stride
  var out_row: int = z*grid_w
  for x in grid_w:
   var i = h_row+x+1
   var h_val = heights[i]
   var out_i = out_row+x
   map_heights[out_i] = h_val
   vertices[out_i] = Vector3(x,h_val,z)
   normals[out_i] = Vector3(heights[i-1]-heights[i+1],2,heights[i-stride]-heights[i+stride]).normalized()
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
 var height_shape = HeightMapShape3D.new()
 height_shape.map_width = grid_w
 height_shape.map_depth = grid_w
 height_shape.map_data = map_heights
 shape.shape = height_shape
 shape.position = Vector3(SIZE*.5,0.,SIZE*.5)
 body.add_child(shape)
 tile.add_child(body)
 scatter(tile,cell,origin)
 if cell.y==0 and cell.x in [-2,1]:
  shelter(tile,Vector3(signi(cell.x)*48,8,18)-origin)
 add_child(tile)
 loaded[cell] = tile

func mesh_of(scene: PackedScene) -> Mesh:
 var source = scene.instantiate()
 var mesh = source.find_children("*","MeshInstance3D")[0].mesh
 source.free()
 return mesh

func prepare_grove():
 vegetation.assign(MESHES)
 for i in GROVE.size():
  var mesh = mesh_of(GROVE[i]).duplicate()
  var bark_and_leaves = mesh.surface_get_material(0).duplicate()
  bark_and_leaves.albedo_color = Color(.66,.74,.61)
  bark_and_leaves.metallic_specular = .13
  bark_and_leaves.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
  mesh.surface_set_material(0,bark_and_leaves)
  var far_mesh = mesh_of(FAR_GROVE[i]).duplicate()
  far_mesh.surface_set_material(0,mesh.surface_get_material(0))
  var near_lod = mesh_of(LOD_NEAR[i]).duplicate()
  near_lod.surface_set_material(0,mesh.surface_get_material(0))
  var mid_lod = mesh_of(LOD_MID[i]).duplicate()
  mid_lod.surface_set_material(0,mesh.surface_get_material(0))
  var far_lod = mesh_of(LOD_FAR[i]).duplicate()
  far_lod.surface_set_material(0,mesh.surface_get_material(0))
  vegetation.append(mesh)
  distant.append(far_mesh)
  lod_near_meshes.append(near_lod)
  lod_mid_meshes.append(mid_lod)
  lod_far_meshes.append(far_lod)
 vegetation.append(rosette(11,1.1))
 vegetation.append(rosette(16,.65))
 for prop in LITTER:vegetation.append(mesh_of(prop))
 vegetation.append(grass_patch())

func scatter(tile,cell,origin):
 var rng = RandomNumberGenerator.new()
 rng.seed = hash([cell.x,cell.y,447])
 var batches = []
 for mesh in vegetation:batches.append([])
 for n in 132:
  var x = rng.randf_range(.5,31.5)
  var z = rng.randf_range(.5,31.5)
  var wx = origin.x+x
  var wz = origin.z+z
  var h = elevation(wx,wz)
  if moat_distance(wx,wz)<30. or (wx>55 and wx<80 and absf(wz-13.5)<5.):continue
  if h<.2 or (absf(wx)<10 and wz> -15 and wz<29):continue
  var trail=trail_z(wx)
  if absf(wz-trail)<1.9 and absf(wx)<96:continue
  if absf(absf(wx)-48.)<4. and absf(wz-18.)<4.:continue
  var density = hills.get_noise_2d(wx*2,wz*2)
  var kind = 2 if n>=30 else (3 if n<6 else (1 if density>.32 else 0))
  if kind<2 and (density<-.22 or (absf(wx)<24 and absf(wz)<32)):continue
  var size = rng.randf_range(.42,.99) if kind<2 else rng.randf_range(.55,1.8)
  var angle = rng.randf()*TAU
  # Derive variety without consuming extra draws from the placement generator.
  var variant = hash(Vector3i(cell.x,n,cell.y))%100
  var sink = .12
  var trunk_height = 0.
  if kind==0:
   if variant<65:
    kind = 4+variant%4
   trunk_height = size*3.
   sink = .28
  elif kind==1:
   sink = .34
  elif kind==3:
   kind = 10 if variant<60 else 3
   sink = size*.17
  elif kind==2:
   if variant<47:
    kind = 8+variant%2
    size *= .84
    sink = .09
   elif variant<54:
    kind = 10
    sink = size*.16
   elif variant<59:
    kind = 11 if variant%2 else 12
    sink = .065
  var basis = Basis(Vector3.UP,angle)
  if kind>=10:
   # Lay fallen timber along the local slope instead of balancing on its pivot.
   var normal = Vector3(elevation(wx-.5,wz)-elevation(wx+.5,wz),1.,elevation(wx,wz-.5)-elevation(wx,wz+.5)).normalized()
   if normal.y<.8:continue
   basis = Basis(Quaternion(Vector3.UP,normal))*basis
  var pose = Transform3D(basis.scaled(Vector3.ONE*size),Vector3(x,h-sink,z))
  if kind>=4 and kind<=7:
   var height = size*12.
   pose.basis = basis.scaled(Vector3.ONE*height)
   pose.origin.y += height*.50
  batches[kind].append(pose)
  if trunk_height>0.:
   var trunk = CapsuleShape3D.new()
   trunk.radius=.23*size
   trunk.height=trunk_height
   collider(tile.get_child(0),trunk,Vector3(x,h+trunk_height*.45,z))
 # Frame the two landings and mark the turn near each shelter.
 if cell.y==0 and cell.x in [-2,-1,0,1]:
  var side = -1 if cell.x<0 else 1
  var grove = [[10.8,16.76,9.6,4],[13.7,9.9,8.7,7],[21.8,17.7,10.7,6]] if cell.x in [-1,0] else [[39.3,19.2,9.,7],[44.2,7.2,11.,4],[54.6,17.8,8.,6]]
  for entry in grove:
   var wx = side*entry[0]
   var z = entry[1]
   var base = Vector3(wx-origin.x,elevation(wx,z)-.38,z)
   var pose = Transform3D(Basis(Vector3.UP,wx).scaled(Vector3.ONE*entry[2]),base+Vector3.UP*entry[2]*.5)
   batches[entry[3]].append(pose)
   var trunk = CapsuleShape3D.new()
   trunk.radius = .31
   trunk.height = 3.
   collider(tile.get_child(0),trunk,base+Vector3.UP*1.5)
 # Low tufts, shrubs and fallen wood follow the trail without covering the walking line.
 if cell.y==0 and absi(cell.x)<=3:
  for i in 250:
   var x = rng.randf_range(.1,31.9)
   var wx = origin.x+x
   if wx>73.:continue
   if absf(wx)<7.6 or absf(wx)>95.:continue
   var side = -1. if i%2 else 1.
   var trail = trail_z(wx)
   var z = trail+side*rng.randf_range(1.1,3.7)
   if absf(absf(wx)-48.)<2.5 and absf(z-18.)<2.5:continue
   var h = elevation(wx,z)
   if h<.18:continue
   var kind = 13
   var size = rng.randf_range(.48,1.32)
   if i%9==0 and absf(z-trail)>2.:
    kind = 8+i%2
    size *= .78
   elif i%33==0:
    kind = 10
    size *= .72
   var basis = Basis(Vector3.UP,rng.randf()*TAU)
   var sink = .085
   if kind==10:
    var normal = Vector3(elevation(wx-.5,z)-elevation(wx+.5,z),1.,elevation(wx,z-.5)-elevation(wx,z+.5)).normalized()
    basis = Basis(Quaternion(Vector3.UP,normal))*basis
    sink = size*.29
   batches[kind].append(Transform3D(basis.scaled(Vector3.ONE*size),Vector3(x,h-sink,z)))
 # Vegetation and boulders on the two lips of the moat.
 if cell.x in [2,3,4] and cell.y in [-1,0,1]:
  for i in 720:
   var x = rng.randf_range(0.,32.)
   var z = rng.randf_range(0.,32.)
   var wx = x+origin.x
   var wz = z+origin.z
   var r = moat_distance(wx,wz)
   if not (r>16.3 and r<18.9 or r>27.1 and r<29.9):continue
   if wx<105 and absf(wz-13.5)<2.6:continue
   var kind = [13,13,8,9,10,2,13,3][i%8]
   var size = rng.randf_range(.64,1.55)
   var h = elevation(wx,wz)
   var basis = Basis(Vector3.UP,rng.randf()*TAU)
   batches[kind].append(Transform3D(basis.scaled(Vector3.ONE*size),Vector3(x,h-.14,z)))
 var canopy = null
 for kind in batches.size():
  if batches[kind].is_empty():continue
  if kind in [4,5,6,7]:
   if canopy == null:
    canopy = preload("res://World/canopy_batch.gd").new()
    canopy.mirror_camera = $"../Atmosphere".mirror
    canopy.quality_node = get_node_or_null("../Quality")
    tile.add_child(canopy)
   var sp = kind - 4
   canopy.add_species(batches[kind],vegetation[kind],distant[sp],lod_near_meshes[sp],lod_mid_meshes[sp],lod_far_meshes[sp])
   continue
  var node = MultiMeshInstance3D.new()
  var mm = MultiMesh.new()
  mm.transform_format = MultiMesh.TRANSFORM_3D
  mm.mesh = vegetation[kind]
  mm.instance_count = batches[kind].size()
  for i in mm.instance_count:mm.set_instance_transform(i,batches[kind][i])
  node.multimesh = mm
  if kind==0:node.material_override = BARK
  if kind in [3,10]:node.material_override = STONE
  if kind in [11,12]:node.material_override = BARK
  if kind==13:node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  node.visibility_range_end = RANGE[kind]
  node.visibility_range_end_margin = 5
  tile.add_child(node)
  if kind==13:
   node.add_to_group("grass")
   var quality=get_node_or_null("../Quality")
   if quality:quality.register_grass(node)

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
 var roof_hit = BoxShape3D.new()
 roof_hit.size = Vector3(4,.08,4)
 collider(body,roof_hit,roof.position)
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


# One small, two-sided mesh shared by all trail verges.
func grass_patch() -> Mesh:
 var rng = RandomNumberGenerator.new()
 rng.seed = 504
 var st = SurfaceTool.new()
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for blade in 29:
  var turn = Basis(Vector3.UP,rng.randf()*TAU)
  var root = turn.z*rng.randf_range(.02,.42)
  var width = turn.x*rng.randf_range(.015,.055)
  var tip = root+Vector3.UP*rng.randf_range(.24,.65)+turn.z*.16
  st.set_color(Color(.16,.21,.05))
  st.add_vertex(root-width)
  st.add_vertex(root+width)
  st.set_color(Color(.54,.62,.22)*rng.randf_range(.68,1.))
  st.add_vertex(tip)
 st.generate_normals()
 var mat = StandardMaterial3D.new()
 mat.vertex_color_use_as_albedo = true
 mat.vertex_color_is_srgb = true
 mat.cull_mode = BaseMaterial3D.CULL_DISABLED
 st.set_material(mat)
 return st.commit()


# Curved, folded leaves built from two tapered strips along a raised midrib.
func rosette(count: int,length: float) -> Mesh:
 var st = SurfaceTool.new()
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for i in count:
  var turn = Basis(Vector3.UP,i*2.39996)
  var spread = .23+.76*float(i)/count
  var last = []
  for step in 9:
   var t = step/8.
   var arch = t*(1.5-spread*.8)+sin(t*PI)*.35
   var spine = (turn.z*spread*t+Vector3.UP*arch)*length
   var width = pow(maxf(0.,sin(t*PI)),.73)*.135*length+.004
   var fold = Vector3.UP*.32*width
   var row = [spine-turn.x*width-fold,spine,spine+turn.x*width-fold]
   if step>0:
    for edge in 2:
     for idx in [edge,edge+3,edge+1,edge+1,edge+3,edge+4]:
      var shade = Color(.14,.29,.076).lerp(Color(.35,.46,.125),t*.8)
      st.set_color(shade.lightened(.084) if idx%3==1 else shade)
      st.add_vertex(last[idx] if idx<3 else row[idx-3])
   last=row
 st.generate_normals()
 var mat = StandardMaterial3D.new()
 mat.vertex_color_use_as_albedo=true
 mat.vertex_color_is_srgb=true
 mat.roughness=.82
 mat.metallic_specular=.13
 mat.cull_mode=BaseMaterial3D.CULL_DISABLED
 st.set_material(mat)
 return st.commit()
