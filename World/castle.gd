@tool
extends Node3D

# Castle coordinates in metres. The gate faces local +Z, towards the east trail.
const STONE = preload("res://Kit/Fort/stone.gdshader")
const WOOD = preload("res://Kit/Scans/bark_willow.tres")
const PARTS = {
 "wall":preload("res://Kit/Fort/mdvl_castle_curtain_01.glb"),
 "slit":preload("res://Kit/Fort/mdvl_castle_curtain_slit_01.glb"),
 "gate":preload("res://Kit/Fort/mdvl_castle_curtain_gate_01.glb"),
 "stair":preload("res://Kit/Fort/mdvl_castle_curtain_stair_01.glb"),
 "base":preload("res://Kit/Fort/mdvl_castle_tower_round_base_01.glb"),
 "mid":preload("res://Kit/Fort/mdvl_castle_tower_round_mid_01.glb"),
 "top":preload("res://Kit/Fort/mdvl_castle_tower_round_top_01.glb"),
 "roof":preload("res://Kit/Fort/mdvl_castle_tower_round_roof_01.glb"),
 "iron":preload("res://Kit/Fort/mdvl_castle_portcullis_01.glb"),
 "banner":preload("res://Kit/Fort/mdvl_castle_banner_01.glb"),
 "fire":preload("res://Kit/Fort/mdvl_castle_brazier_01.glb")
}
var banner_material := ShaderMaterial.new()
var brick: ShaderMaterial
var paving: ShaderMaterial
var lights: Array[OmniLight3D] = []
var stone_meshes = {}
var masonry: StaticBody3D
var flicker := 0.
var gate: AnimatableBody3D
var hold_open := 0.
var gate_height := 0.
@onready var player = get_node_or_null("../Player")

func surface(color_map,normal_map,arm,scale_m):
 var m=ShaderMaterial.new()
 m.shader=STONE
 m.set_shader_parameter("stone",color_map)
 m.set_shader_parameter("detail",normal_map)
 m.set_shader_parameter("orm",arm)
 m.set_shader_parameter("scale_m",scale_m)
 return m

func _ready():
 masonry=StaticBody3D.new()
 add_child(masonry)
 banner_material.shader=preload("res://Kit/Fort/banner.gdshader")
 brick=surface(preload("res://Kit/Fort/castle_brick_01_Diffuse.jpg"),preload("res://Kit/Fort/castle_brick_01_nor_gl.jpg"),preload("res://Kit/Fort/castle_brick_01_arm.jpg"),.3)
 paving=surface(preload("res://Kit/Fort/mossy_cobblestone_Diffuse.jpg"),preload("res://Kit/Fort/mossy_cobblestone_nor_gl.jpg"),preload("res://Kit/Fort/mossy_cobblestone_arm.jpg"),.34)
 # Outer curtain, four corner towers, paired gate towers and a raised portcullis.
 for x in range(-14,14,2):
  var wall="slit" if x%4==0 else "wall"
  if x< -2 or x>=2:part(wall,x,0,14)
  part(wall,-x,0,-14,180)
  part(wall,14,0,-x,90)
  part(wall,-14,0,x,-90)
 part("gate",-2,0,14)
 build_gate()
 for side in [-1,1]:
  tower(side*14,14,2,true)
  tower(side*14,-14,3,true)
  tower(side*4,14,2,false)
  part("banner",side*4,6.65,15.9)
  part("banner",side*14,6.65,15.9)
  brazier(side*1.64,16.2)
  brazier(side*2.28,30.5)
  brazier(side*3,2.6)
 # Central keep with vaulted entry, flanking turrets and an upper gallery.
 for x in range(-6,6,2):
  for y in [0.,4.89,9.78]:
   if x< -2 or x>=2 or y>7:part("slit",x,y,0)
   part("slit",-x,y,-12,180)
   part("wall",6,y,-6-x,90)
   part("wall",-6,y,-6+x,-90)
 part("gate",-2,0,0)
 box(Vector3(0,7.93,-.8),Vector3(4,3.76,1.58),brick)
 for y in [4.85,9.72]:
  box(Vector3(0,y,-6),Vector3(12.22,.34,12.22),brick)
  for side in [-1,1]:
   box(Vector3(side*5.3,y,-6),Vector3(1.8,.34,12.16),brick)
 for side in [-1,1]:
  tower(6*side,0,4,true)
  tower(6*side,-12,5,true)
  part("banner",side*2.9,9.8,.34)
 for side in [-1,1]:
  brazier(side*2.85,-7.)
  box(Vector3(side*3.55,2.38,-6),Vector3(.87,4.76,.87),brick)
  box(Vector3(side*3.55,.22,-6),Vector3(1.28,.44,1.28),paving)
  for j in 3:
   var crate=preload("res://Kit/PSX/wooden_crate_1.glb").instantiate()
   crate.position=Vector3(8.6*side,.02+.36*int(j==2),4.9+j%2*.57)
   crate.rotation.y=side*.11
   add_child(crate)
  block(Vector3(8.6*side,.29,5.17),Vector3(.77,.6,1.18))
 box(Vector3(0,-.09,0),Vector3(28,.22,28),paving)
 box(Vector3(0,-.08,15.8),Vector3(4,.2,3.65),paving)
 # Stairs up to the southern wall. A smooth collision ramp covers the steps.
 part("stair",14,0,8,90)
 var ramp=block(Vector3(11.66,1.76,5),Vector3(1.42,.18,7.23))
 ramp.rotation.x=atan(.6)
 box(Vector3(11.76,3.48,.95),Vector3(1.84,.23,1.62),brick)
 box(Vector3(10.89,3.86,1.08),Vector3(.16,.55,1.94),brick)
 box(Vector3(11.72,3.86,.16),Vector3(1.78,.55,.16),brick)
 box(Vector3(0,-.115,24),Vector3(3.8,.27,13),paving)
 for side in [-1,1]:
  for z in [18.,22.,26.,30.]:
   box(Vector3(side*1.75,-1.18,z),Vector3(.56,3.8,.62),brick)
   box(Vector3(side*1.75,.79,z),Vector3(.67,.15,.72),paving,false)
  for y in [.3,.65]:
   box(Vector3(side*1.75,y,24),Vector3(.14,.13,12),WOOD,false)
  block(Vector3(side*1.75,.39,24),Vector3(.2,.8,12))
 for z in [18.,22.,26.,30.]:
  box(Vector3(0,-1.6,z),Vector3(3.6,2.92,.66),brick,false)

