extends SceneTree
## Stands in for the Android app and sends real commands through host/bridge.gd.
## Run: godot --headless -s tests/test_app_link.gd


class FakeApp extends Object:
	var queue: Array[String] = []
	var state := {}
	var notices: Array[String] = []
	func publish(kind: String, body: String) -> void:
		if kind == "state":
			state = JSON.parse_string(body)
		elif kind == "notice":
			notices.append(JSON.parse_string(body).message)
	func pollCommand() -> String:
		return "" if queue.is_empty() else queue.pop_front()
	func readControls() -> int:
		return 512 | 512 << 10 | 512 << 20 | 512 << 30
	func clearControls() -> void:
		pass
	func setTargetFrameRate(_fps: int) -> void:
		pass


var app := FakeApp.new()
var failures := 0


func _init() -> void:
	Engine.register_singleton("JungleCityHost", app)
	call_deferred("_run")


func _send(action: String, value: Variant = null) -> void:
	app.queue.append(JSON.stringify({"action": action, "value": value}))
	for i in 20:
		await process_frame


func _check(ok: bool, message: String) -> void:
	print("PASS: " if ok else "FAIL: ", message)
	if not ok:
		failures += 1


func _run() -> void:
	var main := (load("res://world/main.tscn") as PackedScene).instantiate() as Node3D
	root.add_child(main)
	while not main._splash_done:
		await process_frame
	for i in 20:
		await process_frame
	_check(app.state.get("screen") == "play", "Game opens on the play screen")
	await _send("weather", "night")
	_check(app.state.weather == "night", "Weather command")
	await _send("quality", 1)
	_check(app.state.quality == 1, "Quality command")
	main.save_mgr.load_save()
	_check(int(main.save_mgr.get_value("quality")) == 1, "Quality is saved")
	await _send("screen", "creator")
	_check(paused and app.state.screen == "creator", "Hero picker pauses the game")
	await _send("preview", {"hero": "Tigress"})
	await _send("turn", 0.5)
	await _send("apply", {"hero": "NotAHero"})
	_check(app.state.screen == "creator", "Unknown hero is refused")
	await _send("apply", {"hero": "Tigress"})
	_check(app.state.hero == "Tigress" and app.state.screen == "play" and not paused, "Hero command")
	await _send("enter")
	_check(app.state.driving, "Enter vehicle")
	await _send("rocket")
	_check(app.notices.any(func(text: String): return text.begins_with("Rocket")), "Messages reach the app")
	await _send("enter")
	_check(not app.state.driving, "Leave vehicle")
	main.commands.character_selected.emit("Tiger")
	await _send("weather", "sunny")
	await _send("quality", 0)
	print("=== APP LINK TEST: %s ===" % ("ALL PASS" if failures == 0 else "%d FAILURES" % failures))
	quit(mini(failures, 1))
