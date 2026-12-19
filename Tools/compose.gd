extends SceneTree
var layers={}
var sets={}
var catalog=JSON.parse_string(FileAccess.get_file_as_string("res://Kit/assets.json"))
func put(parent,n):
 parent.add_child(n,true)
 n.owner=parent
func save(n):
 var scene=PackedScene.new()
 assert(scene.pack(n)==OK)
 var path="res://World/"+n.name+".tscn"
 assert(ResourceSaver.save(scene,path)==OK)
 return path
func group(id,layer,t):
 var cell=16 if id!="Distant" else 34
 var key="%s_%d_%d"%[id,floori(t.origin.x/cell),floori(t.origin.z/cell)]
 if id in ["Banyan","Cascade"]: key=id+str(sets.size())
 if not sets.has(key): sets[key]=[id,layer,[]]
 sets[key][2].append(t)
func batch(key):
 var data=sets[key]
 var id=data[0]
 var poses=data[2]
 var n=MultiMeshInstance3D.new()
 n.name=key
 n.set_script(load("res://World/detail.gd"))
 var spec=catalog[id]
 for l in spec.lod:n.levels.append(load(l.mesh))
 n.cuts=Vector2(spec.switch_m[0],spec.switch_m[1])
 var mm=MultiMesh.new()
 mm.resource_local_to_scene=true
 mm.transform_format=MultiMesh.TRANSFORM_3D
 mm.mesh=n.levels[0]
 mm.instance_count=poses.size()
 for t in poses:n.position+=t.origin/poses.size()
 for j in poses.size():
  var t=poses[j]
  t.origin-=n.position
  mm.set_instance_transform(j,t)
 n.multimesh=mm
 if id in ["Cascade","Distant","Fern"]:n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 put(layers[data[1]],n)
func route():
 var route=layers.Crossing
 var floor_body=StaticBody3D.new()
 put(route,floor_body)
 var shape=CollisionShape3D.new()
 shape.name="Ford"
 shape.shape=BoxShape3D.new()
 shape.shape.size=Vector3(3.6,.2,29)
 shape.position=Vector3(0,-.11,7)
 floor_body.add_child(shape)
 shape.owner=route
 var region=NavigationRegion3D.new()
 var nav=NavigationMesh.new()
 nav.vertices=PackedVector3Array([Vector3(-1.35,0,-6.8),Vector3(1.35,0,-6.8),Vector3(1.35,0,21),Vector3(-1.35,0,21)])
 nav.add_polygon(PackedInt32Array([0,1,2,3]))
 region.navigation_mesh=nav
 put(route,region)
 var player=CharacterBody3D.new()
 player.name="Player"
 player.set_script(load("res://World/walk.gd"))
 player.position=Vector3(0,.04,18)
 var body=CollisionShape3D.new()
 body.shape=CapsuleShape3D.new()
 body.shape.height=1.75
 body.shape.radius=.31
 body.position.y=.88
 put(player,body)
 var eye=Camera3D.new()
 eye.name="Explore"
 eye.position.y=1.6
 eye.rotation.x=.09
 eye.fov=49
 put(player,eye)
 layers.Player=player
func ground(mesh):
 var verts=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
 var chunks={}
 for i in range(0,verts.size(),6):
  var a=verts[i]
  var cell=Vector2i(floori(a.x/32.),floori(a.z/32.))
  if not chunks.has(cell):
   var buf=SurfaceTool.new()
   buf.begin(Mesh.PRIMITIVE_TRIANGLES)
   buf.set_material(load("res://Kit/Forest.tres"))
   chunks[cell]=buf
  var s=chunks[cell]
  for j in [i,i+3]:
   s.set_normal((verts[j+2]-verts[j]).cross(verts[j+1]-verts[j]).normalized())
   s.set_color(Color(.21,.23,.092))
   for k in 3:s.add_vertex(verts[j+k])
 for cell in chunks:
  var tile=MeshInstance3D.new()
  tile.name="Ground_%d_%d"%[cell.x,cell.y]
  var path="res://Kit/env_ghats_"+tile.name+"_LOD0.res"
  ResourceSaver.save(chunks[cell].commit(),path,ResourceSaver.FLAG_COMPRESS)
  tile.mesh=load(path)
  put(layers.Terrain,tile)
func build():
 if DisplayServer.get_name()=="headless":
  push_error("Build with graphics enabled to preserve MultiMesh transforms.")
  quit(1)
  return
 for name in ["Terrain","River","Banyan","Canopy","Banks","Ridge","Light","Crossing"]:
  var n=Node3D.new()
  n.name=name
  layers[name]=n
 var original=load("res://Tools/layout.gd").new().layout()
 for n in original.get_children():
  if n is Camera3D:
   var sky=WorldEnvironment.new()
   sky.environment=n.environment.duplicate(true)
   sky.environment.tonemap_mode=Environment.TONE_MAPPER_ACES
   sky.environment.tonemap_exposure=.94
   sky.environment.fog_density=.0048
   sky.environment.fog_light_energy=.59
   sky.environment.background_energy_multiplier=.57
   sky.environment.fog_light_color=Color("dae6dc")
   sky.environment.ambient_light_energy=.73
   put(layers.Light,sky)
  elif n is DirectionalLight3D:
   var sun=n.duplicate()
   sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
   sun.directional_shadow_max_distance=44
   put(layers.Light,sun)
  elif n.name=="ValleyFloor":ground(n.mesh)
  elif n.name=="Pool":put(layers.River,n.duplicate())
  else:
   var id=n.get_meta("form")
   if id=="Boulder" and absf(n.position.x)<1.9:continue
   var layer={"Banyan":"Banyan","Fern":"Banks","Boulder":"Banks","Distant":"Ridge","Bamboo":"Banks","Evergreen":"Canopy","Basalt":"River" if n.position.z> -50 else "Ridge","Cascade":"River"}[id]
   group(id,layer,n.transform)
 for key in sets:batch(key)
 route()
 var world=Node3D.new()
 world.name="Monsoon"
 world.set_script(load("res://World/finish.gd"))
 for module in layers.values():
  var path=save(module)
  var resource=load(path)
  put(world,resource.instantiate())
  module.free()
 put(world,load("res://World/Atmosphere.tscn").instantiate())
 put(world,load("res://World/Arrival.tscn").instantiate())
 save(world)
 world.free()
 original.free()
 sets.clear()
 layers.clear()
func _initialize():
 build()
 for j in 5: await process_frame
 quit()