func part(key,x,y,z,yaw=0):
 var node=PARTS[key].instantiate()
 node.position=Vector3(x,y,z)
 node.rotation_degrees.y=yaw
 add_child(node)
 if key=="banner":
  for mesh in node.find_children("*","MeshInstance3D"):
   mesh.material_override=banner_material
  return
 if key=="fire":return
 for mesh in node.find_children("*","MeshInstance3D"):
  if key!="roof":mesh.material_override=brick
  if key=="stair" or Engine.is_editor_hint():continue
  if not stone_meshes.has(key):stone_meshes[key]=mesh.mesh.create_trimesh_shape()
  var hit=CollisionShape3D.new()
  hit.shape=stone_meshes[key]
  # Accumulate local transforms to avoid a round trip through world space.
  var relative = mesh.transform
  var ancestor = mesh.get_parent()
  while ancestor != self:
   relative = ancestor.transform * relative
   ancestor = ancestor.get_parent()
  hit.transform=relative
  masonry.add_child(hit)

func tower(x,z,levels,roof):
 part("base",x,0,z)
 for level in levels:part("mid",x,2.4*(level+1),z)
 var top=2.4*(levels+1)
 part("top",x,top,z)
 if roof:part("roof",x,top+2.,z)

func block(at,size):
 var hit=CollisionShape3D.new()
 var shape=BoxShape3D.new()
 shape.size=size
 hit.shape=shape
 hit.position=at
 masonry.add_child(hit)
 return hit

func box(at,size,material,solid=true):
 var piece=MeshInstance3D.new()
 piece.mesh=BoxMesh.new()
 piece.mesh.size=size
 piece.material_override=material
 piece.position=at
 add_child(piece)
 if solid:block(at,size)

func brazier(x,z):
 part("fire",x,.02,z)
 var light=OmniLight3D.new()
 light.position=Vector3(x,1.42,z)
 light.light_color=Color(1,.39,.09)
 light.omni_range=4.5
 light.light_energy=1.9
 add_child(light)
 lights.append(light)

func _process(delta):
 if Engine.is_editor_hint():return
 flicker+=delta
 for i in lights.size():
  lights[i].light_energy=1.9+.38*sin(flicker*11+i)+.24*sin(flicker*17+3*i)

func build_gate():
 gate=AnimatableBody3D.new()
 gate.name="Portcullis"
 gate.position=Vector3(0,0,14)
 gate.add_child(PARTS.iron.instantiate())
 var shape=BoxShape3D.new()
 shape.size=Vector3(2.46,3.3,.11)
 var hit=CollisionShape3D.new()
 hit.shape=shape
 hit.position=Vector3(0,1.56,-.55)
 gate.add_child(hit)
 add_child(gate)

func _physics_process(delta):
 if Engine.is_editor_hint() or not player:return
 var offset=to_local(player.global_position)-Vector3(0,0,13.45)
 # Hold the portcullis clear of the whole doorway, including a hovering player.
 if absf(offset.x)<3.5 and absf(offset.z)<10. and offset.y<5.:
  hold_open=2.
 else:
  hold_open=maxf(hold_open-delta,0.)
 var target=2.76 if hold_open>0. else 0.
 gate_height=move_toward(gate_height,target,delta*(3.4 if hold_open>0. else 1.65))
 gate.position.y=gate_height
