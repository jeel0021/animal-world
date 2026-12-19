extends SceneTree
var server=TCPServer.new()
var peer:StreamPeerTCP
var packets=[]
var msg_size=0
var started=false
var out
func _initialize():
 out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
 assert(server.listen(6158,"127.0.0.1")==OK)
func _process(_dt):
 if Time.get_ticks_msec()>90000:quit(1);return true
 if not peer:
  if server.is_connection_available():
   peer=server.take_connection()
   peer.set_no_delay(true)
  return false
 peer.poll()
 while peer.get_status()==StreamPeerTCP.STATUS_CONNECTED and (peer.get_available_bytes()>=4 or msg_size>0):
  if msg_size==0:msg_size=peer.get_u32()
  if msg_size>8388608:quit(1);return true
  if peer.get_available_bytes()<msg_size:break
  var message=bytes_to_var(peer.get_data(msg_size)[1])
  if message is Array and message[0] in ["error","debug_enter"]:print(str(message).left(480))
  msg_size=0
  if not started:
   print(str(message).left(160))
   started=true
  if message is Array and message.size()>=3 and (str(message[0]).begins_with("visual:") or str(message[0]).begins_with("phase:")):
   if packets.size()<1:print(str(message).left(90))
   packets.append(1)
   out.store_line(JSON.stringify(message))
 if peer.get_status()!=StreamPeerTCP.STATUS_CONNECTED:
  print("packets ",packets.size())
  out.close()
  quit()
 return false
