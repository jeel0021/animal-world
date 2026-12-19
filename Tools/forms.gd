extends Node3D
const Y=Vector3.UP
var noise=FastNoiseLite.new()
var lod=0
var s:SurfaceTool
var mat=ShaderMaterial.new()
var places=[]

func begin():
 s=SurfaceTool.new()
 s.begin(Mesh.PRIMITIVE_TRIANGLES)
func tri(a:Vector3,b:Vector3,c:Vector3,col:Color):
 var n=(c-a).cross(b-a).normalized()
 s.set_normal(n)
 s.set_color(col)
 s.add_vertex(a)
 s.add_vertex(b)
 s.add_vertex(c)
func finish():
 s.set_material(mat)
 return s.commit()
func stick(a:Vector3,b:Vector3,r,t,col,n=6):
 n=mini(n,[6,4,3][lod])
 var d=(b-a).normalized()
 var u=d.cross(Vector3.FORWARD).normalized()
 for i in n:
  var v=u.rotated(d,TAU/n)
  tri(a+u*r,b+u*t,b+v*t,col)
  tri(a+u*r,b+v*t,a+v*r,col)
  u=v
func blade(a:Vector3,d:Vector3,w,col):
 var v=d.cross(Y).normalized()*w
 var b=a+d*.46+Y*d.length()*.14
 tri(a,b+v,a+d,col)
 tri(a,a+d,b-v,col)
func spray(p,scale_factor,col):
 for j in [6,4,3][lod]:
  var d=Vector3(1,randf_range(-.65,.58),0).rotated(Y,j*2.4)*scale_factor*randf_range(.44,1.)
  var c=col*randf_range(.65,1.32)
  blade(p,d,scale_factor*.195,c)
  for k in [-1,1]:
   blade(p+d*.32,d.rotated(Y,.47*k)*.68,scale_factor*.145,c)
func tree(id):
 begin()
 var bark=Color(.27,.18,.105)
 var green=[Color(.11,.26,.079),Color(.19,.32,.075),Color(.074,.22,.115),Color(.25,.39,.09)][id]
 var h=[18.,12.,15.,8.][id]
 var r=[.53,.27,.35,.085][id]
 var base=Vector3.ZERO
 for j in 8:
  var foot=Vector3(2.9*r,-.29,0).rotated(Y,j*.785)
  stick(foot,Y*randf_range(2,5)*r,r*.43,r*.27,bark)
 for j in [5,4,2][lod] if id==3 else 1:
  base=-Y*.5
  var lean=Vector3(randf_range(.08,.42) if id==3 else .078,1,0).rotated(Y,j*2.4)
  for i in 14:
   var a=1.-i*.064
   var tip=base+lean*h/14+Vector3(randf_range(-.06,.06),0,randf_range(-.06,.06))
   stick(base,tip,r*a,r*(a-.064),bark if id!=3 else Color(.31,.36,.1),9)
   if id==3: stick(base,base+lean*.048,r*a*1.15,r*a*1.15,Color(.47,.45,.19))
   base=tip
   if i<[7,4,5,7][id]: continue
   for side in 1 if id==3 else [3,2,1][lod]:
    var angle=i*2.4+side*2.094+j
    var span=[5.6,3.4,3.9,1.65][id]*randf_range(.68,1.15)*sqrt(a*2)
    var dir=Vector3(1,randf_range(.15,.68),0).rotated(Y,angle)
    var elbow=base+dir*span*.53
    stick(base,elbow,r*a*.74,r*a*.44,bark)
    for k in range(-1,2) if id!=3 and lod==0 else ([-1,1] if id!=3 and lod==2 else [0]):
     var end=elbow+dir.rotated(Y,k*.77)*span*.56+Y*randf_range(-.4,.72)
     stick(elbow,end,r*a*.45,.012,bark,4)
     spray(end,[1.78,1.22,1.85,.91][id],green)
     if id!=3 and lod==1:
      spray(end.lerp(elbow,.63),1.13,green)
      spray(end+Y*.56,1.18,green)
     if id==0 and randf()<.13:
      stick(end,end-Y*randf_range(3,8),.038,.016,Color(.14,.18,.049),3)
 return finish()
