extends SceneTree
func _initialize():
 var b=load("res://Tools/forms.gd").new()
 var meta={}
 var grain=load("res://Assets/Grain.res")
 var src=grain.get_image()
 src.clear_mipmaps()
 var normal=src.duplicate()
 normal.bump_map_to_normal_map(2.4)
 var orm=Image.create(512,512,false,Image.FORMAT_RGB8)
 var albedo=orm.duplicate()
 for y in 512:
  for x in 512:
   var a=src.get_pixel(x,y).r
   orm.set_pixel(x,y,Color(.68+.32*a,.49+.39*a,0))
   albedo.set_pixel(x,y,Color.WHITE*(.51+.48*a))
 b.mat.shader=load("res://Kit/surface.gdshader")
 for name in ["albedo","normal","orm"]:
  var im={"albedo":albedo,"normal":normal,"orm":orm}[name]
  im.generate_mipmaps()
  var path="res://Kit/Maps/"+name+".res"
  ResourceSaver.save(ImageTexture.create_from_image(im),path)
  b.mat.set_shader_parameter(name,load(path))
 ResourceSaver.save(b.mat,"res://Kit/Forest.tres")
 b.mat=load("res://Kit/Forest.tres")
 for l in 3:
  b.lod=l
  seed(418)
  var pieces={"Banyan":b.banyan(),"Evergreen":b.tree(2),"Bamboo":b.tree(3),"Fern":b.fern(),"Basalt":b.rock(true),"Boulder":b.rock(false),"Cascade":b.falls(),"Distant":b.distant()}
  for id in pieces:
   var m=pieces[id]
   var path="res://Kit/"+("prop" if id in ["Banyan","Fern","Boulder"] else "env")+"_ghats_"+id+"_01_LOD"+str(l)+".res"
   if id=="Cascade":
    var foam=ShaderMaterial.new()
    foam.shader=load("res://Assets/falls.gdshader")
    foam.set_shader_parameter("grain",grain)
    m.surface_set_material(0,foam)
   if not meta.has(id):
    meta[id]={"rules":[1,2,3,4,5,6],"units":"metres","pivot":"center" if id in ["Boulder","Basalt"] else ("lip" if id=="Cascade" else "base"),"materials":["foam" if id=="Cascade" else "Forest"],"collision":"visual only","switch_m":[18,42] if id!="Fern" else [7,16],"lod":[]}
   meta[id].lod.append({"mesh":path,"tris":m.surface_get_array_len(0)/3})
   assert(ResourceSaver.save(m,path,ResourceSaver.FLAG_COMPRESS)==OK)
 for id in meta: print(id,meta[id].lod.map(func(v):return v.tris))
 FileAccess.open("res://Kit/assets.json",FileAccess.WRITE).store_string(JSON.stringify(meta,"  "))
 b.free()
 quit()
