extends MultiMeshInstance3D
@export var levels:Array[Mesh]
@export var cuts:Vector2
var current=-1
func _process(_dt):
 var eye=get_viewport().get_camera_3d()
 if not eye:return
 var distance=global_position.distance_to(eye.global_position)
 var low=get_viewport().size.y<=720
 var next=2 if distance>cuts.y else (1 if low or distance>cuts.x else 0)
 if next==current:return
 if current>=0 and not (low and current==0) and absf(distance-(cuts.y if maxi(next,current)==2 else cuts.x))<1.0:return
 multimesh.mesh=levels[next]
 current=next