func fern():
 begin()
 for j in [10,5,2][lod]:
  var d=Vector3(1,0,0).rotated(Y,j*2.4)*randf_range(.6,1.3)
  var col=Color(.24,.41,.084)*randf_range(.7,1.3)
  for k in 9:
   var t=k/9.
   var p=d*t+Y*(1.65*t-1.27*t*t)
   var u=(k+1)/9.
   var tip=d*u+Y*(1.65*u-1.27*u*u)
   var edge=d.cross(Y).normalized()*.019
   tri(p-edge,p+edge,tip+edge,col)
   tri(p-edge,tip+edge,tip-edge,col)
   for side in [-1,1]:
    blade(p,d.rotated(Y,.93*side)*(.3-.19*t)+Y*.06,.067,col)
 return finish()
func banyan():
 begin()
 var bark=Color(.26,.19,.122)
 stick(-Y,Y*6,.93,.69,bark,10)
 for i in [12,11,9][lod]:
  seed(1024+i)
  var angle=i*TAU/[12,11,9][lod]
  var extent=randf_range(2.6,5.5)
  var p=Vector3.ZERO
  var radius=.04
  for j in range(0,25,[1,2,3][lod]):
   var t=j/24.
   var v=Vector3.RIGHT.rotated(Y,angle+.18*sin(t*13+i))
   var q=v*(.76+extent*pow(1.-t,4.8)+.26*sin(7*t+i))+Y*(t*6.4-.52-1.4*pow(1.-t,8))
   q.x+=sin(t*4)*.36
   var r=.09+.26*sin(t*PI)+.09*t
   if j: stick(p,q,radius,r,bark,10)
   p=q
   radius=r
  var span=randf_range(5.,9.)
  for j in 9:
   var d=Vector3(1,randf_range(.04,.55),0).rotated(Y,angle+.26*sin(j+i))
   var q=p+d*span/9
   stick(p,q,.43-j*.045,.385-j*.045,bark,9)
   if j in [2,4,6]:
    for k in [2,1,1][lod]:
     var a=q+Vector3(randf_range(-.23,.23),0,randf_range(-.23,.23))
     var drop=randf_range(1.,5.7)
     for l in 6:
      var b=a+Vector3(randf_range(-.07,.07),-drop/6,randf_range(-.07,.07))
      stick(a,b,.032-l*.004,.028-l*.004,bark,4)
      a=b
   if j>2:
    for k in [2,2,1][lod]:
     var end=q+Vector3(randf_range(-1,1),randf_range(.3,1.8),randf_range(-1,1))
     stick(q,end,.085,.015,bark,4)
     spray(end,1.32,Color(.16,.29,.054))
   p=q
 return finish()
func rock(flat):
 begin()
 var prev=[]
 var count=[32,16,7][lod]
 for j in 6:
  var row=[]
  for i in count:
   var a=i*TAU/count
   var v=Vector3(cos(a),0,sin(a))
   if flat: v/=maxf(abs(v.x),abs(v.z))
   var r=([.92,1.,.98,1.,.92,0.] if flat else [.65,.93,1.,.84,.52,0.])[j]
   v*=r*randf_range(.91,1.08)
   v.y=[-.53,-.32,.09,.37,.5,.55][j]+randf_range(-.052,.052)
   row.append(v)
  if j:
   for i in count:
    var c=Color(.12,.125,.13) if j<5 else Color(.23,.265,.075)
    tri(prev[i-1],prev[i],row[i],c)
    tri(prev[i-1],row[i],row[i-1],c)
  prev=row
 return finish()
func falls():
 begin()
 for i in [64,32,13][lod]:
  var x=randf_range(-2.,2.)
  var w=randf_range(.018,.14)*[1.,1.9,4.][lod]
  var p=Vector3(x,0,randf_range(-.28,.25))
  var speed=randf_range(1.1,2.2)
  for j in 15:
   var t=(j+1)/15.
   var q=Vector3(x+.1*sin(t*5+i),-4.6*t*t,speed*t)
   var v=Vector3.RIGHT*w
   tri(p,p+v,q,Color.WHITE)
   tri(q,p+v,q+v,Color.WHITE)
   p=q
 return finish()
func distant():
 begin()
 stick(Vector3.ZERO,Y*10,.36,.12,Color(.28,.19,.11))
 for j in [26,13,5][lod]:
  var p=Vector3(randf_range(.5,3),randf_range(5,10),0).rotated(Y,j*2.4)
  var c=Color(.125,.23,.055)*randf_range(.62,1.28)
  for k in 6:
   var a=p+Vector3.RIGHT.rotated(Y,k*TAU/6)*2.58
   var b=p+Vector3.RIGHT.rotated(Y,(k+1)*TAU/6)*2.58
   tri(a,b,p+Y*1.62,c)
   tri(b,a,p-Y*2.2,c)
 return finish()
