extends SceneTree
var st=SurfaceTool.new()
const Y=Vector3.UP
func tube(points,radii,sides):
 var prev=[]
 var axis=Vector3.FORWARD
 for i in points.size():
  var d=(points[mini(i+1,points.size()-1)]-points[maxi(i-1,0)]).normalized()
  axis=(axis-d*d.dot(axis)).normalized()
  var row=[]
  for j in sides:
   var a=TAU*j/sides
   var n=axis.rotated(d,a)
   row.append([points[i]+n*radii[i]*(1.+.068*sin(a*3+i*.47)),n])
  if i:
   for j in sides:
    for v in [prev[j-1],row[j-1],row[j],prev[j-1],row[j],prev[j]]:
     st.set_color(Color(.29,.2,.13))
     st.set_normal(v[1])
     st.add_vertex(v[0])
  prev=row
func _initialize():
 var old=load("res://Kit/prop_ghats_Banyan_01_LOD2.res").surface_get_arrays(0)
 st.begin(Mesh.PRIMITIVE_TRIANGLES)
 for i in range(0,old[0].size(),3):
  var c=(old[0][i]+old[0][i+1]+old[0][i+2])/3.
  if c.y<5.84 and Vector2(c.x,c.z).length()<5.6:
   var span=old[0][i].distance_to(old[0][i+2])
   if span>.18 or Vector2(c.x,c.z).length()<1.6:continue
  for j in range(i,i+3):
   st.set_color(old[3][j])
   st.set_normal(old[1][j])
   st.add_vertex(old[0][j])
 seed(329)
 tube([Y*-1.7,Y*.1,Y*2.3,Y*4,Y*6.45],[1.48,1.12,.78,.69,.96],14)
 for i in 14:
  var angle=TAU*i/14.
  var v=Vector3.RIGHT.rotated(Y,angle)
  var side=v.cross(Y)
  var length=randf_range(2.75,5.)
  var points=[]
  var radii=[]
  for j in 18:
   var t=j/17.
   var p=v*(.68+.26*sin(t*7+i)+length*pow(t,3.8))
   p+=side*(.28*sin(9*t+i)+.12*sin(t*17+i*3))
   p.y=6.3*pow(1.-t,1.72)-.38*t-1.45*pow(t,11)+.12*sin(12*t+i)
   points.append(p)
   radii.append((.27+.12*pow(sin(t*PI),2))*(1.-.86*pow(t,6)))
  tube(points,radii,7)
  if i%2==0:
   var branch=[]
   var sizes=[]
   for j in 9:
    var t=j/8.
    branch.append(points[9+j]+side*(t*.92)+Y*.15*sin(t*7))
    sizes.append(.176-.14*t)
   tube(branch,sizes,5)
 for i in 26:
  var x=randf_range(.84,3.2)
  var z=randf_range(-1.3,.85)
  var drop=randf_range(2.,5.4)
  var points=[]
  var radii=[]
  for j in 9:
   var t=j/8.
   points.append(Vector3(x+.061*sin(i+t*7.),6.65-drop*t,z+.054*cos(i+9.*t)))
   radii.append(.035-.031*t)
  tube(points,radii,3)
 st.index()
 var mesh=st.commit()
 print("triangles ",mesh.surface_get_array_index_len(0)/3)
 ResourceSaver.save(mesh,"res://Kit/prop_ghats_RiverFig_01_LOD1.res",ResourceSaver.FLAG_COMPRESS)
 quit()
