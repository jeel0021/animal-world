extends SceneTree
## Measure the six retained libraries without loading the game. Run in a clean
## scratch project with the .res files or imported legacy .glb files in its root.
func _initialize() -> void:
	var libraries: Array[AnimationLibrary] = []
	var keys := 0
	var tracks := 0
	var held := 0
	var before := OS.get_static_memory_usage()
	for size in ["Male","Female","Bear","SheBear","Stag","Doe"]:
		var path: String = "res://HeroMotion_" + size
		var library: AnimationLibrary
		if "--legacy" in OS.get_cmdline_user_args():
			var model := (load(path+".glb") as PackedScene).instantiate()
			library = model.find_children("*","AnimationPlayer",true,false)[0].get_animation_library("")
			model.free()
		else:
			library = load(path+".res") as AnimationLibrary
		libraries.append(library)
		for clip in library.get_animation_list():
			var anim := library.get_animation(clip)
			tracks += anim.get_track_count()
			for i in anim.get_track_count():
				keys += anim.track_get_key_count(i)
				if anim.track_get_key_count(i) == 1:
					held += 1
		print(size," clips ",library.get_animation_list().size())
	print("MEMORY ",OS.get_static_memory_usage()-before," bytes, ",tracks," tracks, ",keys," keys, ",held," single keys")
	quit()
