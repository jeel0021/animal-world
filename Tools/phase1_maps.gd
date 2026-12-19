extends SceneTree
func _initialize():
 var count=0
 for name in DirAccess.get_files_at("res://Kit/Scans"):
  if not name.ends_with(".res"):continue
  var resource=load("res://Kit/Scans/"+name)
  if resource is Texture2D:
   var size=resource.get_size()
   print(name," ",size)
   var hero=name.begins_with("bark_willow") or name.begins_with("rock_textures")
   if size.x<(1024 if hero else 512) or size.x>(2048 if hero else 1024) or size.x!=size.y:
    quit(1)
    return
   count+=1
 quit(0 if count==15 else 1)
