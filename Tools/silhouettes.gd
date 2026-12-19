extends SceneTree
func _initialize():
 var camera=Camera3D.new()
 camera.projection=Camera3D.PROJECTION_ORTHOGONAL
 camera.environment=Environment.new()
 camera.environment.background_mode=Environment.BG_COLOR
 camera.environment.background_color=Color.WHITE
 root.add_child(camera)
 var ink=StandardMaterial3D.new()
 ink.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
 ink.albedo_color=Color.BLACK
 ink.cull_mode=BaseMaterial3D.CULL_DISABLED
 var stage=MeshInstance3D.new()
 stage.material_override=ink
 root.add_child(stage)
 var sheet=Image.create(8*96,3*72,false,Image.FORMAT_RGB8)
 sheet.fill(Color.WHITE)
 var col=0
 var catalog=JSON.parse_string(FileAccess.get_file_as_string("res://Kit/assets.json"))
 for id in catalog:
  for i in 3:
   stage.mesh=load(catalog[id].lod[i].mesh)
   var box=stage.mesh.get_aabb()
   camera.size=maxf(box.size.y,box.size.x*.75)*1.125
   camera.position=box.get_center()+Vector3.BACK*45
   await process_frame
   await RenderingServer.frame_post_draw
   var img=root.get_texture().get_image()
   img.convert(Image.FORMAT_RGB8)
   img.resize(96,72,Image.INTERPOLATE_LANCZOS)
   sheet.blit_rect(img,Rect2i(0,0,96,72),Vector2i(col*96,i*72))
  col+=1
 print(catalog.keys())
 sheet.save_png("res://Review/silhouettes.png")
 quit()
