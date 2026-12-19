extends CanvasLayer
signal opened
func _ready():
 var player=get_node("../Player")
 player.set_physics_process(false)
 player.set_process_input(false)
 var begin=Time.get_ticks_msec()
 # Keep the environment rendering under the cover while pipelines and shadows initialize.
 for frame in 3:await RenderingServer.frame_post_draw
 while Time.get_ticks_msec()-begin<1050:await get_tree().process_frame
 var fade=create_tween()
 fade.tween_property($Cover,"modulate:a",0.,.36)
 await fade.finished
 player.set_physics_process(true)
 player.set_process_input(true)
 opened.emit()
 queue_free()
