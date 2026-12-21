extends Control

var player
var quality
var owners={}
var stick:=Vector2.ZERO
var actions={}
var last_stats=0
var stats=""
var touch_start:=0
var last_touch:=-1.
var frame_start:=0
var frame_sum:=0
var frames:=0
var show_stats=false
var inset=50.
var up=-1
var down=-1

func _ready():
 set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
 mouse_filter=Control.MOUSE_FILTER_IGNORE
 player=get_parent().get_parent().get_node("Player")
 quality=player.get_node("../Quality")
 resized.connect(layout)
 layout()
 Input.use_accumulated_input=false
 RenderingServer.frame_post_draw.connect(post_draw)

func post_draw():
 if not show_stats:return
 var now=Time.get_ticks_usec()
 if touch_start>0:
  last_touch=(now-touch_start)/1000.
  touch_start=0
 if frame_start>0:
  frame_sum+=now-frame_start
  frames+=1
 frame_start=now

func layout():
 var screen=DisplayServer.screen_get_size()
 var safe=DisplayServer.get_display_safe_area()
 inset=maxf(56.,maxi(safe.position.x,screen.x-safe.end.x)*size.x/maxi(1,screen.x)+14.)
 var right=size.x-inset-48.
 actions={"move":Vector2(inset+109,size.y-142),"up":Vector2(right,size.y-131),
 "down":Vector2(right-125,size.y-99),"fly":Vector2(right-18,size.y-254),
 "quality":Vector2(inset+70,54),"stats":Vector2(inset+224,54),"mood":Vector2(right-24,54)}
 queue_redraw()

func _notification(what):
 if what==NOTIFICATION_APPLICATION_FOCUS_OUT and player:
  owners.clear()
  stick=Vector2.ZERO
  up=-1
  down=-1
  sync_input()

func sync_input():
 player.touch_axis=stick
 player.touch_rise=up>=0
 player.touch_sink=down>=0
 queue_redraw()

func _input(e):
 if show_stats and touch_start==0 and (e is InputEventScreenTouch or e is InputEventScreenDrag):
  touch_start=Time.get_ticks_usec()
 if e is InputEventScreenTouch:
  if not e.pressed:
   if owners.get(e.index)=="move":stick=Vector2.ZERO
   if e.index==up:up=-1
   if e.index==down:down=-1
   owners.erase(e.index)
  else:
   var action="look"
   for k in actions:
    var radius=115. if k=="move" else 58.
    if e.position.distance_to(actions[k])<=radius:
     action=k
     break
   if action in owners.values():return
   owners[e.index]=action
   match action:
    "move":stick=((e.position-actions.move)/79.).limit_length()
    "fly":player.set_flight(not player.flying)
    "up":
     up=e.index
     if not player.flying:player.jump_buffer=.14
    "down":down=e.index
    "quality":quality.apply((quality.level+1)%3)
    "stats":
     show_stats=not show_stats
     frame_start=0
     frame_sum=0
     frames=0
     last_touch=-1.
     touch_start=0
    "mood":
     var state=player.get_node_or_null("../WorldState")
     if state:state.next_mood()
  sync_input()
 elif e is InputEventScreenDrag:
  match owners.get(e.index):
   "move":
    stick=((e.position-actions.move)/79.).limit_length()
    sync_input()
   "look":
    player.eye.rotation.y-=e.relative.x*.004
    player.eye.rotation.x=clampf(player.eye.rotation.x-e.relative.y*.004,-1.54,1.54)

func _process(_delta):
 if show_stats and Time.get_ticks_msec()-last_stats>500:
  last_stats=Time.get_ticks_msec()
  stats="%d FPS    %d draws    %.0f MiB static"%[Engine.get_frames_per_second(),Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.]
  stats+="    %.1f ms/frame    Touch to draw %s"%[frame_sum/float(maxi(frames,1))/1000.,("%.1f ms"%last_touch) if last_touch>=0 else "—"]
  frame_sum=0
  frames=0
  queue_redraw()

func _draw():
 if not player:return
 var font=ThemeDB.fallback_font
 var ink=Color(1,1,1,.89)
 var bg=Color(.018,.078,.095,.49)
 for k in actions:
  var center=actions[k]
  if k=="move":
   draw_circle(center,91,bg)
   draw_arc(center,91,0,TAU,64,ink,2,true)
   draw_circle(center+stick*61.,32,ink)
   continue
  var label=""
  match k:
   "fly":label="Land" if player.flying else "Fly"
   "up":label="Up" if player.flying else "Jump"
   "down":
    if not player.flying:continue
    label="Down"
   "quality":label=["Low","Medium","High"][quality.level]
   "stats":label="FPS"
   "mood":
    var state=player.get_node_or_null("../WorldState")
    if not state:continue
    label=state.mood_label()
  if center.y<100:
   draw_rect(Rect2(center-Vector2(68,27),Vector2(136,54)),bg)
  else:
   draw_circle(center,51,bg)
   draw_arc(center,51,0,TAU,48,ink,2,true)
  draw_string(font,center+Vector2(-65,8),label,HORIZONTAL_ALIGNMENT_CENTER,130,22,ink)
 if show_stats:
  draw_rect(Rect2(inset,94,910,43),bg)
  draw_string(font,Vector2(inset+12,123),stats,HORIZONTAL_ALIGNMENT_LEFT,-1,22,ink)
