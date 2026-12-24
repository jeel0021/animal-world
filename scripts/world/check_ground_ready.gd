extends SceneTree
## Everybody and every vehicle awake in the first frame of the game must already have solid ground below.
## A slow phone loads the other pieces of ground seconds later, and whoever stands there falls out of the world.

func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var game := (load("res://world/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	var failed := 0
	for who: Node3D in game.bystanders + game.people + game.vehicles + [game.player]:
		var ready: bool = game.island._tiles.has(game.island._tile_of(who.global_position.x, who.global_position.z))
		if not ready and who.can_process():
			failed += 1
			print("NO GROUND ", who.name, " ", who.global_position)
	print("Ground ready check, failures ", failed)
	quit(int(failed > 0))
