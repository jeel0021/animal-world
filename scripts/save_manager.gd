extends Node
## Lightweight JSON persistence for Animal World: Jungle City.

const SAVE_PATH := "user://save.json"

var data: Dictionary = {
	"character": "Tiger",
	"skins": [],  # event costumes worn once, kept after the event
	"vehicle": "motorcycle",
	"rocket_booster": false,
	"monster_tyres": false,
	"weather": "sunny",
	"quality": 0,
	"music": true,
	"sound": true,
	"points": 0,
	"finished": [],
	"best_times": {},
	"at": [],  # where the player stood last, for Load game
	"yaw": 0.0,
}


func load_save() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var text := FileAccess.get_file_as_string(SAVE_PATH)
	var parsed: Variant = JSON.parse_string(text)
	if typeof(parsed) == TYPE_DICTIONARY:
		for k in data.keys():
			if parsed.has(k):
				data[k] = parsed[k]


func save_now() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(data, "\t"))


func set_value(key: String, value: Variant) -> void:
	data[key] = value
	save_now()


func get_value(key: String, fallback: Variant = null) -> Variant:
	return data.get(key, fallback)
