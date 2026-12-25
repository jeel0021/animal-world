extends "pack.gd"
## Turns the solved poses of scripts/hero/poses.py into one small library for the hero picker.
const OUT := "res://assets/heroes/HeroPoses.res"


func _initialize() -> void:
	var library := AnimationLibrary.new()
	for file in DirAccess.get_files_at("res://tmp/poses"):
		if file.get_extension() != "json":
			continue
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tmp/poses/" + file))
		assert(data.bad.is_empty(), file)
		var skeleton := "HeroRig/Skeleton3D"
		var clip := Animation.new()
		clip.length = (data.hips.size() - 1) / FPS
		clip.loop_mode = Animation.LOOP_LINEAR
		var hips: Array = data.hips.map(func(v: Array) -> Vector3: return Vector3(v[0], v[1], v[2]))
		_track(clip, Animation.TYPE_POSITION_3D, skeleton + ":Hips", hips, 0.38)
		for bone: String in data.bones:
			var turns: Array = data.bones[bone].map(func(q: Array) -> Quaternion: return Quaternion(q[0], q[1], q[2], q[3]).normalized())
			_track(clip, Animation.TYPE_ROTATION_3D, skeleton + ":" + bone, turns, 0.15)
		library.add_animation(data.name, clip)
	var error := ResourceSaver.save(library, OUT, ResourceSaver.FLAG_COMPRESS)
	assert(error == OK)
	print("PACKED ", library.get_animation_list().size(), " ", OUT)
	quit()


func _track(clip: Animation, kind: int, path: String, values: Array, limit: float) -> void:
	var track := clip.add_track(kind)
	clip.track_set_path(track, path)
	clip.track_set_interpolation_loop_wrap(track, false)
	var keep := [0]
	reduce(values, 0, values.size() - 1, limit, keep)
	keep.append(values.size() - 1)
	for i: int in keep:
		clip.track_insert_key(track, i / FPS, values[i])
