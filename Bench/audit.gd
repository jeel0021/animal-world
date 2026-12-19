extends SceneTree
func _initialize():
 var root_path=OS.get_cmdline_user_args()[0]
 var rows=[]
 for folder in ["Assets","Kit/Maps","Kit/Scans"]:
  for name in DirAccess.get_files_at("res://"+folder):
   if not name.ends_with(".res"):continue
   var path=folder+"/"+name
   var tex=load("res://"+path)
   if not tex is Texture2D:continue
   var img=tex.get_image()
   var header=FileAccess.open("res://"+path,FileAccess.READ).get_buffer(4).get_string_from_ascii()
   rows.append([path,tex.get_class(),img.get_width(),img.get_height(),img.get_format(),img.is_compressed(),img.get_mipmap_count(),img.get_data_size(),header])
 FileAccess.open(root_path,FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))
 quit()
